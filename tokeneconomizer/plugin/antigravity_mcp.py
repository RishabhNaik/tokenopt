"""TokenEconomizer MCP App server for Antigravity Desktop (side pane & global sidebar).

Speaks MCP stdio JSON-RPC 2.0 (newline-delimited JSON) with stdlib only:
  - Resource: `ui://tokeneconomizer/app.html` (text/html;profile=mcp-app)
  - Tool `open_dashboard`: opens the TokenEconomizer UI in the side pane / sidebar
  - App-only tools (`visibility: ["app"]`):
      * `app_get_dashboard`: returns repos, sessions, usage, config, microskills, and
        per-step context/cache/compaction timeline for the selected repo & session
      * `app_set_config`: updates TokenEconomizer settings from the UI
"""
import glob
import json
import os
import sys

# Ensure `tokeneconomizer` is importable when launched from the plugin directory.
_HERE = os.path.dirname(os.path.realpath(__file__))
_REPO_ROOT = os.path.dirname(os.path.dirname(_HERE))
if os.path.isfile(os.path.join(_REPO_ROOT, "tokeneconomizer", "__init__.py")):
    sys.path.insert(0, _REPO_ROOT)

from tokeneconomizer import loopguard, trace  # noqa: E402
from tokeneconomizer.plugin import accounting, changes, config as te_config, hosts, repomap, repos  # noqa: E402
from tokeneconomizer.plugin.context import LiveContext  # noqa: E402
from tokeneconomizer.plugin.paths import state_root  # noqa: E402

APP_URI = "ui://tokeneconomizer/app.html"
PROTOCOL_VERSION = "2024-11-05"


def _app_html_path():
    env_p = os.environ.get("TE_APP_HTML")
    if env_p and os.path.exists(env_p):
        return env_p
    for cand in (
        os.path.join(_REPO_ROOT, "plugin", "antigravity", "app.html"),
        os.path.join(os.path.dirname(_HERE), "app.html"),
        os.path.expanduser("~/.gemini/config/plugins/tokeneconomizer/app.html"),
    ):
        if os.path.exists(cand):
            return cand
    return ""


def _read_app_html():
    p = _app_html_path()
    if not p:
        return "<html><body><h3>TokenEconomizer app.html not found</h3></body></html>"
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def _transcript_meta(tp):
    """Extract a human-readable chat title and project cwd from a transcript (fast head scan)."""
    title = ""
    cwd = ""
    if not tp or not os.path.exists(tp):
        return {"title": title, "cwd": cwd}
    try:
        with open(tp, encoding="utf-8", errors="replace") as fh:
            for idx, line in enumerate(fh):
                if idx > 80 or (title and cwd):
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(ev, dict):
                    continue
                if not cwd:
                    ws = ev.get("workspacePaths")
                    if isinstance(ws, list) and ws:
                        cwd = str(ws[0])
                    elif ev.get("cwd"):
                        cwd = str(ev["cwd"])
                    elif isinstance(ev.get("tool_calls"), list):
                        for tc in ev["tool_calls"]:
                            args = tc.get("args") if isinstance(tc, dict) else None
                            if isinstance(args, dict):
                                p = args.get("Path") or args.get("path") or args.get("Cwd") or ""
                                if isinstance(p, str) and p.startswith("/") and "/.gemini/" not in p:
                                    cwd = os.path.dirname(p) if os.path.splitext(p)[1] else p
                                    break
                if not title and ev.get("type") == "USER_INPUT":
                    raw_c = ev.get("content") or ev.get("text") or ""
                    if isinstance(raw_c, list):
                        raw_c = " ".join(
                            str(p.get("text") or "") for p in raw_c if isinstance(p, dict)
                        )
                    lines_c = [
                        ln.strip() for ln in str(raw_c).splitlines()
                        if ln.strip() and not ln.strip().startswith("<")
                    ]
                    txt = lines_c[0] if lines_c else ""
                    if txt:
                        title = txt[:44] + ("…" if len(txt) > 44 else "")
    except OSError:
        pass
    return {"title": title, "cwd": cwd}


def _discover_antigravity_transcripts(limit=15):
    """Find recent Antigravity brain/CLI transcripts on this machine."""
    out = []
    home = os.path.expanduser("~")
    patterns = [
        os.path.join(home, ".gemini", "antigravity", "brain", "*", ".system_generated", "logs", "transcript.jsonl"),
        os.path.join(home, ".gemini", "antigravity-cli", "brain", "*", ".system_generated", "logs", "transcript.jsonl"),
        os.path.join(home, ".gemini", "antigravity-ide", "brain", "*", ".system_generated", "logs", "transcript.jsonl"),
    ]
    cands = []
    for pat in patterns:
        for tp in glob.glob(pat):
            try:
                cands.append((os.path.getmtime(tp), tp))
            except OSError:
                pass
    cands.sort(reverse=True)
    for mtime, tp in cands[:limit]:
        parts = tp.split(os.sep)
        cid = parts[-4] if len(parts) >= 4 else os.path.basename(tp)
        meta = _transcript_meta(tp)
        out.append({
            "session_id": cid,
            "transcript": tp,
            "mtime": mtime,
            "title": meta["title"] or f"Chat {cid[:8]}",
            "cwd": meta["cwd"],
        })
    return out


