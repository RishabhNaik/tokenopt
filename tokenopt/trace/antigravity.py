"""Antigravity (`agy`) session transcript reader: tool calls, token usage, prompt count.

Antigravity writes a JSONL transcript (`transcript.jsonl`) with step entries:
  * `type == "USER_INPUT"`       -- a user prompt (`content`, `source`)
  * `type == "PLANNER_RESPONSE"` -- a model turn (`model`, `input_tokens`,
                                    `cache_read_tokens`, `output_tokens`, `tool_calls`)
  * `type == "GENERIC"`          -- tool execution results, emitted in order after
                                    each `PLANNER_RESPONSE` (one per `tool_call`).

`antigravity_session_to_claude` converts an Antigravity transcript into the Claude Code
envelope that `trace.load_trajectory` and `microskills` already read, normalizing
`run_command` -> `Bash` (`{"command": ...}`) so repository-fact distillation works across
languages and tools without a separate Antigravity branch.
"""
import json
import os
import re

from .jsonl import records

_EXIT_CODE_RE = re.compile(r"(?m)^Command exited with code (-?\d+)\.")


def _parse_arg_value(val):
    """Unwrap JSON-encoded string arguments that Antigravity's transcript logs sometimes store."""
    if not isinstance(val, str):
        return val
    s = val.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        try:
            decoded = json.loads(s)
            if isinstance(decoded, str):
                return decoded
        except ValueError:
            pass
    return val


def _normalize_args(args):
    if not isinstance(args, dict):
        return {}
    return {k: _parse_arg_value(v) for k, v in args.items()}


def _result_ok(tool_name, content, status):
    if status and status != "DONE":
        return False
    text = content or ""
    if tool_name == "run_command":
        m = _EXIT_CODE_RE.search(text[:1000])
        if m:
            return int(m.group(1)) == 0
    if text.startswith(("Error:", "Failed:", "Command exited with code ")):
        if text.startswith("Command exited with code 0."):
            return True
        return False
    return True


def antigravity_prompt_count(path):
    """How many prompts the person gave an Antigravity session."""
    if not path or not os.path.exists(path):
        return 0
    return sum(1 for ev in records(path) if ev.get("type") == "USER_INPUT")


def antigravity_tool_usage(path):
    """{tool_name: calls} over an Antigravity transcript (raw Antigravity tool names)."""
    counts = {}
    if not path or not os.path.exists(path):
        return counts
    for ev in records(path):
        if ev.get("type") != "PLANNER_RESPONSE":
            continue
        for tc in ev.get("tool_calls") or ():
            if isinstance(tc, dict) and tc.get("name"):
                name = str(tc["name"])
                counts[name] = counts.get(name, 0) + 1
    return counts


def antigravity_session_usage(path):
    """Token breakdown of an Antigravity session in ledger fields."""
    if not path or not os.path.exists(path):
        return {}
    inp = cr = out = reqs = 0
    model = None
    for ev in records(path):
        if ev.get("type") != "PLANNER_RESPONSE":
            continue
        reqs += 1
        inp += int(ev.get("input_tokens") or 0)
        cr += int(ev.get("cache_read_tokens") or 0)
        out += int(ev.get("output_tokens") or 0)
        if ev.get("model"):
            model = str(ev["model"])
    return {
        "input_tokens": inp,
        "cache_read_input_tokens": cr,
        "cache_creation_input_tokens": 0,
        "output_tokens": out,
        "requests": reqs,
        "model": model,
    }


