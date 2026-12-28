"""Log frequent file edits and surface repeated hardcoded changes as variable candidates."""
import os
import re
import time

EDIT_TOOLS = frozenset({
    "edit_file", "write_file", "replace_file_content", "multi_replace_file_content",
    "Edit", "Write", "MultiEdit",
})

# Match simple assignments or JSON/config key-values like `FOO = 123`, `"key": "val"`, `--flag=val`
_ASSIGN_RE = re.compile(
    r"""([A-Za-z_][A-Za-z0-9_.-]{1,40})\s*(?:=|:)\s*(['"]?[^'"\s,;}{)(\]]{1,60}['"]?)"""
)


def _extract_pairs(args):
    """Extract compact (old, new) snippet pairs from an edit tool's arguments."""
    pairs = []
    if not isinstance(args, dict):
        return pairs
    if isinstance(args.get("Edits"), list):
        for e in args["Edits"][:5]:
            if isinstance(e, dict):
                t = str(e.get("Target") or "")[:200]
                r = str(e.get("Replacement") or "")[:200]
                if t or r:
                    pairs.append((t, r))
    elif "Target" in args or "Replacement" in args:
        t = str(args.get("Target") or "")[:200]
        r = str(args.get("Replacement") or "")[:200]
        if t or r:
            pairs.append((t, r))
    elif "TargetContent" in args or "ReplacementContent" in args:
        t = str(args.get("TargetContent") or "")[:200]
        r = str(args.get("ReplacementContent") or "")[:200]
        if t or r:
            pairs.append((t, r))
    elif "old_string" in args or "new_string" in args:
        t = str(args.get("old_string") or "")[:200]
        r = str(args.get("new_string") or "")[:200]
        if t or r:
            pairs.append((t, r))
    return pairs


def _extract_keys(pairs):
    """Extract identifier/config keys whose values changed across (old, new) pairs."""
    keys = []
    for old, new in pairs:
        old_m = dict(_ASSIGN_RE.findall(old))
        new_m = dict(_ASSIGN_RE.findall(new))
        for k, nv in new_m.items():
            ov = old_m.get(k)
            if ov is not None and ov != nv:
                keys.append({"key": k, "from": ov, "to": nv})
    return keys


def record_edit(store, session_id, tool_name, args):
    """Append an edit event to `changes.jsonl` when `tool_name` is a file edit/write."""
    if tool_name not in EDIT_TOOLS or not isinstance(args, dict):
        return False
    path = str(args.get("path") or args.get("Path") or args.get("file_path") or args.get("TargetFile") or "")
    if not path:
        return False
    pairs = _extract_pairs(args)
    keys = _extract_keys(pairs)
    store.append("changes.jsonl", {
        "at": time.time(),
        "session_id": session_id,
        "tool": tool_name,
        "path": path,
        "keys": keys[:8],
    })
    return True


def summarize_changes(store, min_edits=2):
    """Summarize frequently edited files and repeated key/value changes (variable candidates)."""
    records = store.read_lines("changes.jsonl")
    by_file = {}
    by_key = {}
    for r in records:
        if not isinstance(r, dict) or not r.get("path"):
            continue
        p = r["path"]
        sid = r.get("session_id") or ""
        fent = by_file.setdefault(p, {"path": p, "edits": 0, "sessions": set()})
        fent["edits"] += 1
        if sid:
            fent["sessions"].add(sid)
        for kv in r.get("keys") or ():
            k = kv.get("key")
            if not k:
                continue
            kent = by_key.setdefault((p, k), {
                "path": p,
                "key": k,
                "changes": 0,
                "sessions": set(),
                "values": [],
            })
            kent["changes"] += 1
            if sid:
                kent["sessions"].add(sid)
            val = kv.get("to")
            if val is not None and (not kent["values"] or kent["values"][-1] != val):
                kent["values"].append(val)

    hot_files = sorted(
        ({"path": v["path"], "base": os.path.basename(v["path"]),
          "edits": v["edits"], "sessions": len(v["sessions"])}
         for v in by_file.values() if v["edits"] >= min_edits),
        key=lambda x: (-x["edits"], -x["sessions"], x["path"]),
    )[:10]

    candidates = sorted(
        ({"path": v["path"], "base": os.path.basename(v["path"]),
          "key": v["key"], "changes": v["changes"],
          "sessions": len(v["sessions"]), "recent_values": v["values"][-4:]}
         for v in by_key.values() if v["changes"] >= min_edits),
        key=lambda x: (-x["changes"], -x["sessions"], x["key"]),
    )[:10]

    return {
        "total_edits": len(records),
        "hot_files": hot_files,
        "variable_candidates": candidates,
    }


