"""Per-project `.orch/` initialization and SessionStart context injection."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Optional, Tuple

from .. import orch
from . import domain


def _is_valid_project_root(repo_root: str) -> bool:
    if not repo_root:
        return False
    ap = os.path.abspath(repo_root)
    home = os.path.abspath(os.path.expanduser("~"))
    if ap in ("/", home):
        return False
    return os.path.isdir(ap)


def ensure_project_orch(repo_root: str) -> Tuple[bool, Path]:
    """Ensure `<repo_root>/.orch/` and `<repo_root>/.orch/orch.py` exist."""
    root = Path(repo_root).resolve()
    created = orch.init_orch(root)
    src_orch = Path(orch.__file__).resolve()
    dst_orch = orch.orch_dir(root) / "orch.py"
    if src_orch.exists():
        if not dst_orch.exists() or dst_orch.stat().st_size != src_orch.stat().st_size:
            shutil.copy2(src_orch, dst_orch)
    return created, orch.orch_dir(root)


def build_session_context(repo_root: str) -> Tuple[Optional[str], Optional[str]]:
    """Initialize/sync `.orch/` for `repo_root` and return `(context_text, notice_text)`."""
    if not _is_valid_project_root(repo_root):
        return None, None
    root = Path(repo_root).resolve()
    created, odir = ensure_project_orch(str(root))
    cfg = orch.load_config(root)
    orch.sync_docs(root, cfg)
    clean, _ = orch.check_freshness(root)
    state = orch.load_state(root)
    orch.ingest_plan(root, state)
    orch.save_state(root, state)

    tasks = state.get("tasks") or {}
    counts = {"pending": 0, "running": 0, "done": 0, "blocked": 0, "failed": 0}
    for t in tasks.values():
        st = t.get("status", "pending")
        counts[st] = counts.get(st, 0) + 1

    parts = [
        f"## Project Orchestrator (`.orch/` in `{root.name}`)",
        "- Role: IDE acts as **Planner** (see `.orch/PLANNER.md`); workers run via `te orch run` or `python3 .orch/orch.py run`.",
        f"- Queue: pending={counts['pending']}, running={counts['running']}, done={counts['done']}, blocked={counts['blocked']}, failed={counts['failed']}.",
    ]
    proj_path = odir / "project.md"
    if proj_path.exists():
        proj_txt = proj_path.read_text(encoding="utf-8", errors="replace").strip()
        if proj_txt:
            parts.append("### `.orch/project.md`\n" + "\n".join(proj_txt.splitlines()[:40]))
    if not clean and (odir / "stale.md").exists():
        stale_txt = (odir / "stale.md").read_text(encoding="utf-8", errors="replace").strip()
        if stale_txt:
            parts.append("### Stale Notes Warning (`.orch/stale.md`)\n" + stale_txt)

    if not domain.domain_json_path(root).exists():
        domain.scan_repo_domain(root)
    dom_ctx, _ = domain.build_session_domain_context(root)
    if dom_ctx:
        parts.append(dom_ctx)

    notice = None
    if created:
        notice = (
            f"TokenEconomizer: initialized `.orch/` and `.orch/orch.py` in `{root}` "
            f"(see `.orch/PLANNER.md`, run with `te orch run`)."
        )
    return "\n\n".join(parts), notice
