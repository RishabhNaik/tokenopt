#!/usr/bin/env python3
"""Planner/Worker Orchestrator (v2) — single-file, stdlib-only task orchestrator.

Runs from a repository root and stores all state in `.orch/`.
Supports Python 3.9+ on macOS, Linux, and Windows.
"""

from __future__ import annotations

import argparse
import ast
import concurrent.futures
import datetime
import difflib
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


AGENT_PRESETS: Dict[str, Dict[str, Any]] = {
    "antigravity": {
        "worker_cmd": [
            "agy",
            "--model",
            "{model}",
            "--output-format",
            "json",
            "--disable-slash-commands",
            "--dangerously-skip-permissions",
            "-p",
            "{prompt}",
        ],
        "prompt_mode": "arg",
        "models": {"low": "gemini-4-hydrogen-low", "medium": "gemini-4-hydrogen-medium"},
    },
    "claude": {
        "worker_cmd": ["claude", "--model", "{model}", "--output-format", "json", "-p", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "claude-haiku-4-5", "medium": "claude-sonnet-4-6"},
    },
    "codex": {
        "worker_cmd": ["codex", "exec", "--model", "{model}", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "gpt-5.4-mini", "medium": "gpt-5.4"},
    },
    "copilot": {
        "worker_cmd": ["copilot", "--model", "{model}", "-p", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "claude-haiku-4.5", "medium": "claude-sonnet-4.6"},
    },
    "pi": {
        "worker_cmd": ["pi", "--model", "{model}", "-p", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "gemini-2.5-flash", "medium": "claude-sonnet-4-6"},
    },
    "opencode": {
        "worker_cmd": ["opencode", "run", "--model", "{model}", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "gpt-5.4-mini", "medium": "claude-sonnet-4-6"},
    },
    "grok": {
        "worker_cmd": [
            "grok",
            "--model",
            "{model}",
            "--output-format",
            "json",
            "--always-approve",
            "-p",
            "{prompt}",
        ],
        "prompt_mode": "arg",
        "models": {"low": "grok-code-fast", "medium": "grok-build"},
    },
    "cursor": {
        "worker_cmd": ["cursor-agent", "--model", "{model}", "--output-format", "json", "-p", "{prompt}"],
        "prompt_mode": "arg",
        "models": {"low": "auto", "medium": "sonnet-4.6"},
    },
}

DEFAULT_CONFIG: Dict[str, Any] = {
    "worker_cmd": [
        "agy",
        "--model",
        "{model}",
        "--output-format",
        "json",
        "--disable-slash-commands",
        "--dangerously-skip-permissions",
        "-p",
        "{prompt}",
    ],
    "prompt_mode": "arg",
    "models": {
        "low": "gemini-4-hydrogen-low",
        "medium": "gemini-4-hydrogen-medium",
    },
    "max_parallel": 3,
    "max_attempts": 3,
    "task_timeout_sec": 600,
    "progress_budget_chars": 6000,
    "keep_recent_entries": 4,
    "compactor_cmd": None,
    "usage_regex": r'"input_tokens":\s*(?P<prompt>\d+),\s*"output_tokens":\s*(?P<output>\d+)(?:,\s*"thinking_tokens":\s*\d+)?(?:,\s*"cache_read_tokens":\s*(?P<cached>\d+))?',
    "max_tokens_per_task": 0,
    "max_prompt_tokens": 0,
    "daily_token_budget": 0,
    "warn_prompt_tokens": 12000,
    "repo_map_depth": 3,
    "repo_map_max_lines": 150,
    "domain_budget_chars": 1400,
    "routine_threshold": 3,
    "routine_similarity": 0.8,
    "spawn_terminal": True,
    "test_cmd": None,
    "lint_cmd": None,
}

STARTER_PROJECT_MD = """# Project Overview

- Keep this file under 80 lines.
- Document architecture, key conventions, and design decisions here.
"""

PLANNER_MD_TEMPLATE = """# Planner Instructions

You are the **Planner** (the IDE agent). You plan work, write task files, and review results.
**You do not implement.** Workers implement tasks in `.orch/plan/`.

## Workflow
1. Update `.orch/project.md` first (architecture, conventions, decisions, under ~80 lines).
2. Check `.orch/routines/` and run `orch.py routines` (or `te orch routines`) before writing a task.
   **If a task looks like one already in `.orch/routines/`, set `routine:` instead of asking a model to do it.**
3. Write one task file per unit of work in `.orch/plan/NN-name.md`:
   ```markdown
   ---
   id: 01-auth-model
   title: Add User model and migration
   model: low
   depends_on:
   files: src/models/user.py, migrations/
   notes: auth-flow.md
   routine:
   ---
   Goal, steps, constraints, and a runnable "Done when" check.
   ```
4. Tasks must be self-contained: a worker succeeds from the task file plus `.orch/project.md` alone.
5. Name exact files and, where useful, the function or area, so workers do not explore the repo.
6. Split by file/module so parallel tasks do not touch the same files.
7. Put design decisions in the task or `.orch/project.md`; never leave them to the worker.
8. Use `depends_on` only for real ordering. Every task ends with a runnable check.
9. After workers run, read `.orch/progress.md`, `.orch/outbox/*`, and `orch.py usage` (`te orch usage`),
   review diffs, and write follow-up tasks. Tasks with status `blocked` need a decision from you.
10. If `orch.py check` reports stale notes (`.orch/stale.md`), write tasks to fix them before new feature work.
"""

REPORTING_RULES = """
## Reporting Rules (Mandatory)
Write your final report to `{outbox_path}` with these exact fields:
```
STATUS: done | partial | blocked
SUMMARY: one line
FILES: comma separated files changed
NOTES: comma separated .orch/notes files updated (or "none needed")
COMMANDS: the shell commands you ran, one per line, so repeated work can be automated
NEXT: only if partial/blocked: what remains, what was learned, where it stopped
```
Constraints:
- Stay inside your owned files (`{files}`).
- Search for specific terms instead of reading the whole repo.
- If context feels full, stop early with `partial` and a precise `NEXT`.
- Before finishing, update every note in `.orch/notes/` that describes code you changed.
"""

SKIP_DIRS = {
    ".git",
    ".orch",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
}


def now_iso() -> str:
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def today_str() -> str:
    return datetime.date.today().isoformat()


def orch_dir(root: Path) -> Path:
    return root / ".orch"


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


_FILE_LOCK = threading.Lock()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _FILE_LOCK:
        tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)


