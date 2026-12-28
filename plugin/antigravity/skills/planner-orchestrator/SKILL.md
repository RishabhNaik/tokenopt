---
name: planner-orchestrator
description: Use `.orch/` Planner/Worker Orchestrator (v2) to plan tasks into `.orch/plan/`, run parallel CLI workers, track token usage, enforce note freshness, and automate repeated work into zero-token routines.
---

# Planner / Worker Orchestrator (`.orch/`)

TokenEconomizer automatically initializes `.orch/` and `.orch/orch.py` for every project you open.

## Roles
- **Planner (this IDE agent)**: Updates `.orch/project.md`, writes self-contained task files in `.orch/plan/NN-name.md`, reviews `.orch/progress.md` / `.orch/outbox/*` / `.orch/stale.md`, and approves routines. **Never implements.**
- **Orchestrator (`te orch` or `python3 .orch/orch.py`)**: Schedules tasks respecting `depends_on`, file locks, and token budgets.
- **Workers**: Non-interactive CLI instances (`agy --model ... -p ...`) that execute one task and write `.orch/outbox/<id>.md`.

## Commands
- `te orch status` — show task queue, attempts, and tokens used
- `te orch run` (or `te orch run --dry-run` / `--watch`) — run queued tasks
- `te orch usage [--by task|model|day]` — show exact/estimated token report, retry cost, and routine savings
- `te orch check` / `te orch sync` — verify note freshness and regenerate `repo-map.md` + `INDEX.md`
- `te orch routines` / `te orch approve <candidate>` — inspect repeat candidates and approve zero-token routines
- `te config set orch=off` — disable automatic `.orch/` injection for a project