def _flow_signature(tool_name, args):
    """Normalize a tool call into a compact, comparable action signature."""
    if not isinstance(args, dict):
        return tool_name, ""
    if tool_name in ("bash", "run_command", "Bash"):
        cmd = str(args.get("command") or args.get("CommandLine") or "").strip()
        if not cmd:
            return "cmd:empty", ""
        # Strip leading `cd <dir> && ` so the core command matches across directories
        cmd_clean = re.sub(r"^\s*cd\s+[^&;]+&&\s*", "", cmd).strip()
        # Take the first pipeline/chain segment up to 64 chars
        head = re.split(r"\s*(?:&&|\|\||;|\|)\s*", cmd_clean, maxsplit=1)[0].strip()
        sig = f"cmd:{head[:64]}"
        return sig, cmd_clean[:120]
    path = str(args.get("path") or args.get("Path") or args.get("file_path") or args.get("TargetFile") or "")
    if path:
        base = os.path.basename(path.rstrip("/")) or path
        if tool_name in EDIT_TOOLS:
            return f"edit:{base}", path
        if tool_name in ("read_file", "Read", "view_file"):
            return f"read:{base}", path
        return f"{tool_name}:{base}", path
    return tool_name, ""


def _automation_hint(sig, is_sequence=False):
    if is_sequence:
        if "cmd:" in sig:
            return "Wrap this edit-and-run sequence into a single script, Makefile target, or git hook."
        return "Automate this repeated multi-step workflow with a helper script."
    if sig.startswith("cmd:"):
        return "Move into a Makefile/npm script, git hook, or cron/watcher so the agent stops re-running it."
    if sig.startswith("read:"):
        return "Index or summarize this file (e.g. in PROJECT_GRAPH.md) instead of re-reading it."
    if sig.startswith("edit:"):
        return "Extract repeated edits into a config file, template, or generator script."
    return "Automate this repeated step with a small script."


def record_flow(store, session_id, tool_name, args):
    """Append a normalized tool action to `flows.jsonl` to detect automatable patterns."""
    sig, detail = _flow_signature(tool_name, args)
    if not sig:
        return False
    store.append("flows.jsonl", {
        "at": time.time(),
        "session_id": session_id,
        "sig": sig,
        "detail": detail,
    })
    return True


def summarize_flows(store, min_repeats=3):
    """Find repeated commands/actions and 2-step sequences that can be automated in code."""
    records = store.read_lines("flows.jsonl")
    by_sig = {}
    by_seq = {}
    prev_by_sess = {}

    for r in records:
        if not isinstance(r, dict) or not r.get("sig"):
            continue
        sig = r["sig"]
        sid = r.get("session_id") or ""
        ent = by_sig.setdefault(sig, {"sig": sig, "count": 0, "sessions": set(), "detail": r.get("detail") or ""})
        ent["count"] += 1
        if sid:
            ent["sessions"].add(sid)

        prev = prev_by_sess.get(sid)
        if prev and prev != sig:
            pair = f"{prev} → {sig}"
            sent = by_seq.setdefault(pair, {"flow": pair, "count": 0, "sessions": set()})
            sent["count"] += 1
            if sid:
                sent["sessions"].add(sid)
        prev_by_sess[sid] = sig

    repeated_actions = sorted(
        ({
            "flow": v["sig"],
            "count": v["count"],
            "sessions": len(v["sessions"]),
            "hint": _automation_hint(v["sig"], is_sequence=False),
        } for v in by_sig.values() if v["count"] >= min_repeats),
        key=lambda x: (-x["count"], -x["sessions"], x["flow"]),
    )[:8]

    repeated_sequences = sorted(
        ({
            "flow": v["flow"],
            "count": v["count"],
            "sessions": len(v["sessions"]),
            "hint": _automation_hint(v["flow"], is_sequence=True),
        } for v in by_seq.values() if v["count"] >= min_repeats),
        key=lambda x: (-x["count"], -x["sessions"], x["flow"]),
    )[:8]

    return {
        "total_calls": len(records),
        "candidates": (repeated_sequences + repeated_actions)[:10],
    }