def antigravity_context_timeline(path, spike_threshold=8000):
    """Per-step context growth, cache hit/miss, and compaction events for an Antigravity log."""
    if not path or not os.path.exists(path):
        return {"steps": [], "summary": {}}
    steps = []
    prev_ctx = 0
    total_fresh = total_cached = total_output = 0
    cache_misses = compactions = 0
    miss_tokens = compacted_tokens = 0
    peak_ctx = 0
    for idx, ev in enumerate(records(path)):
        if ev.get("type") != "PLANNER_RESPONSE":
            continue
        fresh = int(ev.get("input_tokens") or 0)
        cached = int(ev.get("cache_read_tokens") or 0)
        out = int(ev.get("output_tokens") or 0)
        ctx = fresh + cached
        hit_frac = (cached / ctx) if ctx else 0.0
        delta = ctx - prev_ctx if steps else ctx
        tools = [str(tc.get("name")) for tc in (ev.get("tool_calls") or ())
                 if isinstance(tc, dict) and tc.get("name")]
        events = []
        if not steps:
            events.append("cold_start")
        else:
            if cached == 0 and ctx > 0:
                events.append("cache_miss")
                cache_misses += 1
                miss_tokens += ctx
            if prev_ctx > 0 and ctx < prev_ctx * 0.75:
                events.append("compaction")
                compactions += 1
                compacted_tokens += (prev_ctx - ctx)
            if delta >= spike_threshold:
                events.append("spike")
        steps.append({
            "step_index": ev.get("step_index", idx),
            "ctx": ctx,
            "fresh": fresh,
            "cached": cached,
            "hit_frac": hit_frac,
            "output": out,
            "delta_ctx": delta,
            "tools": tools,
            "events": events,
        })
        total_fresh += fresh
        total_cached += cached
        total_output += out
        peak_ctx = max(peak_ctx, ctx)
        prev_ctx = ctx
    total_in = total_fresh + total_cached
    spikes = sorted((s for s in steps[1:] if s["delta_ctx"] > 0),
                    key=lambda s: -s["delta_ctx"])[:5]
    return {
        "steps": steps,
        "summary": {
            "steps": len(steps),
            "peak_ctx": peak_ctx,
            "final_ctx": prev_ctx,
            "total_fresh": total_fresh,
            "total_cached": total_cached,
            "total_output": total_output,
            "overall_hit_frac": (total_cached / total_in) if total_in else 0.0,
            "cache_misses": cache_misses,
            "miss_tokens": miss_tokens,
            "compactions": compactions,
            "compacted_tokens": compacted_tokens,
            "top_spikes": spikes,
        },
    }


def _to_claude_tool(name, args):
    """Map an Antigravity tool call to the Claude-shaped tool name/args `microskills` expects."""
    norm = _normalize_args(args)
    if name == "run_command":
        return "Bash", {"command": str(norm.get("CommandLine") or "")}
    if name in ("edit_file", "write_file", "read_file"):
        mapped = {"edit_file": "Edit", "write_file": "Write", "read_file": "Read"}[name]
        out = dict(norm)
        if "Path" in out and "file_path" not in out:
            out["file_path"] = out["Path"]
        return mapped, out
    return name, norm


def antigravity_session_to_claude(path, out_path):
    """Write an Antigravity transcript as Claude Code transcript lines.

    Returns the number of tool calls written, or None when the file is missing.
    """
    if not path or not os.path.exists(path):
        return None
    entries = list(records(path))
    n = 0
    pending_calls = []  # [(tid, raw_name)]
    with open(out_path, "w", encoding="utf-8") as out:
        for ev in entries:
            etype = ev.get("type")
            if etype == "USER_INPUT":
                pending_calls = []
                out.write(json.dumps({
                    "type": "user",
                    "message": {"role": "user", "content": str(ev.get("content") or "")},
                }) + "\n")
            elif etype == "PLANNER_RESPONSE":
                pending_calls = []
                blocks = []
                for idx, tc in enumerate(ev.get("tool_calls") or ()):
                    if not isinstance(tc, dict) or not tc.get("name"):
                        continue
                    raw_name = str(tc["name"])
                    cname, cargs = _to_claude_tool(raw_name, tc.get("args"))
                    tid = f"agy_{ev.get('step_index', 0)}_{idx}"
                    blocks.append({
                        "type": "tool_use",
                        "id": tid,
                        "name": cname,
                        "input": cargs,
                    })
                    pending_calls.append((tid, raw_name))
                    n += 1
                if blocks:
                    out.write(json.dumps({
                        "type": "assistant",
                        "message": {"role": "assistant", "content": blocks},
                    }) + "\n")
            elif etype == "GENERIC" and pending_calls:
                tid, raw_name = pending_calls.pop(0)
                content = str(ev.get("content") or "")
                ok = _result_ok(raw_name, content, ev.get("status"))
                out.write(json.dumps({
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{
                            "type": "tool_result",
                            "tool_use_id": tid,
                            "content": content,
                            "is_error": not ok,
                        }],
                    },
                }) + "\n")
    return n