def _clean_repo_label(label, root_path):
    if root_path == "/":
        return "Global (No Workspace)"
    if label and not label.startswith("repo-"):
        return label
    base = os.path.basename(root_path.rstrip("/")) if root_path else ""
    return base or label or "Project"


def _build_dashboard(cwd="", session_id="", transcript=""):
    root = state_root()
    host = hosts.Antigravity()
    global_transcripts = _discover_antigravity_transcripts(limit=15)

    # 1. Pick the active conversation first (explicit -> env ANTIGRAVITY_CONVERSATION_ID -> newest)
    selected_tp = transcript
    selected_sid = session_id
    env_cid = os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or ""
    if not selected_tp:
        if not selected_sid and env_cid:
            for g in global_transcripts:
                if g["session_id"] == env_cid:
                    selected_sid = g["session_id"]
                    selected_tp = g["transcript"]
                    break
        if not selected_tp and global_transcripts:
            selected_sid = global_transcripts[0]["session_id"]
            selected_tp = global_transcripts[0]["transcript"]

    # 2. Match the project to the active conversation (explicit cwd -> env -> transcript cwd -> getcwd)
    tp_meta = _transcript_meta(selected_tp) if selected_tp else {"cwd": ""}
    target_cwd = (
        cwd
        or os.environ.get("ANTIGRAVITY_PROJECT_DIR")
        or tp_meta.get("cwd")
        or os.getcwd()
    )
    ctx = LiveContext.build(host, target_cwd, os.environ, settle=False)
    cfg = ctx.config

    # Tracked repos with human-readable labels
    repo_list = []
    repo_rows, _ = repos.listing(root, current=ctx.repo)
    for row in sorted(repo_rows, key=lambda r: -(r.get("last") or 0)):
        cands = (row.get("checkouts") or []) + (row.get("cwds") or [])
        r_root = cands[0] if cands else ""
        repo_list.append({
            "key": row.get("key") or "",
            "label": _clean_repo_label(row.get("label") or "", r_root),
            "root": r_root,
        })
    if not any(r["key"] == ctx.repo.key for r in repo_list):
        repo_list.insert(0, {
            "key": ctx.repo.key,
            "label": _clean_repo_label(ctx.repo.label, ctx.repo.root),
            "root": ctx.repo.root,
        })

    ledger_lines = ctx.store.read_lines("ledger.jsonl")
    ledger = accounting.summarize(ledger_lines)
    usage = accounting.summarize_project(ctx, ledger_lines)
    inj = ctx.store.read("injection.json") or {}
    env_tracker = loopguard.load_envelope(ctx.store, cfg.loopguard_aggr, cfg.loopguard_thresholds)
    rm = repomap.read_state(ctx) if cfg.repomap != "off" else {}

    # Sessions for this repo
    sessions = []
    sess_dir = ctx.store.path("sessions")
    if os.path.isdir(sess_dir):
        for fn in os.listdir(sess_dir):
            if not fn.endswith(".json"):
                continue
            s = ctx.store.read(os.path.join("sessions", fn))
            if isinstance(s, dict):
                tp = s.get("transcript") or ""
                has_tp = bool(tp and os.path.exists(tp))
                meta = _transcript_meta(tp) if has_tp else {"title": ""}
                sid = s.get("session_id") or fn[:-5]
                sessions.append({
                    "session_id": sid,
                    "transcript": tp,
                    "title": meta["title"] or f"Chat {sid[:8]}",
                    "updated": float(s.get("updated") or s.get("started") or 0),
                    "has_transcript": has_tp,
                })
        sessions.sort(key=lambda x: -x["updated"])

    if not selected_tp and selected_sid:
        for s in sessions:
            if s["session_id"] == selected_sid and s["has_transcript"]:
                selected_tp = s["transcript"]
                break

    timeline = (trace.antigravity_context_timeline(selected_tp)
                if selected_tp and os.path.exists(selected_tp)
                else {"steps": [], "summary": {}})

    facts = []
    for k, v in sorted((inj.get("facts") or {}).items()):
        if isinstance(v, dict) and "state" in v:
            facts.append({
                "fact": k,
                "state": v.get("state"),
                "fire": v.get("fire"),
                "injected": bool(v.get("inject")),
            })

    return {
        "repo": {"key": ctx.repo.key, "label": _clean_repo_label(ctx.repo.label, ctx.repo.root), "root": ctx.repo.root},
        "repos": repo_list,
        "config": {
            "microskills": cfg.microskills,
            "repomap": cfg.repomap,
            "loopguard": cfg.loopguard,
            "shadow": cfg.shadow,
        },
        "usage": usage,
        "ledger": ledger,
        "repomap": {"chars": rm.get("chars", 0), "commit": (rm.get("commit") or "")[:10]},
        "loopguard": {
            "envelope": env_tracker.envelope,
            "ended_green_turns": len(env_tracker.resolved_turns),
            "nudges": ledger["nudges"],
            "aborts": ledger["aborts"],
            "turns": ledger["turns"],
        },
        "microskills": {
            "injected_lines": sum(1 for ln in (inj.get("rendered") or "").splitlines()
                                  if ln.startswith("- ")),
            "sessions_folded": inj.get("sessions", 0),
            "facts": facts[:20],
        },
        "sessions": sessions[:15],
        "global_transcripts": global_transcripts,
        "selected": {"session_id": selected_sid, "transcript": selected_tp},
        "timeline": timeline,
        "changes": changes.summarize_changes(ctx.store, min_edits=2),
        "flows": changes.summarize_flows(ctx.store, min_repeats=3),
    }