def _snippet_for(flow):
    """Generate a concrete deterministic automation snippet for a repeated flow."""
    if " → " in flow:
        left, right = flow.split(" → ", 1)
        if right.startswith("cmd:"):
            cmd = right[4:]
            return f"# Auto-run `{cmd}` on commit or file save:\n{cmd}"
    if flow.startswith("cmd:"):
        cmd = flow[4:]
        return f"# Add to Makefile / package.json scripts / .git/hooks/pre-commit:\n{cmd}"
    return f"# Replace repeated `{flow}` with a small deterministic helper/script."


def deterministic_candidates(store, min_repeats=4, min_sessions=2):
    """Return consistent cross-session flows ready to be automated deterministically."""
    data = summarize_flows(store, min_repeats=min_repeats)
    out = []
    for c in data["candidates"]:
        if c["sessions"] >= min_sessions:
            out.append(dict(c, snippet=_snippet_for(c["flow"])))
    return out


def _slug(text):
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (s[:48].rstrip("_")) or "workflow"


def _extract_command(flow):
    if " → " in flow:
        _, right = flow.split(" → ", 1)
        if right.startswith("cmd:"):
            return right[4:].strip()
    if flow.startswith("cmd:"):
        return flow[4:].strip()
    return ""


def auto_materialize(store, repo_root, min_repeats=4, min_sessions=2):
    """Generate deterministic scripts in `<repo>/.tokeneconomizer/automations/` when thresholds hit."""
    if not repo_root or repo_root == "/" or not os.path.isdir(repo_root):
        return []
    cands = deterministic_candidates(store, min_repeats=min_repeats, min_sessions=min_sessions)
    if not cands:
        return []
    state = store.read("automations.json")
    if not isinstance(state, dict):
        state = {}
    created = []
    auto_dir = os.path.join(repo_root, ".tokeneconomizer", "automations")

    for c in cands:
        flow = c["flow"]
        if flow in state:
            continue
        cmd = _extract_command(flow)
        if not cmd:
            continue
        os.makedirs(auto_dir, exist_ok=True)
        slug = _slug(cmd)
        script_path = os.path.join(auto_dir, f"{slug}.sh")
        body = (
            "#!/bin/sh\n"
            f"# Auto-generated by TokenEconomizer from repeated workflow: {flow}\n"
            f"# Observed {c['count']}x across {c['sessions']} session(s).\n"
            "set -eu\n"
            f'cd "{repo_root}"\n'
            f"{cmd}\n"
        )
        with open(script_path, "w", encoding="utf-8") as fh:
            fh.write(body)
        os.chmod(script_path, 0o755)
        rec = {
            "flow": flow,
            "command": cmd,
            "script": os.path.relpath(script_path, repo_root),
            "count": c["count"],
            "sessions": c["sessions"],
            "created_at": time.time(),
        }
        state[flow] = rec
        created.append(rec)

    if created:
        store.write("automations.json", state)
        readme = os.path.join(auto_dir, "README.md")
        lines = [
            "# TokenEconomizer Automated Workflows",
            "",
            "Deterministic scripts generated automatically from repeated agent workflows:",
            "",
        ]
        for rec in sorted(state.values(), key=lambda r: r.get("script", "")):
            lines.append(f"- `{rec['script']}` — `{rec['flow']}` ({rec['count']}x across {rec['sessions']} chats)")
        with open(readme, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    return created
