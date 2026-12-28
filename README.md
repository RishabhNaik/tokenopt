# tokenopt

**tokenopt** is a token optimization, domain-personalization, live context-observability, and task orchestration toolkit that works with **any coding agent** (**Claude Code**, **Codex**, **GitHub Copilot CLI**, **Pi**, **opencode**, and **Antigravity**).

It helps you track where tokens go, harness project-specific domain knowledge without bloating context, prevent retry loops, turn repeated manual edits into reusable variables/routines, and run multi-task plans in parallel with strict token budgets.

---

## Key Features

- **Antigravity IDE & CLI Integration (`plugin/antigravity/`, `tokeneconomizer/trace/antigravity.py`)**
  - Hooks into `SessionStart`, `PreToolUse`, `PostToolUse`, and `SessionEnd`.
  - Parses session transcripts and tracks exact/estimated token usage, cache hits, cache misses, compactions, and context jumps.
- **Live Context & Cache Dashboard (`tokeneconomizer/plugin/antigravity_mcp.py`, `plugin/antigravity/app.html`)**
  - Real-time dashboard showing Project Effective Tokens, Trace Cache Hit %, Cache Misses & Compactions, Context & Cache Timeline, Largest Context Jumps, and Efficiency Controls.
- **Frequent-Change Variable Detection (`tokeneconomizer/plugin/changes.py`)**
  - Logs repeated edits to the same targets/patterns and surfaces candidates to extract into variables or config instead of hardcoding changes repeatedly.
- **Project Personalization & Domain Knowledge (`tokeneconomizer/plugin/domain.py`, `te domain`)**
  - Stores per-project domain rules, glossary terms, key entities, and user preferences in `.orch/domain.json` (mirrored to `.orch/DOMAIN.md`).
  - Zero-token bootstrapping from docs/notes (`te domain scan`) and automatic capture of explicit preferences/rules from chat prompts.
  - Token-budgeted retrieval: injects only relevant domain entries per prompt or orchestrator task without bloating context.
- **Planner / Worker Orchestrator (`orch.py`, `te orch`)**
  - **Per-project `.orch/` auto-initialization**: automatically sets up `.orch/` in active git repositories and injects bounded `project.md` / `stale.md` context at session start.
  - **Dependency & file-lock scheduling**: runs non-overlapping tasks in parallel (`--watch`, `--dry-run`, and OS terminal spawning with `agy` via `--terminal` / `--no-terminal`).
  - **Pre-flight & anti-loop guards**: validates task files before spending tokens and stops identical repeated failures.
  - **Token budgets & zero-token routines**: logs per-task/model/day usage to `.orch/usage.jsonl`, enforces `max_tokens_per_task` / `daily_token_budget`, and promotes repeated tasks into zero-token scripts in `.orch/routines/`.
- **Experience-Driven Cost Control (`tokeneconomizer/`)**
  - Micro-skills (repo facts learned across sessions), tool pruning, and failure-loop intervention across Antigravity, Claude Code, Codex, Copilot CLI, Pi, and opencode.

---

## Quick Start

### Universal CLI (`Claude Code`, `Codex`, `Copilot`, `Pi`, `opencode`, `Antigravity`)

```bash
# Check status in the current repository (auto-detects your active coding agent, or pass --host <name>)
te status

# Enable micro-skills
te config set microskills=on

# Scan docs/notes for domain knowledge & manage project rules/preferences
te domain scan
te domain add --kind rule --title "Ledger invariant" --content "Balance must never go negative." --files src/billing/ --pin
te domain query "update billing ledger"
te domain list
```

### Planner / Worker Orchestrator (`orch.py` / `te orch`)

```bash
# Initialize .orch/ in the current repository (optionally pick your worker agent CLI)
te orch init --agent claude   # or: codex | copilot | pi | opencode | antigravity

# Preview runnable tasks without launching workers
te orch run --dry-run

# Run queued tasks (spawns terminal workers by default; use --no-terminal for headless)
te orch run
te orch run --watch

# Inspect status, freshness, usage, and routines
te orch status
te orch check
te orch usage
te orch routines
```

---

## Project Layout

| Path | Description |
|---|---|
| `orch.py` | Standalone stdlib-only Planner/Worker Orchestrator (also bundled at `tokeneconomizer/orch.py`) |
| `tokeneconomizer/plugin/` | CLI (`te`), hook controller, Antigravity MCP dashboard, frequent-change detector, and `.orch/` integration |
| `tokeneconomizer/trace/` | Session transcript parsers (including `antigravity.py`) |
| `tokeneconomizer/microskills/` | Cross-session repo fact learning and injection |
| `tokeneconomizer/toolprune/` | Unused tool pruning |
| `tokeneconomizer/loopguard/` | Failure-loop detection and intervention |
| `plugin/antigravity/` | Antigravity plugin manifest, hooks, MCP config, skills, and dashboard UI |
| `tests/` | Unit and acceptance tests (`tests/test_orch.py`, `tests/test_antigravity.py`, etc.) |

---

## Running Tests

```bash
python3 -m unittest -v tests/test_orch.py tests/test_antigravity.py
```

---

## License & Attribution

Licensed under the **Apache License, Version 2.0** — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

Based on [microsoft/TokenEconomizer](https://github.com/microsoft/TokenEconomizer) (Apache 2.0).