TOOLS = [
    {
        "name": "open_dashboard",
        "title": "TokenEconomizer",
        "description": "Open the TokenEconomizer metrics dashboard showing token usage, prompt cache hit/miss rates, compaction events, and efficiency controls.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cwd": {"type": "string", "description": "Optional repository path"},
            },
        },
        "_meta": {
            "ui": {"resourceUri": APP_URI},
            "com.google.antigravity/ui": {
                "entrypoints": [
                    {"type": "aux_pane", "title": "TokenEconomizer"},
                    {"type": "global", "title": "TokenEconomizer"},
                ]
            },
        },
    },
    {
        "name": "app_get_dashboard",
        "title": "Get Dashboard Data",
        "description": "Fetch live TokenEconomizer metrics and context timeline for the UI.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cwd": {"type": "string"},
                "session_id": {"type": "string"},
                "transcript": {"type": "string"},
            },
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
    {
        "name": "app_set_config",
        "title": "Update TokenEconomizer Config",
        "description": "Update a TokenEconomizer setting from the UI.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cwd": {"type": "string"},
                "key": {"type": "string"},
                "value": {"type": "string"},
                "globally": {"type": "boolean"},
            },
            "required": ["key", "value"],
        },
        "_meta": {"ui": {"visibility": ["app"]}},
    },
]


def _handle_request(req):
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": params.get("protocolVersion") or PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": {"name": "tokeneconomizer", "version": "0.1.0"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "resources": [
                    {
                        "uri": APP_URI,
                        "name": "TokenEconomizer Dashboard",
                        "mimeType": "text/html;profile=mcp-app",
                        "_meta": {"ui": {"prefersBorder": False}},
                    }
                ]
            },
        }
    if method == "resources/read":
        uri = params.get("uri")
        if uri == APP_URI:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "contents": [
                        {
                            "uri": APP_URI,
                            "mimeType": "text/html;profile=mcp-app",
                            "text": _read_app_html(),
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown resource: {uri}"}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name in ("open_dashboard", "app_get_dashboard"):
            data = _build_dashboard(
                cwd=args.get("cwd") or "",
                session_id=args.get("session_id") or "",
                transcript=args.get("transcript") or "",
            )
            u = data["usage"]
            sm = data["timeline"].get("summary") or {}
            summary = (
                f"TokenEconomizer ({data['repo']['label']}): "
                f"{accounting.fmt_tokens(u['effective_tokens'])} effective tokens across "
                f"{u['total_sessions']} session(s); current trace cache hit "
                f"{sm.get('overall_hit_frac', 0):.1%}, peak ctx "
                f"{accounting.fmt_tokens(sm.get('peak_ctx', 0))}."
            )
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": summary}],
                    "structuredContent": data,
                },
            }
        if name == "app_set_config":
            root = state_root()
            ctx = LiveContext.build(hosts.Antigravity(), args.get("cwd") or os.getcwd(), os.environ, settle=False)
            globally = args.get("globally", True)
            path = (os.path.join(root, "config.json") if globally
                    else os.path.join(os.path.dirname(ctx.store.base), "config.json"))
            cur = te_config.write_config(path, {str(args["key"]): str(args["value"])})
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(cur)}],
                    "structuredContent": {"config": cur},
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}

    if req_id is not None:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return None


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        if not isinstance(req, dict):
            continue
        try:
            resp = _handle_request(req)
        except Exception as exc:
            if req.get("id") is not None:
                resp = {"jsonrpc": "2.0", "id": req["id"], "error": {"code": -32000, "message": str(exc)}}
            else:
                resp = None
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