def append_jsonl(path: Path, obj: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def load_config(root: Path) -> Dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    user_cfg = read_json(orch_dir(root) / "config.json", {})
    if isinstance(user_cfg, dict):
        cfg.update(user_cfg)
    return cfg


def load_state(root: Path) -> Dict[str, Any]:
    state = read_json(orch_dir(root) / "state.json", {})
    if not isinstance(state, dict):
        state = {}
    state.setdefault("tasks", {})
    state.setdefault("archive_seq", 0)
    return state


def save_state(root: Path, state: Dict[str, Any]) -> None:
    write_json(orch_dir(root) / "state.json", state)


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, str]], str]:
    """Parse simple `key: value` frontmatter between `---` lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text
    meta: Dict[str, str] = {}
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            return None, text
        key, val = stripped.split(":", 1)
        # Strip inline `# comment` unless inside quotes
        val = val.strip()
        if val and not (val.startswith('"') or val.startswith("'")):
            val = re.sub(r"\s+#.*$", "", val).strip()
        meta[key.strip().lower()] = val
    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def split_csv(val: str) -> List[str]:
    if not val:
        return []
    return [x.strip() for x in val.split(",") if x.strip()]


def normalize_rel_path(root: Path, p: str) -> Path:
    clean = p.strip().strip("/")
    if not clean:
        return Path(".")
    return Path(os.path.normpath(clean))


def paths_overlap(root: Path, files_a: List[str], files_b: List[str]) -> bool:
    """Return True if any path in files_a equals or is inside/parent of any in files_b."""
    if not files_a or not files_b:
        return False
    norms_a = [normalize_rel_path(root, x) for x in files_a]
    norms_b = [normalize_rel_path(root, x) for x in files_b]
    for pa in norms_a:
        for pb in norms_b:
            if pa == pb:
                return True
            if pa in pb.parents or pb in pa.parents:
                return True
    return False


# ---------------------------------------------------------------------------
# Freshness: repo-map.md, INDEX.md, note verification, stale.md
# ---------------------------------------------------------------------------

def _module_purpose(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if path.suffix == ".py":
        try:
            tree = ast.parse(text)
            doc = ast.get_docstring(tree)
            if doc:
                return doc.splitlines()[0].strip()[:90]
        except SyntaxError:
            pass
    for line in text.splitlines()[:15]:
        s = line.strip()
        if s.startswith("#") and not s.startswith("#!"):
            return s.lstrip("#").strip()[:90]
        if s.startswith("//"):
            return s.lstrip("/").strip()[:90]
    return ""


def generate_repo_map(root: Path, cfg: Dict[str, Any]) -> str:
    depth_limit = int(cfg.get("repo_map_depth", 3))
    max_lines = int(cfg.get("repo_map_max_lines", 150))
    lines = ["# Repo Map", ""]

    def walk(cur: Path, depth: int) -> None:
        if len(lines) >= max_lines or depth > depth_limit:
            return
        try:
            entries = sorted(cur.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        except OSError:
            return
        for entry in entries:
            if len(lines) >= max_lines:
                break
            if entry.name in SKIP_DIRS or entry.name.startswith("."):
                continue
            indent = "  " * (depth - 1)
            if entry.is_dir():
                lines.append(f"{indent}- `{entry.name}/`")
                walk(entry, depth + 1)
            else:
                purpose = _module_purpose(entry)
                suffix = f" — {purpose}" if purpose else ""
                lines.append(f"{indent}- `{entry.name}`{suffix}")

    walk(root, 1)
    if len(lines) >= max_lines:
        lines[-1] = "... (truncated at repo_map_max_lines)"
    return "\n".join(lines) + "\n"


def _expand_covers(root: Path, covers: List[str]) -> Tuple[List[Path], List[str]]:
    """Return (existing_files, missing_patterns)."""
    found: List[Path] = []
    missing: List[str] = []
    for item in covers:
        target = root / item.strip()
        if not target.exists():
            missing.append(item.strip())
            continue
        if target.is_file():
            found.append(target)
        elif target.is_dir():
            dir_files = sorted(
                p for p in target.rglob("*") if p.is_file() and not any(part in SKIP_DIRS for part in p.parts)
            )
            if not dir_files:
                missing.append(item.strip())
            else:
                found.extend(dir_files)
    # Deduplicate preserving order
    unique: List[Path] = []
    seen = set()
    for p in found:
        rp = str(p.resolve())
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique, missing


def compute_covers_hash(root: Path, covers: List[str]) -> Tuple[str, List[str]]:
    files, missing = _expand_covers(root, covers)
    h = hashlib.sha1()
    for p in sorted(files, key=lambda x: str(x)):
        rel = p.relative_to(root).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        try:
            h.update(p.read_bytes())
        except OSError:
            pass
        h.update(b"\0")
    return h.hexdigest()[:12], missing


def scan_notes(root: Path) -> List[Dict[str, Any]]:
    notes_dir = orch_dir(root) / "notes"
    if not notes_dir.exists():
        return []
    results: List[Dict[str, Any]] = []
    for note_path in sorted(notes_dir.glob("*.md")):
        text = note_path.read_text(encoding="utf-8", errors="replace")
        meta, _ = parse_frontmatter(text)
        meta = meta or {}
        covers = split_csv(meta.get("covers", ""))
        summary = meta.get("summary", "").strip()
        verified = meta.get("verified", "").strip()
        cur_hash, missing = compute_covers_hash(root, covers)
        status = "ok"
        if covers and missing and len(missing) == len(covers):
            status = "ORPHANED"
        elif covers and missing:
            status = "ORPHANED"
        elif covers and verified != cur_hash:
            status = "STALE"
        results.append(
            {
                "name": note_path.name,
                "path": note_path,
                "summary": summary,
                "covers": covers,
                "verified": verified,
                "current_hash": cur_hash,
                "missing": missing,
                "status": status,
            }
        )
    return results


def update_note_verified(note_path: Path, digest: str) -> None:
    text = note_path.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(text)
    if meta is None:
        return
    meta["verified"] = digest
    header = ["---"]
    for k, v in meta.items():
        header.append(f"{k}: {v}")
    header.append("---")
    note_path.write_text("\n".join(header) + "\n" + body + "\n", encoding="utf-8")


def generate_index_md(root: Path) -> str:
    notes = scan_notes(root)
    stale_or_orphaned = [n for n in notes if n["status"] != "ok"]
    lines = ["# Notes Index", ""]
    if stale_or_orphaned:
        lines.append("## WARNING: Stale or Orphaned Notes")
        for n in stale_or_orphaned:
            lines.append(f"- **{n['status']}** `{n['name']}` (covers: {', '.join(n['covers'])})")
        lines.append("")
    if not notes:
        lines.append("(No notes in `.orch/notes/` yet.)")
    else:
        for n in notes:
            cov = ", ".join(n["covers"]) if n["covers"] else "(none)"
            tag = f" [{n['status']}]" if n["status"] != "ok" else ""
            lines.append(f"- `{n['name']}`{tag}: {n['summary'] or '(no summary)'} — covers: {cov}")
    return "\n".join(lines) + "\n"


def sync_docs(root: Path, cfg: Optional[Dict[str, Any]] = None) -> None:
    cfg = cfg or load_config(root)
    odir = orch_dir(root)
    odir.mkdir(parents=True, exist_ok=True)
    (odir / "repo-map.md").write_text(generate_repo_map(root, cfg), encoding="utf-8")
    (odir / "INDEX.md").write_text(generate_index_md(root), encoding="utf-8")


def check_freshness(root: Path, write_stale: bool = True) -> Tuple[bool, List[str]]:
    """Return (is_clean, messages)."""
    notes = scan_notes(root)
    msgs: List[str] = []
    stale_lines: List[str] = ["# Stale & Orphaned Notes", ""]
    dirty = False
    for n in notes:
        if n["status"] == "STALE":
            dirty = True
            msg = f"STALE: .orch/notes/{n['name']} (covers changed: {', '.join(n['covers'])})"
            msgs.append(msg)
            stale_lines.append(f"- {msg}")
        elif n["status"] == "ORPHANED":
            dirty = True
            msg = f"ORPHANED: .orch/notes/{n['name']} (missing: {', '.join(n['missing'])})"
            msgs.append(msg)
            stale_lines.append(f"- {msg}")
    proj = orch_dir(root) / "project.md"
    if proj.exists():
        line_count = len(proj.read_text(encoding="utf-8", errors="replace").splitlines())
        if line_count > 80:
            msgs.append(f"WARNING: .orch/project.md is {line_count} lines (recommended <= 80).")
    if write_stale:
        stale_path = orch_dir(root) / "stale.md"
        if dirty:
            stale_path.write_text("\n".join(stale_lines) + "\n", encoding="utf-8")
        elif stale_path.exists():
            stale_path.unlink()
    return (not dirty), msgs


def note_covers_any_changed_file(root: Path, note: Dict[str, Any], changed_files: List[str]) -> bool:
    if not note["covers"] or not changed_files:
        return False
    return paths_overlap(root, note["covers"], changed_files)


# ---------------------------------------------------------------------------
# Init & Plan Ingestion
# ---------------------------------------------------------------------------

def init_orch(root: Path, overwrite_config: bool = False, agent: Optional[str] = None) -> bool:
    odir = orch_dir(root)
    created = not odir.exists()
    for sub in (
        "notes",
        "plan",
        "inbox",
        "outbox",
        "logs",
        "archive",
        "routines",
        "routines/candidates",
    ):
        (odir / sub).mkdir(parents=True, exist_ok=True)
    cfg_path = odir / "config.json"
    if overwrite_config or not cfg_path.exists() or agent:
        cfg = read_json(cfg_path, dict(DEFAULT_CONFIG)) if (agent and cfg_path.exists()) else dict(DEFAULT_CONFIG)
        if agent:
            preset = AGENT_PRESETS.get(agent.lower())
            if not preset:
                raise ValueError(f"Unknown agent '{agent}'; choose from {', '.join(sorted(AGENT_PRESETS))}")
            cfg["worker_cmd"] = list(preset["worker_cmd"])
            cfg["prompt_mode"] = preset["prompt_mode"]
            cfg["models"] = dict(preset["models"])
        write_json(cfg_path, cfg)
    proj_path = odir / "project.md"
    if not proj_path.exists():
        proj_path.write_text(STARTER_PROJECT_MD, encoding="utf-8")
    planner_path = odir / "PLANNER.md"
    if not planner_path.exists():
        planner_path.write_text(PLANNER_MD_TEMPLATE, encoding="utf-8")
    prog_path = odir / "progress.md"
    if not prog_path.exists():
        prog_path.write_text("# Progress\n\n", encoding="utf-8")
    if not (odir / "state.json").exists():
        save_state(root, {"tasks": {}, "archive_seq": 0})
    if not (odir / "usage.jsonl").exists():
        (odir / "usage.jsonl").write_text("", encoding="utf-8")
    if not (odir / "routines.json").exists():
        write_json(odir / "routines.json", {"fingerprints": [], "error_counts": {}, "disabled": []})
    sync_docs(root)
    return created


def ingest_plan(root: Path, state: Dict[str, Any]) -> List[str]:
    """Scan `.orch/plan/*.md` and update pending tasks in state. Return warnings."""
    plan_dir = orch_dir(root) / "plan"
    warnings: List[str] = []
    if not plan_dir.exists():
        return warnings
    tasks_state: Dict[str, Any] = state.setdefault("tasks", {})
    for path in sorted(plan_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(raw)
        if meta is None:
            warnings.append(f"WARNING: skipping {path.name}: missing or invalid frontmatter")
            continue
        tid = meta.get("id") or path.stem
        model = meta.get("model") or "low"
        if model not in ("low", "medium"):
            model = "low"
        depends_on = split_csv(meta.get("depends_on", ""))
        files = split_csv(meta.get("files", ""))
        notes = split_csv(meta.get("notes", ""))
        routine = meta.get("routine", "").strip()
        title = meta.get("title") or tid
        file_hash = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]

        existing = tasks_state.get(tid)
        if existing is None:
            tasks_state[tid] = {
                "id": tid,
                "title": title,
                "model": model,
                "depends_on": depends_on,
                "files": files,
                "notes": notes,
                "routine": routine,
                "body": body,
                "plan_file": str(path.relative_to(root)),
                "plan_hash": file_hash,
                "status": "pending",
                "attempts": 0,
                "handoff": "",
                "blocked_reason": "",
                "failed_reason": "",
                "tokens_used": 0,
                "summary": "",
            }
        else:
            if existing.get("plan_hash") != file_hash:
                if existing.get("status") == "pending":
                    existing.update(
                        {
                            "title": title,
                            "model": model,
                            "depends_on": depends_on,
                            "files": files,
                            "notes": notes,
                            "routine": routine,
                            "body": body,
                            "plan_hash": file_hash,
                        }
                    )
                elif existing.get("status") == "done":
                    warnings.append(
                        f"WARNING: {path.name} edited after task '{tid}' finished; ignoring edit."
                    )
    return warnings


# ---------------------------------------------------------------------------
# Token tracking & budgets
# ---------------------------------------------------------------------------

def estimate_tokens(text: str) -> int:
    return max(0, len(text) // 4)


def parse_usage_from_log(log_text: str, cfg: Dict[str, Any], prompt_text: str, out_text: str) -> Tuple[int, int, int, bool]:
    regex = cfg.get("usage_regex")
    if regex:
        try:
            matches = list(re.finditer(regex, log_text))
        except re.error:
            matches = []
        if matches:
            m = matches[-1]
            gd = m.groupdict()
            pt = int(gd.get("prompt") or 0)
            ot = int(gd.get("output") or 0)
            ct = int(gd.get("cached") or 0) if gd.get("cached") else 0
            return pt, ot, ct, True
    return estimate_tokens(prompt_text), estimate_tokens(out_text), 0, False


def record_usage(
    root: Path,
    task_id: str,
    attempt: int,
    model: str,
    source: str,
    prompt_tokens: int,
    output_tokens: int,
    cached_tokens: int,
    duration_sec: float,
    exact: bool,
    parts: Dict[str, int],
    status: str = "done",
) -> None:
    entry = {
        "ts": now_iso(),
        "task": task_id,
        "attempt": attempt,
        "model": model,
        "source": source,
        "prompt_tokens": prompt_tokens,
        "output_tokens": output_tokens,
        "cached_tokens": cached_tokens,
        "duration_sec": round(duration_sec, 2),
        "exact": exact,
        "status": status,
        "parts": parts,
    }
    append_jsonl(orch_dir(root) / "usage.jsonl", entry)


def load_usage(root: Path, since: Optional[str] = None) -> List[Dict[str, Any]]:
    path = orch_dir(root) / "usage.jsonl"
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if since and str(obj.get("ts", ""))[:10] < since:
            continue
        rows.append(obj)
    return rows


def tokens_used_today(root: Path) -> int:
    today = today_str()
    total = 0
    for r in load_usage(root, since=today):
        if str(r.get("ts", ""))[:10] == today:
            total += int(r.get("prompt_tokens", 0)) + int(r.get("output_tokens", 0))
    return total


def format_usage_report(root: Path, by: Optional[str] = None, since: Optional[str] = None) -> str:
    rows = load_usage(root, since=since)
    if not rows:
        return "Usage: no recorded token usage yet."
    tot_p = sum(int(r.get("prompt_tokens", 0)) for r in rows)
    tot_o = sum(int(r.get("output_tokens", 0)) for r in rows)
    tot_all = tot_p + tot_o
    any_est = any(not r.get("exact") and r.get("source") != "routine" for r in rows)
    any_exact = any(r.get("exact") for r in rows)
    mode_lbl = "mixed (exact + estimated)" if (any_est and any_exact) else ("estimated (~chars/4)" if any_est else "exact")

    retry_tokens = sum(
        int(r.get("prompt_tokens", 0)) + int(r.get("output_tokens", 0))
        for r in rows
        if r.get("source") == "worker" and r.get("status") != "done"
    )

    # Routine savings: average tokens of model worker runs replaced
    model_runs = [
        int(r.get("prompt_tokens", 0)) + int(r.get("output_tokens", 0))
        for r in rows
        if r.get("source") == "worker" and r.get("status") == "done"
    ]
    avg_model = (sum(model_runs) / len(model_runs)) if model_runs else 0.0
    routine_runs = sum(1 for r in rows if r.get("source") == "routine")
    avoided = int(round(routine_runs * avg_model))

    parts_sum: Dict[str, int] = {}
    for r in rows:
        for k, v in (r.get("parts") or {}).items():
            parts_sum[k] = parts_sum.get(k, 0) + int(v)
    top_parts = sorted(parts_sum.items(), key=lambda kv: -kv[1])[:4]

    lines = [
        f"Token Usage ({mode_lbl}):",
        f"  Total: {tot_all} (prompt={tot_p}, output={tot_o}) across {len(rows)} record(s)",
        f"  Retry cost (non-done attempts): {retry_tokens}",
        f"  Routine runs: {routine_runs} (est. tokens avoided: {avoided})",
    ]
    if top_parts:
        lines.append("  Largest prompt sections: " + ", ".join(f"{k}={v}" for k, v in top_parts))

    groups = [by] if by in ("task", "model", "day") else ["task", "model", "day"]
    for grp in groups:
        buckets: Dict[str, int] = {}
        for r in rows:
            if grp == "task":
                key = str(r.get("task", "?"))
            elif grp == "model":
                key = str(r.get("model", "?"))
            else:
                key = str(r.get("ts", ""))[:10] or "?"
            buckets[key] = buckets.get(key, 0) + int(r.get("prompt_tokens", 0)) + int(r.get("output_tokens", 0))
        lines.append(f"  By {grp}:")
        for k, v in sorted(buckets.items(), key=lambda kv: (-kv[1], kv[0])):
            lines.append(f"    {k}: {v}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Progress & Compaction
# ---------------------------------------------------------------------------

def append_progress(root: Path, task: Dict[str, Any], summary: str, cfg: Dict[str, Any], state: Dict[str, Any]) -> None:
    prog_path = orch_dir(root) / "progress.md"
    existing = prog_path.read_text(encoding="utf-8", errors="replace") if prog_path.exists() else "# Progress\n\n"
    entry = f"\n### {task['id']} - {task['title']}\n- Summary: {summary}\n- At: {now_iso()}\n"
    prog_path.write_text(existing.rstrip() + "\n" + entry, encoding="utf-8")
    compact_progress(root, cfg, state)


def compact_progress(root: Path, cfg: Dict[str, Any], state: Dict[str, Any]) -> bool:
    prog_path = orch_dir(root) / "progress.md"
    if not prog_path.exists():
        return False
    text = prog_path.read_text(encoding="utf-8", errors="replace")
    budget = int(cfg.get("progress_budget_chars", 6000))
    keep_n = int(cfg.get("keep_recent_entries", 4))
    if len(text) <= budget:
        return False

    # Split into header/compacted lines and `### ` entries
    parts = re.split(r"(?m)^(?=### )", text)
    preamble = parts[0].strip()
    entries = [p.strip() for p in parts[1:] if p.strip()]
    if len(entries) <= keep_n:
        return False

    older = entries[:-keep_n] if keep_n > 0 else entries
    recent = entries[-keep_n:] if keep_n > 0 else []

    seq = int(state.get("archive_seq", 0)) + 1
    state["archive_seq"] = seq
    arch_path = orch_dir(root) / "archive" / f"progress-{seq:03d}.md"
    arch_path.write_text("\n\n".join(older) + "\n", encoding="utf-8")

    compacted_lines: List[str] = []
    for ent in older:
        first = ent.splitlines()[0].lstrip("#").strip()
        if " - " in first:
            tid, title = first.split(" - ", 1)
        else:
            tid, title = first, ""
        summ = ""
        for ln in ent.splitlines()[1:]:
            if ln.strip().lower().startswith("- summary:"):
                summ = ln.split(":", 1)[1].strip()
                break
        compacted_lines.append(f"- {tid} - {title}: {summ}")

    new_text = preamble + "\n\n" + "\n".join(compacted_lines) + "\n\n" + "\n\n".join(recent) + "\n"
    prog_path.write_text(new_text, encoding="utf-8")

    comp_cmd = cfg.get("compactor_cmd")
    if comp_cmd:
        cmd = [str(c).replace("{file}", str(prog_path)) for c in comp_cmd]
        try:
            subprocess.run(cmd, cwd=str(root), timeout=120, check=False)
        except OSError:
            pass
    return True


# ---------------------------------------------------------------------------
# Routines: fingerprinting, candidates, approval, execution
# ---------------------------------------------------------------------------

def _normalize_title_for_fp(title: str) -> str:
    s = title.lower()
    s = re.sub(r'["\'][^"\']*["\']', "", s)
    s = re.sub(r"\b[\w./-]+\.[a-z0-9]{1,5}\b", "", s)
    s = re.sub(r"\d+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _files_shape(files: List[str]) -> List[str]:
    shapes = []
    for f in files:
        p = Path(f.strip())
        ext = p.suffix or "<dir>"
        depth = len(p.parts)
        shapes.append(f"{ext}:d{depth}")
    return sorted(set(shapes))


def _normalize_commands(cmds: List[str]) -> List[str]:
    out = []
    for c in cmds:
        c = c.strip()
        if not c:
            continue
        c = re.sub(r'["\'][^"\']*["\']', "<STR>", c)
        c = re.sub(r"\d+", "<N>", c)
        out.append(c)
    return out


def record_routine_fingerprint(
    root: Path,
    task: Dict[str, Any],
    commands: List[str],
    tokens_spent: int,
    cfg: Dict[str, Any],
) -> Optional[Path]:
    rdata = read_json(orch_dir(root) / "routines.json", {"fingerprints": [], "error_counts": {}, "disabled": []})
    norm_title = _normalize_title_for_fp(task["title"])
    norm_cmds = _normalize_commands(commands)
    shape = _files_shape(task.get("files") or [])
    sim_thresh = float(cfg.get("routine_similarity", 0.8))
    thresh = int(cfg.get("routine_threshold", 3))

    matched = None
    for fp in rdata["fingerprints"]:
        if norm_cmds and fp.get("commands") == norm_cmds:
            matched = fp
            break
        ratio = difflib.SequenceMatcher(None, norm_title, fp.get("norm_title", "")).ratio()
        if ratio >= sim_thresh:
            matched = fp
            break

    if matched is None:
        slug = re.sub(r"[^a-z0-9]+", "-", norm_title).strip("-")[:32] or f"routine-{len(rdata['fingerprints'])+1}"
        matched = {
            "name": slug,
            "norm_title": norm_title,
            "shape": shape,
            "commands": norm_cmds,
            "count": 0,
            "tasks": [],
            "tokens_total": 0,
            "candidate_created": False,
        }
        rdata["fingerprints"].append(matched)

    matched["count"] += 1
    matched["tokens_total"] += tokens_spent
    matched["tasks"].append({"id": task["id"], "title": task["title"], "files": task.get("files", [])})

    candidate_path: Optional[Path] = None
    if matched["count"] >= thresh and not matched.get("candidate_created"):
        matched["candidate_created"] = True
        cand_dir = orch_dir(root) / "routines" / "candidates"
        cand_dir.mkdir(parents=True, exist_ok=True)
        candidate_path = cand_dir / f"{matched['name']}.md"
        lines = [
            f"# Routine Candidate: {matched['name']}",
            "",
            f"- Seen: {matched['count']} times",
            f"- Total tokens spent so far: {matched['tokens_total']}",
            f"- File shapes: {', '.join(matched.get('shape') or []) or '(none)'}",
            "",
            "## Example Tasks",
        ]
        for t in matched["tasks"]:
            lines.append(f"- `{t['id']}`: {t['title']} (files: {', '.join(t.get('files') or [])})")
        lines.append("")
        lines.append("## Commands Used")
        for c in matched.get("commands") or ["(none recorded)"]:
            lines.append(f"- `{c}`")
        lines.append("")
        lines.append(f"To approve a script written for this, move/save it and run: `orch.py approve {matched['name']}`")
        candidate_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"[orch] Routine candidate created: .orch/routines/candidates/{candidate_path.name}")

    write_json(orch_dir(root) / "routines.json", rdata)
    return candidate_path


def record_error_fingerprint(root: Path, error_text: str, cfg: Dict[str, Any]) -> None:
    if not error_text.strip():
        return
    rdata = read_json(orch_dir(root) / "routines.json", {"fingerprints": [], "error_counts": {}, "disabled": []})
    norm = re.sub(r"\d+", "<N>", error_text.strip().splitlines()[-1])[:120]
    ec = rdata.setdefault("error_counts", {})
    ec[norm] = ec.get(norm, 0) + 1
    thresh = int(cfg.get("routine_threshold", 3))
    if ec[norm] == thresh:
        cand_dir = orch_dir(root) / "routines" / "candidates"
        cand_dir.mkdir(parents=True, exist_ok=True)
        slug = hashlib.sha1(norm.encode("utf-8")).hexdigest()[:8]
        p = cand_dir / f"known-fix-{slug}.md"
        p.write_text(
            f"# Known Fix Candidate\n\nRepeated failure ({thresh}x):\n```\n{norm}\n```\n",
            encoding="utf-8",
        )
    write_json(orch_dir(root) / "routines.json", rdata)


def parse_routine_header(path: Path) -> Dict[str, str]:
    info: Dict[str, str] = {"name": path.stem, "match": "", "args": "", "verify": ""}
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[:20]
    except OSError:
        return info
    for ln in lines:
        m = re.match(r"^\s*(?:#|//)\s*(routine|match|args|verify)\s*:\s*(.+)$", ln, re.I)
        if m:
            info[m.group(1).lower()] = m.group(2).strip()
    if info.get("routine"):
        info["name"] = info["routine"]
    return info


def list_approved_routines(root: Path) -> List[Dict[str, Any]]:
    rdir = orch_dir(root) / "routines"
    if not rdir.exists():
        return []
    rdata = read_json(orch_dir(root) / "routines.json", {"disabled": []})
    disabled = set(rdata.get("disabled") or [])
    out = []
    for p in sorted(rdir.iterdir()):
        if not p.is_file() or p.suffix not in (".py", ".sh", ".ps1"):
            continue
        hdr = parse_routine_header(p)
        hdr["path"] = p
        hdr["disabled"] = hdr["name"] in disabled
        out.append(hdr)
    return out


def match_routine_for_task(root: Path, task: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    routines = list_approved_routines(root)
    explicit = (task.get("routine") or "").strip()
    if explicit:
        for r in routines:
            if not r["disabled"] and (r["name"] == explicit or r["path"].stem == explicit):
                return r
        return None
    title_l = task["title"].lower()
    for r in routines:
        if r["disabled"]:
            continue
        m = r.get("match", "")
        if not m:
            continue
        cm = re.search(r'title\s+contains\s+["\']([^"\']+)["\']', m, re.I)
        if cm and cm.group(1).lower() in title_l:
            return r
    return None


def execute_routine(root: Path, routine: Dict[str, Any], task: Dict[str, Any], timeout_sec: int) -> Tuple[bool, str]:
    rpath: Path = routine["path"]
    if rpath.suffix == ".py":
        cmd = [sys.executable, str(rpath)]
    elif rpath.suffix == ".ps1":
        cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(rpath)]
    else:
        cmd = ["sh", str(rpath)]

    env = os.environ.copy()
    env["ORCH_TASK_ID"] = task["id"]
    env["ORCH_TASK_TITLE"] = task["title"]
    env["ORCH_TASK_FILES"] = ",".join(task.get("files") or [])

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"Routine execution error: {exc}"

    output = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode != 0:
        return False, f"Routine exited {proc.returncode}:\n{output}"

    verify = routine.get("verify", "").strip()
    if verify:
        try:
            vproc = subprocess.run(
                verify,
                shell=True,
                cwd=str(root),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            if vproc.returncode != 0:
                return False, f"Routine verify failed ({vproc.returncode}):\n{vproc.stdout}\n{vproc.stderr}"
            output += "\n" + vproc.stdout
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, f"Routine verify error: {exc}"
    return True, output


def record_routine_failure(root: Path, routine_name: str) -> bool:
    """Increment consecutive failure count; return True if disabled (>=3)."""
    with _FILE_LOCK:
        rdata = read_json(orch_dir(root) / "routines.json", {"fingerprints": [], "error_counts": {}, "disabled": [], "routine_failures": {}})
        rf = rdata.setdefault("routine_failures", {})
        rf[routine_name] = rf.get(routine_name, 0) + 1
        disabled_now = False
        if rf[routine_name] >= 3:
            dis = rdata.setdefault("disabled", [])
            if routine_name not in dis:
                dis.append(routine_name)
            disabled_now = True
            print(f"[orch] WARNING: routine '{routine_name}' failed 3 times in a row and has been disabled for review.")
        path = orch_dir(root) / "routines.json"
        tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(rdata, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
        return disabled_now


def reset_routine_failure(root: Path, routine_name: str) -> None:
    with _FILE_LOCK:
        rdata = read_json(orch_dir(root) / "routines.json", {"fingerprints": [], "error_counts": {}, "disabled": [], "routine_failures": {}})
        rf = rdata.setdefault("routine_failures", {})
        if rf.get(routine_name, 0) != 0:
            rf[routine_name] = 0
            path = orch_dir(root) / "routines.json"
            tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(rdata, indent=2) + "\n", encoding="utf-8")
            tmp.replace(path)


# ---------------------------------------------------------------------------
# Worker Prompt Building, Execution & Result Handling
# ---------------------------------------------------------------------------

def _build_domain_section(odir: Path, task: Dict[str, Any], max_chars: int = 1400) -> str:
    """Select relevant `.orch/domain.json` entries for a task within `max_chars`."""
    if max_chars <= 0:
        return ""
    dpath = odir / "domain.json"
    if not dpath.exists():
        return ""
    data = read_json(dpath, {})
    entries = list(data.get("entries") or [])
    if not entries:
        return ""

    q_text = f"{task.get('title', '')}\n{task.get('body', '')}".lower()
    q_tokens = set(re.findall(r"[a-z0-9_]{2,}", q_text))
    t_files = [str(f).strip().lstrip("./").rstrip("/") for f in (task.get("files") or []) if f]

    scored: List[Tuple[int, Dict[str, Any]]] = []
    for e in entries:
        score = 3 if int(e.get("priority", 1)) >= 2 else 0
        for ef in (e.get("files") or ()):
            efc = str(ef).strip().lstrip("./").rstrip("/")
            if not efc:
                continue
            for tf in t_files:
                if efc == tf or tf.startswith(efc + "/") or efc.startswith(tf + "/") or (efc.startswith("*.") and tf.endswith(efc[1:])):
                    score += 5
        tags = {str(t).lower() for t in (e.get("tags") or ())}
        title_toks = set(re.findall(r"[a-z0-9_]{2,}", str(e.get("title", "")).lower()))
        content_toks = set(re.findall(r"[a-z0-9_]{2,}", str(e.get("content", "")).lower()))
        score += 3 * len(q_tokens & tags) + 2 * len(q_tokens & title_toks) + len(q_tokens & content_toks)
        if score >= 2:
            scored.append((score, e))

    if not scored:
        return ""
    scored.sort(key=lambda item: (-item[0], -int(item[1].get("priority", 1)), str(item[1].get("id", ""))))

    lines = ["## Domain Knowledge & Preferences"]
    total = len(lines[0]) + 1
    added = 0
    for _, e in scored:
        line = f"- [{e.get('kind', 'rule')}] **{e.get('title', '')}**: {e.get('content', '')}"
        if total + len(line) + 1 > max_chars:
            break
        lines.append(line)
        total += len(line) + 1
        added += 1
    return "\n".join(lines) if added else ""


def build_prompt(root: Path, task: Dict[str, Any], cfg: Dict[str, Any], routine_error: str = "") -> Tuple[Path, str, Dict[str, int]]:
    odir = orch_dir(root)
    proj = (odir / "project.md").read_text(encoding="utf-8", errors="replace") if (odir / "project.md").exists() else ""
    rmap = (odir / "repo-map.md").read_text(encoding="utf-8", errors="replace") if (odir / "repo-map.md").exists() else ""
    idx = (odir / "INDEX.md").read_text(encoding="utf-8", errors="replace") if (odir / "INDEX.md").exists() else ""
    prog = (odir / "progress.md").read_text(encoding="utf-8", errors="replace") if (odir / "progress.md").exists() else ""

    task_sec = f"## Task: {task['id']} — {task['title']}\nFiles: {', '.join(task.get('files') or [])}\n\n{task.get('body', '')}"

    notes_chunks = []
    for nname in task.get("notes") or []:
        npath = odir / "notes" / nname
        if npath.exists():
            notes_chunks.append(f"### Note: {nname}\n" + npath.read_text(encoding="utf-8", errors="replace"))
    notes_sec = "\n\n".join(notes_chunks)

    domain_sec = _build_domain_section(
        odir,
        task,
        max_chars=int(cfg.get("domain_budget_chars", 1400) or 0),
    )

    handoff_sec = ""
    if task.get("handoff"):
        handoff_sec = f"## Handoff Note (Previous Attempt)\n{task['handoff']}\n"
    if routine_error:
        handoff_sec += f"\n## Routine Fallback Error\n{routine_error}\n"

    outbox_path = (odir / "outbox" / f"{task['id']}.md").as_posix()
    rules_sec = REPORTING_RULES.format(
        outbox_path=outbox_path,
        files=", ".join(task.get("files") or ["(any)"]),
    )

    sections = [
        ("project", proj),
        ("repo_map", rmap),
        ("index", idx),
        ("progress", prog),
        ("task", task_sec),
        ("domain", domain_sec),
        ("notes", notes_sec),
        ("handoff", handoff_sec),
        ("rules", rules_sec),
    ]
    parts = {k: estimate_tokens(v) for k, v in sections if v}
    full = "\n\n".join(v.strip() for _, v in sections if v.strip()) + "\n"

    inbox_path = odir / "inbox" / f"{task['id']}.md"
    inbox_path.write_text(full, encoding="utf-8")

    warn_lim = int(cfg.get("warn_prompt_tokens", 12000))
    est_tot = estimate_tokens(full)
    if warn_lim > 0 and est_tot > warn_lim and parts:
        biggest = max(parts.items(), key=lambda kv: kv[1])
        print(f"[orch] WARNING: prompt for {task['id']} ~{est_tot} tokens (> {warn_lim}); largest section: {biggest[0]} ({biggest[1]} tok)")

    return inbox_path, full, parts


def parse_outbox(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    data: Dict[str, Any] = {
        "status": "",
        "summary": "",
        "files": [],
        "notes": [],
        "commands": [],
        "next": "",
        "raw": text,
    }
    cur_key: Optional[str] = None
    for line in text.splitlines():
        m = re.match(r"^(STATUS|SUMMARY|FILES|NOTES|COMMANDS|NEXT)\s*:\s*(.*)$", line.strip())
        if m:
            cur_key = m.group(1).lower()
            val = m.group(2).strip()
            if cur_key in ("files", "notes"):
                data[cur_key] = split_csv(val)
            elif cur_key == "commands":
                if val:
                    data["commands"].append(val)
            else:
                data[cur_key] = val
        elif cur_key == "commands" and line.strip():
            data["commands"].append(line.strip())
        elif cur_key == "next" and line.strip():
            data["next"] = (data["next"] + "\n" + line.strip()).strip()
    data["status"] = data["status"].lower()
    return data


def _build_handoff(attempt: int, reason: str, next_info: str, log_tail: str) -> str:
    return (
        f"Attempt {attempt} failed/incomplete: {reason}\n"
        f"Worker NEXT: {next_info or '(none)'}\n"
        f"Reminder: check owned files with `git diff` before redoing anything.\n"
        f"Last 25 log lines:\n```\n{log_tail}\n```"
    )


def _run_in_terminal(
    root: Path,
    task: Dict[str, Any],
    cmd: List[str],
    prompt_mode: str,
    inbox_path: Path,
    outbox_path: Path,
    timeout_sec: int,
) -> Optional[Tuple[int, str, bool]]:
    """Launch `cmd` in a visible OS terminal window and wait for completion.
    Returns `(exit_code, stdout_text, timed_out)` or `None` if no GUI terminal is available.
    """
    logs_dir = orch_dir(root) / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    tid = re.sub(r"[^A-Za-z0-9_.-]+", "_", task["id"])
    raw_log = logs_dir / f"{tid}.raw.log"
    exit_file = logs_dir / f"{tid}.exit"
    done_file = logs_dir / f"{tid}.done"
    for p in (raw_log, exit_file, done_file):
        if p.exists():
            p.unlink()

    if os.name == "nt":
        runner = logs_dir / f"{tid}.run.cmd"
        cmdline = subprocess.list2cmdline(cmd)
        if prompt_mode == "stdin":
            cmdline = f"{cmdline} < {subprocess.list2cmdline([str(inbox_path)])}"
        script = (
            "@echo off\r\n"
            f"cd /d {subprocess.list2cmdline([str(root)])}\r\n"
            f"set ORCH_TASK_ID={task['id']}\r\n"
            f"set ORCH_OUTBOX={outbox_path}\r\n"
            f"set ORCH_PROMPT_FILE={inbox_path}\r\n"
            f"echo === [orch] Task {task['id']}: {task['title']} ===\r\n"
            f"{cmdline} > {subprocess.list2cmdline([str(raw_log)])} 2>&1\r\n"
            "set RC=%ERRORLEVEL%\r\n"
            f"echo %RC% > {subprocess.list2cmdline([str(exit_file)])}\r\n"
            f"type {subprocess.list2cmdline([str(raw_log)])}\r\n"
            f"echo done > {subprocess.list2cmdline([str(done_file)])}\r\n"
        )
        runner.write_text(script, encoding="utf-8")
        try:
            subprocess.Popen(["cmd", "/c", "start", f"orch-{tid}", "cmd", "/c", str(runner)])
        except OSError:
            return None
    else:
        runner = logs_dir / f"{tid}.run.sh"
        quoted_cmd = " ".join(shlex.quote(c) for c in cmd)
        if prompt_mode == "stdin":
            quoted_cmd = f"{quoted_cmd} < {shlex.quote(str(inbox_path))}"
        script = (
            "#!/usr/bin/env bash\n"
            f"cd {shlex.quote(str(root))}\n"
            f"export ORCH_TASK_ID={shlex.quote(task['id'])}\n"
            f"export ORCH_OUTBOX={shlex.quote(str(outbox_path))}\n"
            f"export ORCH_PROMPT_FILE={shlex.quote(str(inbox_path))}\n"
            f"echo \"=== [orch] Task {task['id']}: {task['title']} ===\"\n"
            f"({quoted_cmd}) 2>&1 | tee {shlex.quote(str(raw_log))}\n"
            "RC=${PIPESTATUS[0]}\n"
            f"echo \"$RC\" > {shlex.quote(str(exit_file))}\n"
            f"echo \"done\" > {shlex.quote(str(done_file))}\n"
            "echo \"=== [orch] Finished (exit=$RC) ===\"\n"
        )
        runner.write_text(script, encoding="utf-8")
        runner.chmod(0o755)

        launched = False
        if sys.platform == "darwin":
            osa = f'tell application "Terminal" to do script "bash {shlex.quote(str(runner))}"'
            try:
                proc = subprocess.run(["osascript", "-e", osa], capture_output=True, text=True, timeout=15)
                launched = proc.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                launched = False
        else:
            for term_cmd in (
                ["gnome-terminal", "--", "bash", str(runner)],
                ["konsole", "-e", "bash", str(runner)],
                ["x-terminal-emulator", "-e", "bash", str(runner)],
                ["xterm", "-e", "bash", str(runner)],
            ):
                if shutil.which(term_cmd[0]):
                    try:
                        subprocess.Popen(term_cmd)
                        launched = True
                        break
                    except OSError:
                        pass
        if not launched:
            return None

    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        if done_file.exists():
            break
        time.sleep(0.5)

    timed_out = not done_file.exists()
    stdout_text = raw_log.read_text(encoding="utf-8", errors="replace") if raw_log.exists() else ""
    if timed_out:
        stdout_text += "\n[TIMEOUT]\n"
        return -1, stdout_text, True
    try:
        exit_code = int(exit_file.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        exit_code = -1
    return exit_code, stdout_text, False


def run_worker_task(
    root: Path,
    task: Dict[str, Any],
    cfg: Dict[str, Any],
    routine_error: str = "",
) -> Dict[str, Any]:
    odir = orch_dir(root)
    outbox_path = odir / "outbox" / f"{task['id']}.md"
    if outbox_path.exists():
        outbox_path.unlink()

    inbox_path, prompt_text, parts = build_prompt(root, task, cfg, routine_error=routine_error)
    model_key = task.get("model", "low")
    model_name = (cfg.get("models") or {}).get(model_key, model_key)

    raw_cmd = cfg.get("worker_cmd") or DEFAULT_CONFIG["worker_cmd"]
    prompt_mode = cfg.get("prompt_mode")
    if not prompt_mode:
        if any("{prompt_file}" in str(c) for c in raw_cmd):
            prompt_mode = "file"
        elif any("{prompt}" in str(c) for c in raw_cmd):
            prompt_mode = "arg"
        else:
            prompt_mode = "stdin"

    cmd: List[str] = []
    for tok in raw_cmd:
        s = str(tok)
        s = s.replace("{prompt_file}", str(inbox_path))
        s = s.replace("{prompt}", prompt_text)
        s = s.replace("{model}", str(model_name))
        s = s.replace("{task_id}", task["id"])
        cmd.append(s)

    timeout_sec = int(cfg.get("task_timeout_sec", 1800))
    log_path = odir / "logs" / f"{task['id']}.log"

    t0 = time.time()
    timed_out = False
    exit_code = -1
    stdout_text = ""

    env = os.environ.copy()
    env["ORCH_TASK_ID"] = task["id"]
    env["ORCH_OUTBOX"] = str(outbox_path)
    env["ORCH_PROMPT_FILE"] = str(inbox_path)

    use_terminal = bool(cfg.get("spawn_terminal", True))
    term_res = None
    if use_terminal:
        term_res = _run_in_terminal(root, task, cmd, prompt_mode, inbox_path, outbox_path, timeout_sec)

    if term_res is not None:
        exit_code, stdout_text, timed_out = term_res
    else:
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(root),
                env=env,
                input=prompt_text if prompt_mode == "stdin" else None,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            exit_code = proc.returncode
            stdout_text = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout_text = ((exc.stdout or "") if isinstance(exc.stdout, str) else "") + "\n[TIMEOUT]\n"
        except OSError as exc:
            stdout_text = f"[OS_ERROR] {exc}\n"

    duration = time.time() - t0
    with log_path.open("a", encoding="utf-8") as lf:
        lf.write(f"\n=== Attempt {task['attempts'] + 1} ({now_iso()}) exit={exit_code} timeout={timed_out} ===\n")
        lf.write(stdout_text + "\n")

    outbox = parse_outbox(outbox_path)
    out_raw = outbox["raw"] if outbox else ""
    pt, ot, ct, exact = parse_usage_from_log(stdout_text, cfg, prompt_text, out_raw + "\n" + stdout_text)

    return {
        "exit_code": exit_code,
        "timed_out": timed_out,
        "duration": duration,
        "stdout": stdout_text,
        "outbox": outbox,
        "prompt_tokens": pt,
        "output_tokens": ot,
        "cached_tokens": ct,
        "exact": exact,
        "parts": parts,
        "model_name": model_name,
    }


def _requeue_or_fail(
    root: Path,
    task: Dict[str, Any],
    cfg: Dict[str, Any],
    reason: str,
    next_info: str,
    log_tail: str,
) -> None:
    max_att = int(cfg.get("max_attempts", 3))
    max_tok = int(cfg.get("max_tokens_per_task", 0))
    if max_tok > 0 and task.get("tokens_used", 0) >= max_tok:
        task["status"] = "failed"
        task["failed_reason"] = f"max_tokens_per_task exceeded ({task['tokens_used']} >= {max_tok})"
        return
    err_sig = f"{reason.strip()}|{next_info.strip()}"
    if task.get("last_error_sig") == err_sig:
        task["status"] = "blocked"
        task["blocked_reason"] = f"Repeated identical failure (stopped to avoid loop/token waste): {reason}"
        record_error_fingerprint(root, reason, cfg)
        return
    task["last_error_sig"] = err_sig
    if task["attempts"] >= max_att:
        task["status"] = "failed"
        task["failed_reason"] = f"max_attempts ({max_att}) reached: {reason}"
        return
    task["status"] = "pending"
    task["handoff"] = _build_handoff(task["attempts"], reason, next_info, log_tail)
    record_error_fingerprint(root, reason, cfg)


def preflight_task(
    root: Path,
    task: Dict[str, Any],
    tasks: Dict[str, Any],
    cfg: Dict[str, Any],
    routine: Optional[Dict[str, Any]],
) -> Optional[str]:
    """Validate task readiness before spending tokens. Returns block/fail reason or None if OK."""
    for dep in task.get("depends_on") or []:
        if dep == task["id"]:
            return f"self-dependency on '{dep}'"
        dt = tasks.get(dep)
        if not dt:
            return f"missing dependency '{dep}'"
        if dt.get("status") in ("failed", "blocked"):
            return f"dependency '{dep}' is {dt.get('status')}"

    max_tok = int(cfg.get("max_tokens_per_task", 0))
    if max_tok > 0 and int(task.get("tokens_used", 0)) >= max_tok:
        return f"max_tokens_per_task exceeded ({task.get('tokens_used', 0)} >= {max_tok})"

    max_att = int(cfg.get("max_attempts", 3))
    if int(task.get("attempts", 0)) >= max_att:
        return f"max_attempts ({max_att}) reached"

    if routine is None:
        if not (task.get("body") or "").strip():
            return "empty task body; planner must specify goal and Done check"
        raw_cmd = cfg.get("worker_cmd") or DEFAULT_CONFIG["worker_cmd"]
        exe = str(raw_cmd[0]) if raw_cmd else ""
        if not exe or (not shutil.which(exe) and not Path(exe).exists()):
            return f"worker_cmd executable '{exe}' not found"
        max_prompt = int(cfg.get("max_prompt_tokens", 0))
        if max_prompt > 0:
            _, prompt_text, _ = build_prompt(root, task, cfg)
            est = estimate_tokens(prompt_text)
            if est > max_prompt:
                return f"prompt ~{est} tokens exceeds max_prompt_tokens ({max_prompt})"
    return None


# ---------------------------------------------------------------------------
# Orchestrator Run Loop
# ---------------------------------------------------------------------------

def _is_runnable(
    root: Path,
    task: Dict[str, Any],
    tasks: Dict[str, Any],
    running_files: List[List[str]],
) -> bool:
    if task.get("status") != "pending":
        return False
    for dep in task.get("depends_on") or []:
        dt = tasks.get(dep)
        if not dt or dt.get("status") != "done":
            return False
    tfiles = task.get("files") or []
    for rf in running_files:
        if paths_overlap(root, tfiles, rf):
            return False
    return True


def run_queue(root: Path, dry_run: bool = False, watch: bool = False) -> int:
    if not orch_dir(root).exists():
        print("Error: .orch/ not found. Run `orch.py init` first.", file=sys.stderr)
        return 1

    cfg = load_config(root)
    state = load_state(root)

    if dry_run:
        for w in ingest_plan(root, state):
            print(w)
        tasks = state["tasks"]
        running_files: List[List[str]] = []
        would_start = []
        for tid in sorted(tasks):
            t = tasks[tid]
            if _is_runnable(root, t, tasks, running_files):
                would_start.append(t)
                running_files.append(t.get("files") or [])
        if not would_start:
            print("[dry-run] No runnable tasks.")
        else:
            for t in would_start:
                r = match_routine_for_task(root, t)
                kind = f"routine:{r['name']}" if r else f"model:{t['model']}"
                print(f"[dry-run] Would start {t['id']} ({kind}) — {t['title']}")
        return 0

    max_parallel = max(1, int(cfg.get("max_parallel", 3)))
    daily_budget = int(cfg.get("daily_token_budget", 0))
    budget_warned = False

    def execute_one(tid: str) -> Tuple[str, str, Any, Optional[Dict[str, Any]]]:
        t = state["tasks"][tid]
        routine = match_routine_for_task(root, t)
        if routine is not None:
            t0 = time.time()
            ok, rout_out = execute_routine(root, routine, t, int(cfg.get("task_timeout_sec", 1800)))
            dur = time.time() - t0
            if ok:
                reset_routine_failure(root, routine["name"])
                return tid, "routine_ok", {"duration": dur, "output": rout_out}, routine
            record_routine_failure(root, routine["name"])
            # Fall back to model worker if within budget
            if daily_budget > 0 and tokens_used_today(root) >= daily_budget:
                return tid, "budget_blocked", {"routine_error": rout_out}, routine
            res = run_worker_task(root, t, cfg, routine_error=rout_out)
            return tid, "worker", res, None
        res = run_worker_task(root, t, cfg)
        return tid, "worker", res, None

    while True:
        cfg = load_config(root)
        for w in ingest_plan(root, state):
            print(w)
        save_state(root, state)

        tasks = state["tasks"]
        budget_hit = daily_budget > 0 and tokens_used_today(root) >= daily_budget
        if budget_hit and not budget_warned:
            print(f"[orch] Daily token budget ({daily_budget}) reached; pausing model workers (routines still run).")
            budget_warned = True

        running_files: List[List[str]] = []
        to_launch: List[str] = []
        for tid in sorted(tasks):
            if len(to_launch) >= max_parallel:
                break
            t = tasks[tid]
            if t.get("status") != "pending":
                continue
            routine = match_routine_for_task(root, t)
            # Pre-flight dependency/executable/body/budget checks before launching
            pf_err = preflight_task(root, t, tasks, cfg, routine)
            if pf_err and ("dependency" in pf_err or "max_" in pf_err or "empty task body" in pf_err or "not found" in pf_err or "max_prompt_tokens" in pf_err):
                t["status"] = "failed" if "max_tokens" in pf_err or "max_attempts" in pf_err else "blocked"
                if t["status"] == "failed":
                    t["failed_reason"] = pf_err
                else:
                    t["blocked_reason"] = pf_err
                print(f"[orch] PREFLIGHT {t['status'].upper()} {tid}: {pf_err}")
                continue
            if not _is_runnable(root, t, tasks, running_files):
                continue
            if budget_hit and routine is None:
                continue
            t["status"] = "running"
            running_files.append(t.get("files") or [])
            to_launch.append(tid)

        if not to_launch:
            save_state(root, state)
            if watch:
                time.sleep(2)
                continue
            break

        save_state(root, state)
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(to_launch)) as pool:
            futs = [pool.submit(execute_one, tid) for tid in to_launch]
            for fut in concurrent.futures.as_completed(futs):
                tid, kind, payload, routine = fut.result()
                t = state["tasks"][tid]
                t["attempts"] = int(t.get("attempts", 0)) + 1

                if kind == "budget_blocked":
                    t["status"] = "pending"
                    t["handoff"] = _build_handoff(
                        t["attempts"],
                        "Routine failed and daily_token_budget reached",
                        payload.get("routine_error", ""),
                        "",
                    )
                    continue

                if kind == "routine_ok":
                    t["status"] = "done"
                    t["summary"] = f"Completed via routine `{routine['name']}`"
                    record_usage(
                        root,
                        tid,
                        t["attempts"],
                        f"routine:{routine['name']}",
                        "routine",
                        0,
                        0,
                        0,
                        payload["duration"],
                        True,
                        {},
                        status="done",
                    )
                    append_progress(root, t, t["summary"], cfg, state)
                    sync_docs(root, cfg)
                    check_freshness(root)
                    print(f"[orch] DONE (routine) {tid}")
                    continue

                # Worker result
                pt = int(payload["prompt_tokens"])
                ot = int(payload["output_tokens"])
                ct = int(payload["cached_tokens"])
                t["tokens_used"] = int(t.get("tokens_used", 0)) + pt + ot
                outbox = payload["outbox"]
                log_tail = "\n".join((payload["stdout"] or "").splitlines()[-25:])

                if payload["timed_out"]:
                    record_usage(
                        root, tid, t["attempts"], payload["model_name"], "worker",
                        pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status="timeout"
                    )
                    _requeue_or_fail(root, t, cfg, "worker timed out", "", log_tail)
                    print(f"[orch] RETRY/FAIL (timeout) {tid} -> {t['status']}")
                    continue

                if outbox is None:
                    record_usage(
                        root, tid, t["attempts"], payload["model_name"], "worker",
                        pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status="no_outbox"
                    )
                    _requeue_or_fail(
                        root, t, cfg, f"no outbox file (exit={payload['exit_code']})", "", log_tail
                    )
                    print(f"[orch] RETRY/FAIL (no outbox) {tid} -> {t['status']}")
                    continue

                ostatus = outbox["status"]
                if ostatus == "blocked":
                    t["status"] = "blocked"
                    t["blocked_reason"] = outbox.get("next") or outbox.get("summary") or "blocked"
                    record_usage(
                        root, tid, t["attempts"], payload["model_name"], "worker",
                        pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status="blocked"
                    )
                    print(f"[orch] BLOCKED {tid}: {t['blocked_reason']}")
                    continue

                if ostatus == "done" and payload["exit_code"] == 0:
                    # Freshness check: did worker touch files covered by notes without updating/listing them?
                    changed_files = outbox.get("files") or []
                    reported_notes = [n.lower() for n in (outbox.get("notes") or [])]
                    none_needed = any("none needed" in n for n in reported_notes)
                    notes_meta = scan_notes(root)
                    missing_note_updates = []
                    for nm in notes_meta:
                        if note_covers_any_changed_file(root, nm, changed_files):
                            is_reported = nm["name"].lower() in reported_notes or none_needed
                            if nm["status"] == "STALE" and not is_reported:
                                missing_note_updates.append(nm["name"])
                    if missing_note_updates:
                        record_usage(
                            root, tid, t["attempts"], payload["model_name"], "worker",
                            pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status="stale_notes"
                        )
                        _requeue_or_fail(
                            root,
                            t,
                            cfg,
                            f"covered notes not updated: {', '.join(missing_note_updates)}",
                            f"Update note(s): {', '.join(missing_note_updates)} (or set NOTES: none needed)",
                            log_tail,
                        )
                        print(f"[orch] REJECTED (stale notes {missing_note_updates}) {tid} -> {t['status']}")
                        continue

                    # Update verified hash for notes that were updated/confirmed
                    for nm in notes_meta:
                        if nm["name"].lower() in reported_notes or (
                            none_needed and note_covers_any_changed_file(root, nm, changed_files)
                        ):
                            update_note_verified(nm["path"], nm["current_hash"])

                    t["status"] = "done"
                    t["summary"] = outbox.get("summary") or "Completed"
                    record_usage(
                        root, tid, t["attempts"], payload["model_name"], "worker",
                        pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status="done"
                    )
                    append_progress(root, t, t["summary"], cfg, state)
                    sync_docs(root, cfg)
                    check_freshness(root)
                    record_routine_fingerprint(root, t, outbox.get("commands") or [], pt + ot, cfg)
                    print(f"[orch] DONE {tid}: {t['summary']}")
                else:
                    record_usage(
                        root, tid, t["attempts"], payload["model_name"], "worker",
                        pt, ot, ct, payload["duration"], payload["exact"], payload["parts"], status=ostatus or "error"
                    )
                    _requeue_or_fail(
                        root,
                        t,
                        cfg,
                        f"status={ostatus or 'unknown'} exit={payload['exit_code']}",
                        outbox.get("next", ""),
                        log_tail,
                    )
                    print(f"[orch] RETRY/FAIL {tid} -> {t['status']}")

        save_state(root, state)

    print("\n" + format_status(root))
    print("\n" + format_usage_report(root))
    return 0


# ---------------------------------------------------------------------------
# CLI Commands
# ---------------------------------------------------------------------------

def format_status(root: Path) -> str:
    state = load_state(root)
    ingest_plan(root, state)
    tasks = state.get("tasks") or {}
    if not tasks:
        return "Tasks: (none in .orch/plan/)"
    lines = ["Tasks:"]
    for tid in sorted(tasks):
        t = tasks[tid]
        lines.append(
            f"  [{t['status']:7}] {tid:20} model={t.get('model','low'):6} "
            f"att={t.get('attempts',0)} tok={t.get('tokens_used',0):6}  {t.get('title','')}"
        )
    return "\n".join(lines)


def cmd_init(root: Path, args: argparse.Namespace) -> int:
    agent = getattr(args, "agent", None)
    init_orch(root, agent=agent)
    suffix = f" (worker agent: {agent})" if agent else ""
    print(f"Initialized .orch/ in {root}{suffix}")
    return 0


def cmd_run(root: Path, args: argparse.Namespace) -> int:
    if getattr(args, "terminal", None) is not None:
        cfg = load_config(root)
        cfg["spawn_terminal"] = bool(args.terminal)
        write_json(orch_dir(root) / "config.json", cfg)
    return run_queue(root, dry_run=args.dry_run, watch=args.watch)


def cmd_status(root: Path, _args: argparse.Namespace) -> int:
    print(format_status(root))
    return 0


def cmd_retry(root: Path, args: argparse.Namespace) -> int:
    state = load_state(root)
    t = state.get("tasks", {}).get(args.task_id)
    if not t:
        print(f"Task '{args.task_id}' not found.", file=sys.stderr)
        return 1
    t["status"] = "pending"
    t["attempts"] = 0
    t["failed_reason"] = ""
    t["blocked_reason"] = ""
    save_state(root, state)
    print(f"Reset '{args.task_id}' to pending (attempts=0).")
    return 0


def cmd_check(root: Path, _args: argparse.Namespace) -> int:
    clean, msgs = check_freshness(root)
    sync_docs(root)
    for m in msgs:
        print(m)
    if clean:
        print("Freshness check: OK")
        return 0
    return 1


def cmd_sync(root: Path, _args: argparse.Namespace) -> int:
    sync_docs(root)
    print("Regenerated .orch/repo-map.md and .orch/INDEX.md")
    return 0


def cmd_usage(root: Path, args: argparse.Namespace) -> int:
    print(format_usage_report(root, by=args.by, since=args.since))
    return 0


def cmd_log_usage(root: Path, args: argparse.Namespace) -> int:
    record_usage(
        root,
        task_id=args.task,
        attempt=1,
        model=args.model,
        source=args.source,
        prompt_tokens=args.prompt,
        output_tokens=args.output,
        cached_tokens=0,
        duration_sec=0.0,
        exact=True,
        parts={},
        status="done",
    )
    print(f"Recorded usage for {args.task} ({args.source}/{args.model}): prompt={args.prompt}, output={args.output}")
    return 0


def cmd_routines(root: Path, _args: argparse.Namespace) -> int:
    approved = list_approved_routines(root)
    cand_dir = orch_dir(root) / "routines" / "candidates"
    cands = sorted(cand_dir.iterdir()) if cand_dir.exists() else []
    rdata = read_json(orch_dir(root) / "routines.json", {"fingerprints": []})
    print("Approved routines:")
    if not approved:
        print("  (none)")
    for r in approved:
        dis = " [DISABLED]" if r["disabled"] else ""
        print(f"  - {r['name']}{dis} ({r['path'].name}) match={r['match'] or '-'} verify={r['verify'] or '-'}")
    print("Built-in routines: sync-docs, run-tests-lint, compact-progress, check-stale, usage-report")
    print("Candidates:")
    if not cands:
        print("  (none)")
    for c in cands:
        print(f"  - {c.name}")
    print("Repeat counters:")
    for fp in rdata.get("fingerprints") or []:
        print(f"  - {fp['name']}: count={fp['count']} tokens={fp['tokens_total']}")
    return 0


def cmd_approve(root: Path, args: argparse.Namespace) -> int:
    cand_dir = orch_dir(root) / "routines" / "candidates"
    rdir = orch_dir(root) / "routines"
    matches = [p for p in (cand_dir.iterdir() if cand_dir.exists() else []) if p.stem == args.candidate or p.name == args.candidate]
    if not matches:
        print(f"Candidate '{args.candidate}' not found in .orch/routines/candidates/.", file=sys.stderr)
        return 1
    for src in matches:
        dst = rdir / src.name
        shutil.move(str(src), str(dst))
        print(f"Approved routine: {dst.relative_to(root)}")
    return 0


def cmd_builtin(root: Path, args: argparse.Namespace) -> int:
    cfg = load_config(root)
    state = load_state(root)
    name = args.name
    if name == "sync-docs":
        sync_docs(root, cfg)
        print("Built-in sync-docs complete.")
        return 0
    if name == "compact-progress":
        changed = compact_progress(root, cfg, state)
        save_state(root, state)
        print("Compacted progress.md." if changed else "Progress within budget; no compaction needed.")
        return 0
    if name == "check-stale":
        return cmd_check(root, args)
    if name == "usage-report":
        print(format_usage_report(root))
        return 0
    if name == "run-tests-lint":
        rc = 0
        for label, cmd in (("test_cmd", cfg.get("test_cmd")), ("lint_cmd", cfg.get("lint_cmd"))):
            if cmd:
                proc = subprocess.run(cmd, shell=True, cwd=str(root))
                print(f"{label} exited {proc.returncode}")
                if proc.returncode != 0:
                    rc = proc.returncode
        return rc
    print(f"Unknown built-in routine: {name}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="orch.py", description="Planner/Worker Orchestrator (v2)")
    p.add_argument("--root", default=".", help="Repository root (default: current directory)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pinit = sub.add_parser("init", help="Initialize .orch/ in the repo")
    pinit.add_argument("--agent", choices=sorted(AGENT_PRESETS), default=None,
                       help="Configure worker_cmd and models for a coding agent CLI")

    prun = sub.add_parser("run", help="Process task queue")
    prun.add_argument("--watch", action="store_true", help="Keep watching .orch/plan/")
    prun.add_argument("--dry-run", action="store_true", help="Show what would start")
    prun.add_argument("--terminal", dest="terminal", action="store_true", default=None, help="Open terminal window per worker")
    prun.add_argument("--no-terminal", dest="terminal", action="store_false", help="Run workers headless without terminal window")

    sub.add_parser("status", help="Show task status")

    pretry = sub.add_parser("retry", help="Reset a failed or blocked task to pending")
    pretry.add_argument("task_id")

    sub.add_parser("check", help="Check note freshness (exit 1 if stale)")
    sub.add_parser("sync", help="Regenerate repo-map.md and INDEX.md")

    pusg = sub.add_parser("usage", help="Print token usage report")
    pusg.add_argument("--by", choices=["task", "model", "day"], default=None)
    pusg.add_argument("--since", default=None, help="YYYY-MM-DD")

    plog = sub.add_parser("log-usage", help="Manually log planner/external token usage")
    plog.add_argument("--task", required=True)
    plog.add_argument("--prompt", type=int, required=True)
    plog.add_argument("--output", type=int, required=True)
    plog.add_argument("--model", required=True)
    plog.add_argument("--source", default="planner")

    sub.add_parser("routines", help="List routines, candidates, and repeat counters")

    papp = sub.add_parser("approve", help="Approve a candidate routine")
    papp.add_argument("candidate")

    pbi = sub.add_parser("builtin", help="Run a built-in zero-token routine")
    pbi.add_argument("name", choices=["sync-docs", "run-tests-lint", "compact-progress", "check-stale", "usage-report"])

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    dispatch = {
        "init": cmd_init,
        "run": cmd_run,
        "status": cmd_status,
        "retry": cmd_retry,
        "check": cmd_check,
        "sync": cmd_sync,
        "usage": cmd_usage,
        "log-usage": cmd_log_usage,
        "routines": cmd_routines,
        "approve": cmd_approve,
        "builtin": cmd_builtin,
    }
    return dispatch[args.cmd](root, args)


if __name__ == "__main__":
    raise SystemExit(main())
