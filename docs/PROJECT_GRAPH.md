# TokenOpt — Project Graph & Fast Context Index

> **Auto-generated** by `scripts/update_project_graph.py` (do not edit manually).
> **Updated:** 2026-12-14 08:05 UTC | **Branch:** `main` (`6141bb9`)
> **How to use:** Read this file *first* to locate modules, components, variables, dependencies, and exact `Lstart-Lend` line ranges before opening source files.

## 1. Git Change Tracker & Hotspots

- **Working tree changes (15):**
  - `M CLAUDE.md`
  - `M tokenopt/plugin/accounting.py`
  - `M tokenopt/plugin/cli.py`
  - `M tokenopt/plugin/config.py`
  - `M tokenopt/plugin/controller.py`
  - `M tokenopt/plugin/hosts.py`
  - `M tokenopt/plugin/sidecall.py`
  - `M tokenopt/trace/__init__.py`
  - `?? .agent/`
  - `?? plugin/antigravity/`
  - `?? scripts/update_project_graph.py`
  - `?? tests/test_antigravity.py`
  - `?? tokenopt/plugin/antigravity_mcp.py`
  - `?? tokenopt/plugin/changes.py`
  - `?? tokenopt/trace/antigravity.py`
- **Uncommitted diff summary:**
```text
CLAUDE.md                            |   5 +-
 tokenopt/plugin/accounting.py |  57 ++++++++++
 tokenopt/plugin/cli.py        | 196 ++++++++++++++++++++++++++++++++++-
 tokenopt/plugin/config.py     |   4 +-
 tokenopt/plugin/controller.py | 119 +++++++++++++++++++--
 tokenopt/plugin/hosts.py      |  81 ++++++++++++++-
 tokenopt/plugin/sidecall.py   |  39 +++++++
 tokenopt/trace/__init__.py    |   5 +
 8 files changed, 490 insertions(+), 16 deletions(-)
```
- **Recent hotspots (last 30 commits):** `tests/test_live_core.py` (9x), `tokenopt/plugin/cli.py` (8x), `tests/test_live_hooks.py` (8x), `tokenopt/plugin/hosts.py` (8x), `tokenopt/plugin/sidecall.py` (6x), `tests/test_plugin_package.py` (6x), `tokenopt/plugin/config.py` (6x), `tokenopt/plugin/fold.py` (5x), `tests/test_live_repos.py` (5x), `plugin/opencode/tokenopt.ts` (4x)
- **Recent commits:**
  - `6141bb9 Add Microsoft's SECURITY.md`
  - `23cee5b Merge pull request #4 from mrzaid/opencode-support`
  - `4184ee6 README: opencode, as experimental`
  - `e88765f opencode: drop .DS_Store files, wrap lines at 100 columns`
  - `3d3c15d Merge pull request #6 from sathvikc/feat/toolprune-protect`

## 2. Package & Module Dependency Graph

```mermaid
flowchart LR
  tests_test_antigravity["tests.test_antigravity"] --> tokenopt["tokenopt"]
  tests_test_antigravity["tests.test_antigravity"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_antigravity["tests.test_antigravity"] --> tokenopt_trace["tokenopt.trace"]
  tests_test_config["tests.test_config"] --> tokenopt["tokenopt"]
  tests_test_config["tests.test_config"] --> tokenopt_config["tokenopt.config"]
  tests_test_envfacts["tests.test_envfacts"] --> tokenopt_config["tokenopt.config"]
  tests_test_envfacts["tests.test_envfacts"] --> tokenopt_microskills["tokenopt.microskills"]
  tests_test_envfacts_args["tests.test_envfacts_args"] --> tokenopt_microskills["tokenopt.microskills"]
  tests_test_generic_microskills["tests.test_generic_microskills"] --> tokenopt_microskills["tokenopt.microskills"]
  tests_test_generic_microskills["tests.test_generic_microskills"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_injection["tests.test_injection"] --> tokenopt_config["tokenopt.config"]
  tests_test_injection["tests.test_injection"] --> tokenopt_microskills["tokenopt.microskills"]
  tests_test_ledger["tests.test_ledger"] --> tokenopt["tokenopt"]
  tests_test_ledger["tests.test_ledger"] --> tokenopt_ledger["tokenopt.ledger"]
  tests_test_live_config["tests.test_live_config"] --> tests_test_live_hooks["tests.test_live_hooks"]
  tests_test_live_config["tests.test_live_config"] --> tokenopt["tokenopt"]
  tests_test_live_config["tests.test_live_config"] --> tokenopt_loopguard["tokenopt.loopguard"]
  tests_test_live_config["tests.test_live_config"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_live_core["tests.test_live_core"] --> tokenopt["tokenopt"]
  tests_test_live_core["tests.test_live_core"] --> tokenopt_loopguard["tokenopt.loopguard"]
  tests_test_live_core["tests.test_live_core"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_live_core["tests.test_live_core"] --> tokenopt_trace["tokenopt.trace"]
  tests_test_live_hooks["tests.test_live_hooks"] --> tests_test_live_core["tests.test_live_core"]
  tests_test_live_hooks["tests.test_live_hooks"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_live_repomap["tests.test_live_repomap"] --> tests_test_live_hooks["tests.test_live_hooks"]
  tests_test_live_repomap["tests.test_live_repomap"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_live_repos["tests.test_live_repos"] --> tests_test_live_core["tests.test_live_core"]
  tests_test_live_repos["tests.test_live_repos"] --> tests_test_live_hooks["tests.test_live_hooks"]
  tests_test_live_repos["tests.test_live_repos"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_live_safety["tests.test_live_safety"] --> tests_conftest["tests.conftest"]
  tests_test_live_safety["tests.test_live_safety"] --> tests_test_live_hooks["tests.test_live_hooks"]
  tests_test_live_safety["tests.test_live_safety"] --> tokenopt_plugin["tokenopt.plugin"]
  tests_test_trace["tests.test_trace"] --> tokenopt["tokenopt"]
  tests_test_trace["tests.test_trace"] --> tokenopt_trace["tokenopt.trace"]
  tokenopt_ledger["tokenopt.ledger"] --> tokenopt["tokenopt"]
  tokenopt_ledger["tokenopt.ledger"] --> tokenopt_pricing["tokenopt.pricing"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_envelope["tokenopt.envelope"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_judge["tokenopt.judge"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_pricing["tokenopt.pricing"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_rules["tokenopt.rules"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_shell_edits["tokenopt.shell_edits"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_state["tokenopt.state"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_trace["tokenopt.trace"]
  tokenopt_loopguard["tokenopt.loopguard"] --> tokenopt_turn["tokenopt.turn"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_distiller["tokenopt.distiller"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_envfacts["tokenopt.envfacts"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_lifecycle["tokenopt.lifecycle"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_observe["tokenopt.observe"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_stage["tokenopt.stage"]
  tokenopt_microskills["tokenopt.microskills"] --> tokenopt_trace["tokenopt.trace"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt["tokenopt"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_ledger["tokenopt.ledger"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_loopguard["tokenopt.loopguard"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_microskills["tokenopt.microskills"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_pricing["tokenopt.pricing"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_toolprune["tokenopt.toolprune"]
  tokenopt_plugin["tokenopt.plugin"] --> tokenopt_trace["tokenopt.trace"]
  tokenopt_toolprune["tokenopt.toolprune"] --> tokenopt_codex["tokenopt.codex"]
  tokenopt_toolprune["tokenopt.toolprune"] --> tokenopt_pricing["tokenopt.pricing"]
  tokenopt_toolprune["tokenopt.toolprune"] --> tokenopt_stage["tokenopt.stage"]
  tokenopt_toolprune["tokenopt.toolprune"] --> tokenopt_tools["tokenopt.tools"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_antigravity["tokenopt.antigravity"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_calls["tokenopt.calls"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_catalog["tokenopt.catalog"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_claude["tokenopt.claude"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_codex["tokenopt.codex"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_copilot["tokenopt.copilot"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_opencode["tokenopt.opencode"]
  tokenopt_trace["tokenopt.trace"] --> tokenopt_pi["tokenopt.pi"]
```

- **`tests.conftest`** (37L) | used by: `tests.test_live_safety`
- **`tests.test_antigravity`** (249L) → imports: `tokenopt`, `tokenopt.plugin`, `tokenopt.plugin.hook`, `tokenopt.plugin.hosts`, `tokenopt.trace`
- **`tests.test_config`** (45L) → imports: `tokenopt`, `tokenopt.config`
- **`tests.test_envfacts`** (367L) → imports: `tokenopt.config`, `tokenopt.microskills`, `tokenopt.microskills.envfacts`, `tokenopt.microskills.observe`
- **`tests.test_envfacts_args`** (337L) → imports: `tokenopt.microskills`, `tokenopt.microskills.envfacts`, `tokenopt.microskills.observe`
- **`tests.test_generic_microskills`** (148L) → imports: `tokenopt.microskills`, `tokenopt.microskills.distiller`, `tokenopt.microskills.envfacts`, `tokenopt.microskills.observe`, `tokenopt.plugin.adapter`
- **`tests.test_injection`** (70L) → imports: `tokenopt.config`, `tokenopt.microskills`
- **`tests.test_ledger`** (40L) → imports: `tokenopt`, `tokenopt.ledger`
- **`tests.test_live_config`** (215L) → imports: `tests.test_live_hooks`, `tokenopt`, `tokenopt.loopguard`, `tokenopt.plugin.config`, `tokenopt.plugin.paths`
- **`tests.test_live_core`** (1157L) → imports: `tokenopt`, `tokenopt.loopguard`, `tokenopt.loopguard.turn`, `tokenopt.plugin`, `tokenopt.plugin.config`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.store`, `tokenopt.trace` | used by: `tests.test_live_hooks`, `tests.test_live_repos`
- **`tests.test_live_hooks`** (1465L) → imports: `tests.test_live_core`, `tokenopt.plugin`, `tokenopt.plugin.context`, `tokenopt.plugin.controller`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hook`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.store`, `tokenopt.plugin.toolcheck` | used by: `tests.test_live_config`, `tests.test_live_repomap`, `tests.test_live_repos`, `tests.test_live_safety`
- **`tests.test_live_repomap`** (132L) → imports: `tests.test_live_hooks`, `tokenopt.plugin`, `tokenopt.plugin.config`, `tokenopt.plugin.repomap`
- **`tests.test_live_repos`** (647L) → imports: `tests.test_live_core`, `tests.test_live_hooks`, `tokenopt.plugin`, `tokenopt.plugin.cli`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hook`, `tokenopt.plugin.paths`, `tokenopt.plugin.repos`, `tokenopt.plugin.store`
- **`tests.test_live_safety`** (105L) → imports: `tests.conftest`, `tests.test_live_hooks`, `tokenopt.plugin`, `tokenopt.plugin.denylist`, `tokenopt.plugin.paths`, `tokenopt.plugin.store`, `tokenopt.plugin.toolcheck`
- **`tests.test_trace`** (234L) → imports: `tokenopt`, `tokenopt.trace`, `tokenopt.trace.catalog`
- **`tokenopt`** (21L) | used by: `tests.test_antigravity`, `tests.test_config`, `tests.test_ledger`, `tests.test_live_config`, `tests.test_live_core`, `tests.test_trace`, `tokenopt.ledger`, `tokenopt.plugin.accounting`, `tokenopt.plugin.adapter`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hosts`, `tokenopt.plugin.probe`, `tokenopt.plugin.sidecall`
- **`tokenopt.config`** (152L) | used by: `tests.test_config`, `tests.test_envfacts`, `tests.test_injection`
- **`tokenopt.ledger`** (74L) → imports: `tokenopt`, `tokenopt.pricing` | used by: `tests.test_ledger`, `tokenopt.plugin.accounting`
- **`tokenopt.loopguard`** (27L) → imports: `tokenopt.envelope`, `tokenopt.judge`, `tokenopt.rules`, `tokenopt.shell_edits`, `tokenopt.state`, `tokenopt.turn` | used by: `tests.test_live_config`, `tests.test_live_core`, `tokenopt.plugin.adapter`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`
- **`tokenopt.loopguard.envelope`** (205L) → imports: `tokenopt.loopguard.rules`
- **`tokenopt.loopguard.judge`** (102L) → imports: `tokenopt.pricing`
- **`tokenopt.loopguard.rules`** (198L) | used by: `tokenopt.loopguard.envelope`, `tokenopt.loopguard.turn`
- **`tokenopt.loopguard.shell_edits`** (194L) → imports: `tokenopt.loopguard.state` | used by: `tokenopt.loopguard.turn`
- **`tokenopt.loopguard.state`** (248L) → imports: `tokenopt.trace` | used by: `tokenopt.loopguard.shell_edits`, `tokenopt.loopguard.turn`
- **`tokenopt.loopguard.turn`** (431L) → imports: `tokenopt.loopguard.rules`, `tokenopt.loopguard.shell_edits`, `tokenopt.loopguard.state` | used by: `tests.test_live_core`
- **`tokenopt.microskills`** (20L) → imports: `tokenopt.distiller`, `tokenopt.envfacts`, `tokenopt.lifecycle`, `tokenopt.observe`, `tokenopt.stage` | used by: `tests.test_envfacts`, `tests.test_envfacts_args`, `tests.test_generic_microskills`, `tests.test_injection`, `tokenopt.microskills.stage`, `tokenopt.plugin.adapter`
- **`tokenopt.microskills.distiller`** (794L) → imports: `tokenopt.microskills.lifecycle`, `tokenopt.trace`, `tokenopt.trace.claude` | used by: `tests.test_generic_microskills`, `tokenopt.microskills.stage`
- **`tokenopt.microskills.envfacts`** (560L) → imports: `tokenopt.microskills.lifecycle`, `tokenopt.microskills.observe` | used by: `tests.test_envfacts`, `tests.test_envfacts_args`, `tests.test_generic_microskills`
- **`tokenopt.microskills.lifecycle`** (117L) | used by: `tokenopt.microskills.distiller`, `tokenopt.microskills.envfacts`, `tokenopt.microskills.observe`
- **`tokenopt.microskills.observe`** (709L) → imports: `tokenopt.microskills.lifecycle`, `tokenopt.trace` | used by: `tests.test_envfacts`, `tests.test_envfacts_args`, `tests.test_generic_microskills`, `tokenopt.microskills.envfacts`
- **`tokenopt.microskills.stage`** (132L) → imports: `tokenopt.microskills`, `tokenopt.microskills.distiller`, `tokenopt.stage`
- **`tokenopt.plugin`** (30L) | used by: `tests.test_antigravity`, `tests.test_live_core`, `tests.test_live_hooks`, `tests.test_live_repomap`, `tests.test_live_repos`, `tests.test_live_safety`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.context`, `tokenopt.plugin.controller`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.judge`, `tokenopt.plugin.probe`, `tokenopt.plugin.repos`, `tokenopt.plugin.sidecall`, `tokenopt.plugin.toolcheck`
- **`tokenopt.plugin.accounting`** (121L) → imports: `tokenopt`, `tokenopt.ledger`, `tokenopt.pricing` | used by: `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.fold`, `tokenopt.plugin.sidecall`
- **`tokenopt.plugin.adapter`** (163L) → imports: `tokenopt`, `tokenopt.loopguard`, `tokenopt.microskills`, `tokenopt.toolprune.tools`, `tokenopt.trace` | used by: `tests.test_generic_microskills`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.toolcheck`
- **`tokenopt.plugin.antigravity_mcp`** (458L) → imports: `tokenopt`, `tokenopt.loopguard`, `tokenopt.plugin`, `tokenopt.plugin.accounting`, `tokenopt.plugin.changes`, `tokenopt.plugin.config`, `tokenopt.plugin.context`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.repomap`, `tokenopt.plugin.repos`, `tokenopt.trace`
- **`tokenopt.plugin.changes`** (334L) | used by: `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.controller`
- **`tokenopt.plugin.cli`** (977L) → imports: `tokenopt`, `tokenopt.loopguard`, `tokenopt.plugin`, `tokenopt.plugin.accounting`, `tokenopt.plugin.config`, `tokenopt.plugin.context`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.repomap`, `tokenopt.plugin.repos`, `tokenopt.plugin.sidecall`, `tokenopt.plugin.toolcheck` | used by: `tests.test_live_repos`
- **`tokenopt.plugin.config`** (386L) | used by: `tests.test_live_config`, `tests.test_live_core`, `tests.test_live_repomap`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.context`
- **`tokenopt.plugin.context`** (96L) → imports: `tokenopt.plugin`, `tokenopt.plugin.config`, `tokenopt.plugin.paths`, `tokenopt.plugin.repos`, `tokenopt.plugin.store` | used by: `tests.test_live_hooks`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.probe`
- **`tokenopt.plugin.controller`** (477L) → imports: `tokenopt`, `tokenopt.loopguard`, `tokenopt.plugin`, `tokenopt.plugin.changes`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.repomap`, `tokenopt.plugin.repos`, `tokenopt.plugin.sidecall`, `tokenopt.trace` | used by: `tests.test_live_hooks`
- **`tokenopt.plugin.denylist`** (548L) → imports: `tokenopt`, `tokenopt.plugin`, `tokenopt.plugin.adapter`, `tokenopt.trace` | used by: `tests.test_live_hooks`, `tests.test_live_repos`, `tests.test_live_safety`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`, `tokenopt.plugin.fold`, `tokenopt.plugin.probe`, `tokenopt.plugin.toolcheck`
- **`tokenopt.plugin.fold`** (461L) → imports: `tokenopt`, `tokenopt.plugin`, `tokenopt.plugin.accounting`, `tokenopt.plugin.adapter`, `tokenopt.plugin.denylist`, `tokenopt.plugin.sidecall`, `tokenopt.trace` | used by: `tests.test_live_hooks`, `tests.test_live_repos`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`
- **`tokenopt.plugin.hook`** (85L) | used by: `tests.test_antigravity`, `tests.test_live_hooks`, `tests.test_live_repos`
- **`tokenopt.plugin.hosts`** (596L) → imports: `tokenopt`, `tokenopt.trace` | used by: `tests.test_antigravity`, `tests.test_live_core`, `tests.test_live_hooks`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`, `tokenopt.plugin.probe`, `tokenopt.plugin.repos`
- **`tokenopt.plugin.judge`** (104L) → imports: `tokenopt.plugin`, `tokenopt.plugin.sidecall`
- **`tokenopt.plugin.paths`** (253L) | used by: `tests.test_live_config`, `tests.test_live_core`, `tests.test_live_hooks`, `tests.test_live_repos`, `tests.test_live_safety`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.context`, `tokenopt.plugin.controller`, `tokenopt.plugin.repos`
- **`tokenopt.plugin.probe`** (245L) → imports: `tokenopt`, `tokenopt.plugin`, `tokenopt.plugin.context`, `tokenopt.plugin.denylist`, `tokenopt.plugin.hosts`, `tokenopt.plugin.sidecall`, `tokenopt.plugin.toolcheck`, `tokenopt.trace`
- **`tokenopt.plugin.repomap`** (219L) | used by: `tests.test_live_repomap`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.controller`
- **`tokenopt.plugin.repos`** (855L) → imports: `tokenopt.plugin`, `tokenopt.plugin.hosts`, `tokenopt.plugin.paths`, `tokenopt.plugin.store` | used by: `tests.test_live_repos`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.cli`, `tokenopt.plugin.context`, `tokenopt.plugin.controller`
- **`tokenopt.plugin.sidecall`** (386L) → imports: `tokenopt`, `tokenopt.plugin`, `tokenopt.plugin.accounting`, `tokenopt.trace` | used by: `tokenopt.plugin.cli`, `tokenopt.plugin.controller`, `tokenopt.plugin.fold`, `tokenopt.plugin.judge`, `tokenopt.plugin.probe`, `tokenopt.plugin.toolcheck`
- **`tokenopt.plugin.store`** (124L) | used by: `tests.test_live_core`, `tests.test_live_hooks`, `tests.test_live_repos`, `tests.test_live_safety`, `tokenopt.plugin.context`, `tokenopt.plugin.repos`
- **`tokenopt.plugin.toolcheck`** (261L) → imports: `tokenopt.plugin`, `tokenopt.plugin.adapter`, `tokenopt.plugin.denylist`, `tokenopt.plugin.sidecall` | used by: `tests.test_live_hooks`, `tests.test_live_safety`, `tokenopt.plugin.cli`, `tokenopt.plugin.probe`
- **`tokenopt.pricing`** (205L) | used by: `tokenopt.ledger`, `tokenopt.loopguard.judge`, `tokenopt.plugin.accounting`, `tokenopt.toolprune.tools`
- **`tokenopt.stage`** (29L) | used by: `tokenopt.microskills`, `tokenopt.microskills.stage`, `tokenopt.toolprune`, `tokenopt.toolprune.stage`
- **`tokenopt.toolprune`** (18L) → imports: `tokenopt.codex`, `tokenopt.stage`, `tokenopt.tools` | used by: `tokenopt.toolprune.stage`
- **`tokenopt.toolprune.codex`** (612L) | used by: `tokenopt.toolprune.stage`
- **`tokenopt.toolprune.stage`** (199L) → imports: `tokenopt.stage`, `tokenopt.toolprune`, `tokenopt.toolprune.codex`, `tokenopt.toolprune.tools`
- **`tokenopt.toolprune.tools`** (104L) → imports: `tokenopt.pricing` | used by: `tokenopt.plugin.adapter`, `tokenopt.toolprune.stage`
- **`tokenopt.trace`** (52L) → imports: `tokenopt.antigravity`, `tokenopt.calls`, `tokenopt.catalog`, `tokenopt.claude`, `tokenopt.codex`, `tokenopt.copilot`, `tokenopt.opencode`, `tokenopt.pi` | used by: `tests.test_antigravity`, `tests.test_live_core`, `tests.test_trace`, `tokenopt.loopguard.state`, `tokenopt.microskills.distiller`, `tokenopt.microskills.observe`, `tokenopt.plugin.adapter`, `tokenopt.plugin.antigravity_mcp`, `tokenopt.plugin.controller`, `tokenopt.plugin.denylist`, `tokenopt.plugin.fold`, `tokenopt.plugin.hosts`, `tokenopt.plugin.probe`, `tokenopt.plugin.sidecall`
- **`tokenopt.trace.antigravity`** (251L) → imports: `tokenopt.trace.jsonl`
- **`tokenopt.trace.calls`** (75L) → imports: `tokenopt.trace.claude`, `tokenopt.trace.codex`, `tokenopt.trace.copilot`
- **`tokenopt.trace.catalog`** (213L) | used by: `tests.test_trace`
- **`tokenopt.trace.claude`** (169L) → imports: `tokenopt.trace.jsonl` | used by: `tokenopt.microskills.distiller`, `tokenopt.trace.calls`
- **`tokenopt.trace.codex`** (273L) → imports: `tokenopt.trace.jsonl` | used by: `tokenopt.trace.calls`
- **`tokenopt.trace.copilot`** (162L) → imports: `tokenopt.trace.jsonl` | used by: `tokenopt.trace.calls`
- **`tokenopt.trace.jsonl`** (25L) | used by: `tokenopt.trace.antigravity`, `tokenopt.trace.claude`, `tokenopt.trace.codex`, `tokenopt.trace.copilot`, `tokenopt.trace.pi`
- **`tokenopt.trace.pi`** (160L) → imports: `tokenopt.trace.jsonl`

## 3. Code Map: Components, Variables & Line Ranges

Jump directly with `read_file(Path, StartLine, EndLine)` using the line ranges below.

### `plugin/scripts` (Python)

- **`plugin/scripts/te_bootstrap.py`** (154L) — Locate the `tokenopt` package and run the hook dispatcher (`hook`) or the command line
  - Vars/Constants: `MIN_VERSION` L32
  - Symbols: `_marketplace_sources(plugin_root)` (L35-L71), `_symlink_stub(plugin_root)` (L74-L84), `core_path()` (L87-L94), `_say_missing(plugin_root)` (L97-L111), `main()` (L114-L150)
### `scripts/build_plugin.py` (Python)

- **`scripts/build_plugin.py`** (76L) — Assemble a self-contained TokenOpt plugin bundle and a marketplace around it.
  - Vars/Constants: `REPO` L29, `IGNORE` L30
  - Symbols: `build(out)` (L33-L54), `main(argv)` (L57-L72)
### `scripts/update_project_graph.py` (Python)

- **`scripts/update_project_graph.py`** (435L) — Generate docs/PROJECT_GRAPH.md: git-aware, multi-language project tracker, dependency graph, and symbol index.
  - Vars/Constants: `DEFAULT_ROOT` L21, `SKIP_PREFIXES` L23, `SKIP_CONTAINS` L24, `MAX_BYTES` L25, `_JS_SPEC` L28, `_GO_SPEC` L34, `_RUST_SPEC` L40, `_JVM_CS_SPEC` L46, `_SWIFT_SPEC` L52, `_C_CPP_SPEC` L58, `_RUBY_SPEC` L64, `_PHP_SPEC` L70, `_SHELL_SPEC` L76, `_SQL_SPEC` L82, `LANGUAGE_SPECS` L89 (+1 more)
  - Symbols: `_git(root)` (L107-L114), `_discover_files(root)` (L117-L149), `_git_hotspots(root, limit_commits, top_n)` (L152-L159), `_module_name(rel_path)` (L162-L167), `_resolve_py_import(current_mod, module, level, top_pkgs)` (L170-L178), `_analyze_python(root, rel_path, known_mods, top_pkgs)` (L181-L238), `_analyze_generic(root, rel_path)` (L241-L266), `_analyze_config(root, rel_path)` (L269-L283), `_build_mermaid(analyses)` (L286-L307), `generate(root, out_rel)` (L310-L417), `main()` (L420-L431)
### `tests/__init__.py` (Python)

- **`tests/__init__.py`** (1L) — Make the tests/ directory importable so `from fixtures import ...` works.
### `tests/conftest.py` (Python)

- **`tests/conftest.py`** (37L) — pytest fixtures shared across the offline suite.
  - Vars/Constants: `_TESTS` L7, `_REPO` L8
  - Symbols: `symlink_or_skip(src, dst)` (L14-L19), `pytest_configure(config)` (L22-L24), `_no_model_calls(request, monkeypatch)` (L28-L37)
### `tests/fixtures` (Python)

- **`tests/fixtures/__init__.py`** (62L) — Tiny synthetic fixtures for the offline test suite (no Docker, no datasets).
  - Symbols: `write_claude_transcript(path, calls)` (L6-L20), `write_codex_transcript(path, items)` (L23-L33), `run_dir_with(tmp_path, transcript_lines_writer)` (L36-L41), `write_claude_transcript_with_catalog(path, tools, calls)` (L44-L62)
### `tests/test_antigravity.py` (Python)

- **`tests/test_antigravity.py`** (249L)
  - Symbols: `AntigravityTraceTests(unittest.TestCase) [test_transcript_usage_prompts_and_conversion@11-66, test_context_timeline_cache_miss_compaction_and_spike@68-95, test_frequent_changes_and_variable_candidates@97-119]` (L10-L119), `AntigravityHookTests(unittest.TestCase) [test_detect_and_lifecycle@123-172, test_context_budget_warning_and_spike@174-217, test_redundant_flows_detected@219-245]` (L122-L245)
### `tests/test_config.py` (Python)

- **`tests/test_config.py`** (45L) — Config: from_args maps the kept flags onto the three mechanism switches.
  - Symbols: `test_defaults_all_off()` (L8-L12), `test_from_args_generic_trimech()` (L15-L25), `test_from_args_codex()` (L28-L33), `test_propose_every_defaults_when_zero()` (L36-L39), `test_partial_args_default_off()` (L42-L45)
### `tests/test_envfacts.py` (Python)

- **`tests/test_envfacts.py`** (367L) — Environment facts: micro-skills from generic detector families.
  - Vars/Constants: `BASE` L16, `PROJ` L17, `LOCAL` L239
  - Symbols: `_cmd(command, output, code)` (L20-L22), `_edit(path)` (L25-L26), `_task(tmp_path, i, items)` (L29-L32), `_broken_env_task(tmp_path, i)` (L35-L41), `_stream(tmp_path, n, maker, d)` (L44-L49), `test_classify_forms_and_intents()` (L53-L73), `test_error_classes_are_environmental_only()` (L76-L81), `test_interpreter_fact_forms_fires_and_renders(tmp_path)` (L85-L95), `test_clean_environment_forms_nothing(tmp_path)` (L98-L104), `test_prevented_waste_still_counts_as_firing(tmp_path)` (L107-L116), `test_bare_runner_success_contradicts_and_retires(tmp_path)` (L119-L130), `test_bare_one_liner_success_is_not_a_contradiction(tmp_path)` (L133-L141), `test_history_fact_forms_only_when_probes_return_nothing(tmp_path)` (L145-L158), `test_refused_hosts_form_a_boundary_fact_and_a_reachable_host_does_not(tmp_path)` (L162-L176), `test_lint_refuses_completion_advice()` (L180-L182), `test_block_is_capped_in_facts_and_tokens(tmp_path)` (L185-L196), `test_form_repair_facts_sharing_the_working_form_merge_into_one_line(tmp_path)` (L199-L208), `test_a_merged_line_with_one_working_form_says_works(tmp_path)` (L211-L218), `d_text(d)` (L221-L222), `test_an_environment_fact_forms_in_a_repository_where_every_session_edits_one_file(tmp_path)` (L225-L235), `_clean(tmp_path, i)` (L242-L247), `_messy(tmp_path, i)` (L250-L260), `test_a_form_that_only_worked_with_an_assignment_before_it_is_not_named(tmp_path)` (L263-L270), `test_one_session_is_one_piece_of_evidence_per_form(tmp_path)` (L273-L283), `test_a_named_form_that_stops_working_is_named_no_more(tmp_path)` (L286-L299), `test_env_assignments_after_env_are_part_of_how_a_command_was_typed()` (L302-L308), `test_save_load_roundtrip(tmp_path)` (L312-L317), `test_claude_schema_yields_the_same_fact(tmp_path)` (L320-L330), `test_prefix_stage_envfacts_profile_needs_no_runner_and_reports_zero(tmp_path)` (L333-L346), `test_the_classifier_sees_through_rtks_command_prefix()` (L350-L367)
### `tests/test_envfacts_args.py` (Python)

- **`tests/test_envfacts_args.py`** (337L) — Facts about HOW a command is called: the shape of the test labels the runner takes, and an
  - Vars/Constants: `OK` L9, `NEED` L92, `ROOT` L184, `CANT_OPEN` L289
  - Symbols: `_edit(i)` (L12-L13), `_run(label)` (L16-L17), `_stream(tmp_path, tasks)` (L20-L27), `test_only_a_shape_rewrite_counts_as_a_repair(a, b, rule)` (L39-L40), `test_labels_are_the_structured_arguments_after_the_runner()` (L43-L47), `test_a_label_prefix_the_runner_rejects_becomes_a_fact(tmp_path)` (L50-L57), `test_pytest_style_separators_the_runner_rejects_become_a_fact(tmp_path)` (L60-L66), `test_a_plain_mistake_is_not_a_fact(tmp_path)` (L69-L76), `test_a_prefixed_label_that_loads_contradicts_the_fact(tmp_path)` (L79-L85), `_py(code, env)` (L88-L89), `test_an_environment_variable_the_code_asks_for_and_its_working_value_become_a_fact(tmp_path)` (L96-L106), `test_a_value_set_in_the_code_counts_too(tmp_path)` (L109-L114), `test_no_value_that_worked_means_no_fact(tmp_path)` (L117-L123), `test_output_filtered_away_neither_teaches_nor_contradicts(tmp_path)` (L126-L137), `test_a_repair_needs_the_rewritten_label_to_have_run_tests(tmp_path)` (L140-L144), `test_being_asked_for_the_variable_again_does_not_confirm_its_value(tmp_path)` (L147-L153), `test_mistyped_labels_do_not_teach_that_the_runner_fails(tmp_path)` (L156-L167), `test_a_directory_change_is_part_of_the_form()` (L170-L172), `test_a_missing_runner_is_still_a_form_failure_not_a_label_one()` (L175-L181), `_at(call, cwd)` (L187-L188), `_sh(cmd, out)` (L191-L192), `test_a_bare_runner_in_a_directory_an_earlier_cd_left_is_learned_with_that_cd(tmp_path)` (L195-L212), `test_a_cd_into_the_start_directory_by_absolute_path_is_no_cd()` (L215-L225), `test_a_cd_up_to_the_repository_from_a_subdirectory_is_no_cd()` (L228-L243), `test_the_repository_is_the_nearest_directory_holding_git(tmp_path)` (L246-L254), `test_sessions_started_in_a_subdirectory_learn_the_repositorys_plain_form(tmp_path)` (L257-L270), `test_a_command_stopped_by_its_own_cd_teaches_nothing(tmp_path)` (L273-L277), `test_call_directories_line_up_with_the_calls(tmp_path)` (L280-L286), `test_a_runner_script_run_where_it_is_not_becomes_a_fact(tmp_path)` (L293-L298), `test_an_option_the_runner_rejects_is_not_a_failing_form(tmp_path)` (L301-L310), `test_a_run_whose_output_was_filtered_away_does_not_show_a_form_works(tmp_path)` (L313-L321), `test_a_working_form_that_leaves_the_shell_where_it_is_is_the_one_named(tmp_path)` (L324-L337)
### `tests/test_generic_microskills.py` (Python)

- **`tests/test_generic_microskills.py`** (148L) — Micro-skills read generically in the plugin: any language or toolchain, builds and checks as
  - Symbols: `_form(cmd, vocab)` (L13-L15), `test_the_generic_reading_knows_builds_and_other_ecosystems()` (L18-L29), `_session(tmp_path, i, calls)` (L32-L33), `test_a_build_tool_repair_becomes_a_fact(tmp_path)` (L36-L46), `test_every_edited_file_counts_in_the_generic_reading(tmp_path)` (L49-L55), `test_the_generic_digest_is_language_neutral_and_relative(tmp_path)` (L58-L78), `test_the_plugin_reads_every_repository_generically(tmp_path)` (L81-L86), `test_the_proposer_keeps_its_window_across_folds(tmp_path, monkeypatch)` (L89-L112), `test_the_proposer_is_shown_the_facts_it_already_has(tmp_path, monkeypatch)` (L115-L140), `test_the_experiments_proposer_prompt_is_the_papers()` (L143-L148)
### `tests/test_injection.py` (Python)

- **`tests/test_injection.py`** (70L) — Injection: the distiller lifecycle + the PrefixStage render/after_task cycle.
  - Symbols: `_facts_runner(payload)` (L9-L11), `test_distiller_empty_render_before_formation(tmp_path)` (L14-L20), `test_distiller_persist_roundtrip(tmp_path)` (L23-L31), `test_distiller_grounds_and_fires_a_fact(tmp_path)` (L34-L55), `test_prefix_stage_after_task_reports_tokens(tmp_path)` (L58-L70)
### `tests/test_ledger.py` (Python)

- **`tests/test_ledger.py`** (40L) — Ledger: overhead(), effective_exec(), and the CostLedger accumulator.
  - Symbols: `test_overhead_sums_only_known_keys()` (L6-L9), `test_overhead_ignores_non_numeric()` (L12-L13), `test_all_overhead_keys_counted()` (L16-L18), `test_effective_exec_uses_breakdown()` (L21-L25), `test_effective_exec_falls_back_to_total()` (L28-L29), `test_cost_ledger_amortizes()` (L32-L40)
### `tests/test_live_config.py` (Python)

- **`tests/test_live_config.py`** (215L) — Settings a person controls: each mechanism on or off, and its hyperparameters by hand.
  - Symbols: `test_each_mechanism_takes_a_plain_on_and_off(key, on)` (L22-L27), `test_a_guard_threshold_is_typed_and_range_checked()` (L30-L40), `test_set_and_unset_keep_thresholds_in_their_own_object(tmp_path)` (L43-L56), `test_the_repository_file_beats_the_global_one_and_the_environment_beats_both(tmp_path)` (L59-L73), `test_the_names_before_the_rename_still_work(tmp_path)` (L76-L108), `test_the_fact_caps_default_to_the_cores_own()` (L111-L115), `_Store [__init__@120-121, read@123-124]` (L119-L124), `test_a_pinned_threshold_wins_over_the_preset_and_over_what_was_learned()` (L127-L134), `test_the_envelope_settings_reach_the_tracker()` (L137-L142), `test_base_thresholds_show_the_preset_with_the_pinned_values_on_top()` (L145-L148), `_warm(env, repo)` (L152-L154), `_messages(outs)` (L157-L158), `test_a_guard_turned_off_in_the_repository_file_never_intervenes(env, repo)` (L161-L166), `test_more_redirects_are_given_before_the_notice_when_asked_for(env, repo)` (L169-L175), `test_a_higher_min_turns_holds_the_guard_back(env, repo)` (L178-L182), `test_injection_off_and_a_tight_fact_cap_keep_the_context_clean(env, repo, tmp_path)` (L185-L194), `test_loopguard_stop_is_still_read_and_acts_as_nudge_with_a_warning(tmp_path)` (L197-L205), `test_the_quiet_window_before_a_deny_list_is_written_may_be_zero()` (L208-L215)
### `tests/test_live_core.py` (Python)

- **`tests/test_live_core.py`** (1157L) — The live layer's plumbing: repository identity, state, config, session logs, host I/O.
  - Vars/Constants: `COPILOT_POST` L282, `COPILOT_FAILURE` L288, `PI_JSON_RUN` L873, `TAP_FAILING` L1044
  - Symbols: `_git_repo(root, remote)` (L21-L30), `test_repo_identity_follows_the_remote_not_the_spelling(tmp_path)` (L33-L40), `test_a_subdirectory_and_a_worktree_share_their_repository(tmp_path)` (L43-L56), `test_a_directory_without_git_is_keyed_by_its_path(tmp_path, monkeypatch)` (L59-L65), `test_state_root_honours_the_environment(tmp_path)` (L68-L69), `test_store_writes_atomically_and_logs(tmp_path)` (L73-L88), `test_config_layers_and_never_raises_on_bad_values(tmp_path)` (L91-L106), `test_write_config_validates_before_writing(tmp_path)` (L109-L122), `_claude_lines(path, blocks_per_message, n_messages, model)` (L126-L138), `test_claude_usage_counts_each_message_once_and_includes_subagents(tmp_path)` (L141-L150), `test_deferred_tools_are_read_from_attachments(tmp_path)` (L153-L161), `_rollout(path)` (L165-L187), `test_codex_rollout_reads_through_the_existing_trace_seam(tmp_path)` (L190-L197), `test_codex_usage_is_converted_as_the_harness_converts_it(tmp_path)` (L200-L205), `test_codex_capability_evidence_includes_the_models_own_exec_calls(tmp_path)` (L208-L224), `test_a_compressed_rollout_is_reported_unreadable(tmp_path)` (L227-L230), `test_host_detection()` (L234-L247), `test_the_te_command_defaults_to_the_agent_whose_shell_runs_it()` (L250-L257), `test_from_a_plain_terminal_te_is_about_the_agent_that_last_worked_here(tmp_path, monkeypatch, capsys)` (L260-L277), `test_the_copilot_payloads_observed_live_are_read()` (L293-L307), `test_a_copilot_session_log_is_found_from_the_session_id(monkeypatch, tmp_path)` (L310-L317), `test_claude_tool_results_and_outputs()` (L320-L332), `test_the_codex_posttooluse_payload_observed_live_is_read()` (L335-L345), `test_codex_tool_calls_normalize()` (L348-L359), `test_merge_outputs_concatenates_contexts_and_notices()` (L362-L367), `_pi_session(path, cwd, sid, abandoned)` (L371-L411), `test_a_pi_session_reads_through_the_trace_seam_on_its_active_branch(tmp_path)` (L414-L421), `test_a_pi_call_into_the_session_directory_is_the_plain_form(tmp_path)` (L424-L441), `test_pi_usage_maps_directly_and_keeps_pis_own_cost(tmp_path)` (L444-L451), `test_the_pi_host_reads_what_the_extension_sends()` (L454-L461), `_opencode_export(path, cwd)` (L465-L486), `test_an_opencode_export_reads_through_the_trace_seam(tmp_path)` (L489-L496), `test_an_opencode_list_export_and_a_missing_file(tmp_path)` (L499-L505), `test_opencode_usage_counts_reasoning_as_output(tmp_path)` (L508-L513), `test_the_opencode_host_reads_what_the_plugin_sends()` (L516-L524), `_run_events(sid)` (L527-L535), `test_an_opencode_run_reply_is_read_from_its_json_events()` (L538-L543), `test_the_opencode_side_call_denies_tools_and_deletes_its_session(monkeypatch)` (L546-L566), `test_the_opencode_side_call_adds_only_the_flags_its_cli_lists(monkeypatch)` (L569-L575), `test_edits_made_through_the_shell_are_recognised(cmd, want)` (L615-L616), `test_shell_edits_reach_the_state_the_judge_reads_and_the_ended_green_proxy()` (L619-L630), `test_reading_a_file_full_of_asserts_is_not_a_failure()` (L633-L650), `test_the_judge_is_told_how_the_last_verification_went_not_that_tests_are_red()` (L653-L661), `_BackgroundJudge [__init__@667-668, start@670-672, poll@674-679]` (L664-L679), `_spin(g, judge, n, envelope)` (L682-L690), `test_a_background_judge_starts_once_and_its_verdict_nudges_a_later_call()` (L693-L702), `test_a_productive_verdict_backs_the_judge_off()` (L705-L710), `test_a_job_that_never_answers_stops_blocking_the_next_one()` (L713-L719), `copilot_events(path, calls)` (L723-L748), `test_copilot_logs_read_through_the_existing_trace_seam(tmp_path)` (L751-L761), `test_a_copilot_call_into_the_session_directory_is_the_plain_form(tmp_path)` (L764-L775), `test_copilot_usage_is_converted_from_its_grand_input_total(tmp_path)` (L778-L788), `test_copilot_tools_are_grouped_by_mcp_server(tmp_path)` (L791-L801), `test_a_copilot_side_call_is_a_bare_completion_priced_from_its_own_log(tmp_path, monkeypatch)` (L805-L830), `test_a_side_call_with_no_reply_is_noted_and_keeps_to_a_bare_completion(tmp_path, monkeypatch)` (L834-L857), `test_claude_side_calls_stay_out_of_the_persons_history_where_the_cli_allows(monkeypatch)` (L860-L868), `test_a_pi_reply_is_read_from_its_json_run()` (L892-L898), `test_a_pi_side_call_is_a_bare_run_on_the_persons_own_pi(monkeypatch)` (L902-L927), `test_a_copilot_notice_is_a_progress_line_before_the_hook_output()` (L930-L944), `test_copilot_side_calls_name_a_model_a_byok_provider_can_serve()` (L947-L960), `test_the_probe_repository_carries_its_trap(tmp_path)` (L964-L980), `test_the_probe_counts_pytest_attempts_not_exit_codes()` (L983-L994), `test_a_small_envelopes_backstop_never_preempts_the_nudge()` (L997-L1020), `test_a_runner_named_by_path_counts_as_a_verification(cmd)` (L1028-L1035), `test_a_file_named_like_a_runner_is_not_a_verification(cmd)` (L1040-L1041), `test_a_test_run_whose_status_was_replaced_is_judged_by_its_output()` (L1047-L1068), `test_a_test_run_followed_by_other_commands_is_judged_by_its_runners_summary()` (L1071-L1084), `test_a_runners_summary_gives_its_verdict(out, failed)` (L1098-L1099), `test_any_other_command_keeps_its_exit_status(cmd)` (L1107-L1113), `test_other_ecosystems_failing_test_summaries_count_as_failures(out, failing)` (L1121-L1124), `test_a_unittest_failure_is_known_by_its_traceback()` (L1127-L1132), `test_codex_exec_and_copilot_p_are_told_from_their_terminal_uis(tmp_path, monkeypatch)` (L1135-L1157)
### `tests/test_live_hooks.py` (Python)

- **`tests/test_live_hooks.py`** (1465L) — The plugin's hooks, end to end, through `live.hook.main` with synthetic payloads.
  - Vars/Constants: `GREEN` L259, `GITHUB_TOOLS` L978, `COPILOT_TRAP` L1007, `SIGNED_OUT` L1032, `CLAUDE_FAILURE` L1381
  - Symbols: `env(tmp_path)` (L28-L35), `repo(tmp_path)` (L39-L46), `call(env, payload, host)` (L49-L60), `store_for(env, repo, host)` (L63-L64), `write_session(path, prompts, model)` (L67-L85), `trap_session(path, repo, i)` (L88-L95), `run_session(env, repo, sid, transcript, host, ...)` (L98-L102), `prevented_session(path, repo, i)` (L106-L112), `test_an_injected_fact_that_prevents_its_failure_stays_injected(env, repo, tmp_path)` (L115-L130), `test_a_learned_fact_reaches_the_next_session_and_is_announced_once(env, repo, tmp_path)` (L133-L141), `test_micro_skills_is_off_by_default_and_learns_nothing(env, repo, tmp_path, monkeypatch, capsys)` (L144-L158), `test_micro_skills_on_runs_the_proposer_without_paid_and_charges_it(env, repo, tmp_path, monkeypatch)` (L161-L179), `multi_prompt_trap_session(path, repo, i, prompts, every)` (L182-L193), `test_facts_learn_per_session_however_many_prompts_it_ran(env, repo, tmp_path)` (L196-L207), `test_resume_does_not_inject_again_and_shadow_never_injects(env, repo, tmp_path)` (L210-L221), `test_a_resumed_copilot_session_gets_back_the_facts_it_started_with(env, repo, tmp_path, monkeypatch)` (L224-L244), `_turn(env, repo, sid, key, calls, ...)` (L248-L256), `stuck_calls(n, host)` (L262-L275), `_first(outs, pred)` (L278-L279), `test_cold_start_never_intervenes(env, repo)` (L282-L284), `test_warm_guard_nudges_then_only_notifies_in_an_interactive_session(env, repo)` (L287-L299), `_guard_turn(env, repo, sid, key, calls, ...)` (L302-L313), `_stuck(host, n)` (L316-L330), `test_the_guard_redirects_then_tells_the_person_how_to_stop_on_every_agent(env, repo, host, mode, setting)` (L336-L362), `_fake_judges(monkeypatch, seen, stuck)` (L365-L375), `test_the_judge_answers_from_a_job_and_its_spend_is_charged_as_it_happens(env, repo, monkeypatch)` (L378-L401), `test_a_hook_only_starts_the_judge_and_never_waits_for_it(env, repo, monkeypatch)` (L404-L415), `_redirects(outs)` (L418-L419), `test_the_judge_decides_every_redirect_but_the_backstops(env, repo, monkeypatch)` (L422-L438), `test_the_judge_is_not_asked_before_the_repository_is_learned(env, repo, monkeypatch)` (L441-L445), `test_a_long_turn_with_no_sign_of_trouble_never_wakes_the_judge(env, repo, monkeypatch)` (L448-L455), `test_while_model_calls_are_paused_only_the_backstop_redirects(env, repo, monkeypatch)` (L458-L466), `_warm(env, repo)` (L469-L471), `test_only_turns_that_end_green_feed_the_envelope(env, repo)` (L474-L480), `test_subagent_tool_calls_do_not_reach_the_guard(env, repo)` (L483-L487), `_catalog(env, tools)` (L491-L494), `test_with_propose_unused_tools_are_proposed_but_nothing_changes_until_applied(env, repo, tmp_path)` (L497-L517), `test_by_default_unused_tools_are_removed_from_the_next_session_and_it_says_so(env, repo, tmp_path)` (L520-L544), `test_tools_given_back_stay_back_until_named_again(env, repo, tmp_path, monkeypatch, capsys)` (L547-L573), `_prompts(env, repo, tmp_path, sid, n)` (L576-L581), `_another_repo(tmp_path, name)` (L584-L588), `test_ten_prompts_over_two_sessions_are_enough_and_one_sessions_are_not(env, repo, tmp_path)` (L591-L610), `test_five_sessions_are_enough_however_short(env, repo, tmp_path)` (L613-L620), `test_a_session_without_prompts_is_no_evidence(env, repo, tmp_path)` (L623-L630), `test_a_high_risk_tool_needs_three_times_the_prompts(env, repo, tmp_path)` (L633-L641), `test_a_protected_tool_is_never_left_out_and_a_rule_already_written_comes_back(env, repo, tmp_path)` (L644-L662), `_pending_repo(env, repo, tmp_path, quiet)` (L665-L675), `_deny(repo)` (L678-L680), `test_by_default_a_deny_list_waits_until_the_repositorys_sessions_have_been_idle(env, repo, tmp_path, monkeypatch, capsys)` (L683-L711), `test_a_session_still_writing_its_log_keeps_the_deny_list_waiting(env, repo, tmp_path)` (L714-L725), `test_a_deny_list_that_waited_a_day_is_written_even_if_sessions_never_pause(env, repo, tmp_path)` (L728-L734), `test_a_pending_deny_list_leaves_out_what_was_given_back_meanwhile(env, repo, tmp_path)` (L737-L741), `test_a_pending_deny_list_is_dropped_once_toolprune_is_no_longer_auto(env, repo, tmp_path)` (L744-L749), `test_the_fold_leaves_one_detached_waiter_and_a_second_one_leaves(env, repo, tmp_path, monkeypatch)` (L752-L773), `test_the_web_is_never_proposed_and_an_old_deny_rule_for_it_is_given_back(env, repo, tmp_path)` (L776-L789), `test_apply_and_restore_touch_only_the_plugins_own_rules(repo, tmp_path)` (L792-L807), `test_a_settings_file_the_plugin_creates_is_kept_out_of_git(repo, tmp_path)` (L810-L817), `test_each_session_is_folded_once_and_priced(env, repo, tmp_path)` (L821-L832), `test_a_fold_that_cannot_take_the_lock_skips_and_the_session_is_still_folded_once(env, repo, tmp_path, monkeypatch)` (L835-L860), `test_a_session_whose_end_was_missed_is_folded_by_the_next_start(env, repo, tmp_path)` (L863-L873), `test_garbage_input_and_internal_errors_answer_no_change(env, repo, monkeypatch)` (L877-L887), `test_a_non_ascii_checkout_is_found_whatever_the_locale(env, tmp_path)` (L890-L902), `test_side_calls_a_disabled_plugin_and_a_payload_without_a_session_do_nothing(env, repo)` (L905-L910), `test_mechanism_prints_cannot_corrupt_the_hook_output(env, repo, tmp_path, capsys)` (L913-L920), `pi_trap_session(path, repo, i)` (L924-L948), `test_pi_learns_from_its_own_session_files_and_injects_at_the_next_start(env, repo, tmp_path)` (L951-L959), `test_pi_print_mode_counts_as_headless_for_the_stop_hint(env, repo)` (L962-L972), `copilot_session(env, repo, tmp_path, sid, calls, ...)` (L982-L1004), `test_copilot_learns_from_its_own_logs_and_injects_at_top_level(env, repo, tmp_path, monkeypatch)` (L1013-L1029), `test_a_signed_out_copilot_pauses_the_model_calls_and_says_so_once(env, repo, tmp_path, monkeypatch)` (L1038-L1064), `test_only_a_signed_out_answer_pauses_the_model_calls(env, monkeypatch)` (L1067-L1076), `test_a_failed_copilot_tool_reaches_the_guard(env, repo, tmp_path, monkeypatch)` (L1079-L1084), `_copilot_catalog(env, tools)` (L1087-L1090), `test_copilot_proposes_only_whole_unused_mcp_servers(env, repo, tmp_path, monkeypatch)` (L1093-L1109), `test_two_copilot_sessions_of_five_prompts_are_enough_to_propose_a_server(env, repo, tmp_path, monkeypatch)` (L1112-L1123), `test_by_default_copilot_turns_off_the_unused_server_and_says_so(env, repo, tmp_path, monkeypatch)` (L1126-L1136), `test_a_server_whose_tool_was_used_once_is_never_proposed(env, repo, tmp_path, monkeypatch)` (L1139-L1147), `test_copilot_apply_and_restore_touch_only_the_plugins_own_servers(repo, tmp_path)` (L1150-L1164), `codex_rollout(path, repo, i, exec_inputs, prompts)` (L1168-L1192), `test_codex_proposes_capabilities_it_never_saw_used(env, repo, tmp_path)` (L1195-L1208), `test_codex_needs_the_full_evidence_before_proposing(env, repo, tmp_path)` (L1211-L1222), `codex_accepts(monkeypatch)` (L1226-L1232), `test_codex_apply_writes_marked_lines_and_restore_leaves_the_users_config(repo, tmp_path, codex_accepts)` (L1235-L1259), `test_a_config_codex_rejects_is_put_back(repo, tmp_path, codex_accepts)` (L1262-L1275), `test_a_committed_codex_config_is_never_edited(tmp_path, codex_accepts)` (L1278-L1289), `_codex_sessions(env, repo, tmp_path, n)` (L1292-L1295), `_codex_start(env, repo, tmp_path, sid)` (L1298-L1301), `test_by_default_codex_writes_the_unused_capabilities_off_and_says_so(env, repo, tmp_path, codex_accepts)` (L1304-L1310), `test_a_committed_codex_config_keeps_the_default_a_proposal_and_says_why(tmp_path, env, codex_accepts)` (L1313-L1327), `test_codex_never_overrides_a_key_the_user_set(tmp_path)` (L1330-L1346), `test_codex_trust_is_read_from_the_users_config(tmp_path, repo)` (L1349-L1358), `test_copilot_trust_is_read_from_its_config(tmp_path, repo)` (L1361-L1372), `test_claude_code_failure_payloads_parse_with_their_exit_code()` (L1388-L1395), `test_the_claude_hook_file_registers_failed_calls()` (L1398-L1401), `_claude_turn(env, repo, sid, key, calls)` (L1404-L1416), `test_failed_calls_count_and_a_failing_check_after_the_last_edit_ends_the_turn_red(env, repo)` (L1419-L1427), `test_a_loop_the_agent_reports_only_as_failures_is_nudged(env, repo)` (L1430-L1440), `test_an_answer_to_a_failed_call_names_the_failure_event(env, repo)` (L1443-L1465)
### `tests/test_live_repomap.py` (Python)

- **`tests/test_live_repomap.py`** (132L) — The opt-in repository map: generated by whatever Python has aider, cached per commit outside
  - Vars/Constants: `FAKE` L15
  - Symbols: `_fake(tmp_path, probe, slow)` (L25-L31), `_env(env, tmp_path, mode)` (L34-L36), `_session(e, repo, sid, prompts, host)` (L39-L44), `_ctx_text(out)` (L47-L49), `test_repomap_takes_on_off_and_start()` (L52-L58), `test_the_first_prompt_gets_a_map_ranked_toward_what_it_names(env, repo, tmp_path)` (L61-L72), `test_a_slow_ranked_map_falls_back_to_the_cached_one(env, repo, tmp_path)` (L75-L79), `test_codex_and_start_mode_get_the_cached_map_at_session_start(env, repo, tmp_path)` (L82-L87), `test_shadow_and_off_inject_nothing(env, repo, tmp_path)` (L90-L94), `test_a_named_python_without_aider_is_reported_not_replaced(env, repo, tmp_path)` (L97-L104), `test_prompt_identifiers()` (L107-L109), `test_a_real_map_comes_from_tracked_files_and_leaves_the_repository_clean(tmp_path)` (L115-L132)
### `tests/test_live_repos.py` (Python)

- **`tests/test_live_repos.py`** (647L) — Which repository a session's state belongs to: what counts as a checkout, one key per
  - Vars/Constants: `AGENTS` L431, `FACT` L432
  - Symbols: `git_repo(root, remote)` (L19-L28), `worktree(main, path, name)` (L31-L39), `env(tmp_path)` (L43-L53), `call(env, payload, host)` (L56-L64), `state(env, key, host)` (L67-L68), `test_an_empty_or_dangling_dot_git_is_no_checkout(tmp_path, env)` (L72-L82), `test_a_versioned_home_directory_keeps_only_its_own_sessions(tmp_path, env)` (L85-L97), `test_clones_and_worktrees_share_one_key_whatever_their_folder_names(tmp_path, env)` (L100-L113), `_payloads(host, sid, cwd, n)` (L117-L126), `test_a_session_that_moves_into_another_repository_stays_with_its_own(tmp_path, env, host)` (L130-L143), `test_te_fold_for_a_session_uses_its_pin(tmp_path, env, monkeypatch)` (L146-L158), `test_status_says_when_this_session_is_recorded_elsewhere(tmp_path, env, monkeypatch, capsys)` (L161-L173), `transcript(path, cwd)` (L177-L181), `legacy_session(st, sid, tp, cwd, folded, ...)` (L184-L195), `learned(st, label, facts)` (L198-L201), `test_a_clone_under_another_folder_name_is_carried_over_whole(tmp_path, env)` (L204-L222), `test_an_old_remote_carries_its_learned_state_under_the_new_name(tmp_path, env)` (L225-L239), `test_sessions_of_other_directories_leave_the_home_directory(tmp_path, env)` (L242-L263), `test_a_session_split_over_two_keys_counts_once(tmp_path, env)` (L266-L287), `test_where_a_compaction_found_the_agent_does_not_move_its_session(tmp_path, env)` (L290-L299), `test_a_repositorys_own_state_is_not_merged_away_by_a_visiting_session(tmp_path, env)` (L302-L315), `test_a_checkout_only_ever_visited_keeps_its_state_directory(tmp_path, env)` (L318-L329), `test_learned_state_moves_into_an_empty_mechanisms_directory(tmp_path, env)` (L332-L341), `test_a_pinned_session_follows_its_repository_into_a_merge(tmp_path, env)` (L344-L355), `test_te_repos_lists_merges_and_says_what_it_did(tmp_path, env, monkeypatch, capsys)` (L358-L373), `test_a_deny_list_applied_in_one_clone_is_still_proposed_in_another(tmp_path)` (L377-L386), `test_a_deny_list_record_from_0_1_0_is_still_read(tmp_path)` (L389-L399), `test_pending_sessions_fold_oldest_first(tmp_path, env)` (L402-L410), `test_a_session_start_says_once_what_carrying_state_over_moved(tmp_path, env)` (L413-L422), `claude_trap(path, cwd, i)` (L435-L455), `codex_trap(path, cwd, i)` (L458-L479), `agent_session(env, host, sid, cwd, i, ...)` (L482-L497), `injected(out, host)` (L500-L502), `as_0_1_0(env, key, old_key)` (L505-L521), `test_each_agents_learned_state_follows_its_repository_out_of_a_folder_named_key(tmp_path, env, monkeypatch, host)` (L525-L542), `test_each_agents_session_from_a_project_leaves_the_home_directory(tmp_path, env, monkeypatch, host)` (L546-L579), `test_each_agents_state_follows_a_renamed_remote_under_its_new_name(tmp_path, env, monkeypatch, host)` (L583-L603), `test_an_end_with_no_start_and_no_log_records_nothing(tmp_path, env, host)` (L608-L615), `test_a_change_where_the_state_is_read_only_is_refused_whole(tmp_path, env, monkeypatch, capsys)` (L621-L647)
### `tests/test_live_safety.py` (Python)

- **`tests/test_live_safety.py`** (105L) — What the plugin writes stays where it belongs and stays private.
  - Vars/Constants: `PLUGIN` L23
  - Symbols: `_mode(path)` (L26-L27), `test_a_symlinked_settings_directory_is_refused(repo, tmp_path, host, rel)` (L32-L39), `test_a_symlinked_settings_file_is_refused_and_its_target_untouched(repo, tmp_path)` (L42-L51), `test_a_settings_file_that_does_not_parse_is_refused_not_overwritten(repo, tmp_path)` (L54-L64), `test_a_git_file_pointing_out_of_the_repository_gets_no_exclude_line(repo, tmp_path)` (L67-L74), `test_a_symlinked_exclude_file_is_not_written_through(repo, tmp_path)` (L77-L82), `test_a_loose_state_root_is_made_private_and_the_launcher_is_owner_only(tmp_path)` (L87-L93), `test_the_command_line_creates_its_state_private(repo, tmp_path)` (L98-L105)
### `tests/test_plugin_package.py` (Python)

- **`tests/test_plugin_package.py`** (507L) — The installable plugin: manifests, hook files, launchers, and the self-contained bundle.
  - Vars/Constants: `REPO` L18, `PLUGIN` L19, `SH` L21, `EVENTS` L22, `WINDOWS_ENV` L94, `MECHANISMS` L171, `CORE_MODULES` L172
  - Symbols: `_json()` (L25-L27), `_commands(hooks_doc)` (L30-L34), `test_manifests_agree_on_identity()` (L37-L49), `test_hook_files_run_the_launcher_on_every_event(name, host)` (L54-L70), `test_marketplace_lists_the_plugin_directory()` (L73-L77), `test_no_bin_directory()` (L80-L83), `_run_hook(launcher, payload, env)` (L86-L89), `_hook_env(tmp_path)` (L97-L102), `test_the_launcher_runs_the_dispatcher_from_the_checkout(tmp_path)` (L105-L112), `test_the_launcher_fails_open_without_python(tmp_path)` (L115-L119), `test_the_bootstrap_answers_no_change_on_an_old_python(tmp_path, monkeypatch)` (L122-L134), `test_the_bundle_runs_without_a_checkout(tmp_path)` (L137-L167), `_imports(path)` (L175-L187), `_core_files()` (L190-L197), `test_the_mechanisms_never_import_the_plugin_runtime()` (L200-L217), `test_the_plugin_ships_and_loads_no_benchmark_code()` (L220-L239), `test_the_package_is_stdlib_only_and_never_touches_the_benchmark_harness()` (L242-L259), `test_a_resumed_pi_conversation_keeps_the_section_it_carries()` (L262-L294), `test_the_plugin_directory_is_also_a_pi_package()` (L297-L320), `test_the_plugin_carries_the_core_as_symlinks_an_install_copy_follows(tmp_path)` (L325-L342), `test_a_codex_install_copy_finds_the_core_in_the_marketplace_it_came_from(tmp_path)` (L345-L376), `test_a_claude_install_copy_without_symlinks_finds_the_core_in_its_marketplace(tmp_path)` (L379-L402), `test_codex_gets_its_commands_as_plugin_skills_and_no_one_else_does()` (L405-L424), `test_the_commands_keep_their_earlier_names(tmp_path, monkeypatch, capsys)` (L427-L444), `test_toolprune_note_after_refresh_catalog(tmp_path, monkeypatch, capsys)` (L447-L462), `test_codex_sees_no_claude_format_commands_folder()` (L465-L471), `_shipped_python()` (L474-L479), `test_text_io_names_its_encoding()` (L482-L507)
### `tests/test_trace.py` (Python)

- **`tests/test_trace.py`** (234L) — Trace seam: load_trajectory / tool_usage / parse_catalog over synthetic transcripts.
  - Vars/Constants: `_SCHEMA_LOG` L73, `_FLAT_LOG` L78
  - Symbols: `test_load_trajectory_claude(tmp_path)` (L8-L15), `test_a_claude_request_blob_repeating_the_conversation_adds_no_call(tmp_path)` (L18-L38), `test_tool_usage_counts(tmp_path)` (L41-L48), `test_parse_catalog_codex_default()` (L51-L53), `test_parse_catalog_missing_returns_empty(tmp_path)` (L56-L58), `_checkpoint_transcript()` (L81-L86), `test_flat_catalog_parses_name_fingerprint_form()` (L89-L94), `test_schema_catalog_still_wins_and_keeps_descriptions(tmp_path)` (L97-L101), `test_flat_used_when_schemas_and_checkpoint_are_gone(tmp_path)` (L104-L110), `test_usage_checkpoint_source_is_still_read(tmp_path)` (L113-L118), `test_no_source_reports_none_not_empty_catalog(tmp_path)` (L121-L126), `_p1p2(row)` (L137-L150), `test_explicit_attempt_fields_win()` (L153-L155), `test_legacy_row_second_attempt_pass_is_not_pass_at_1()` (L158-L160), `test_legacy_row_first_attempt_pass()` (L163-L164), `test_legacy_row_failed_every_attempt()` (L167-L168), `test_unreached_task_counts_in_neither_metric()` (L171-L173), `test_single_attempt_domain_collapses_to_resolved()` (L176-L179), `_jsonl(path, records)` (L182-L186), `test_a_claude_session_counts_the_prompts_the_person_gave(tmp_path)` (L189-L205), `test_a_codex_session_counts_one_prompt_per_turn(tmp_path)` (L208-L215), `test_a_copilot_session_counts_its_user_messages(tmp_path)` (L218-L222), `test_a_pi_session_counts_the_prompts_on_its_active_branch(tmp_path)` (L226-L234)
### `tokenopt/__init__.py` (Python)

- **`tokenopt/__init__.py`** (21L) — TokenOpt: experience-driven black-box cost control for coding agents.
### `tokenopt/config.py` (Python)

- **`tokenopt/config.py`** (152L) — The mechanisms' own configuration, one dataclass each (the plugin's settings are
  - Symbols: `InjectionConfig [__post_init__@42-44, paid@47-49]` (L18-L49), `ToolingConfig [enabled@70-71]` (L53-L71), `SpiralConfig [__post_init__@93-96, enabled@99-100]` (L75-L100), `needs_optimizer(config)` (L103-L122), `EconomizerConfig [from_args@132-152]` (L126-L152)
### `tokenopt/domain.py` (Python)

- **`tokenopt/domain.py`** (77L) — `DomainAdapter`: everything the mechanisms need to know about where they run.
  - Symbols: `DomainAdapter(Protocol) [load_trajectory@32-34, tool_usage@36-38, parse_catalog@40-42, parse_catalog_with_source@44-48, protected_tools@51-53, inapplicable_tools@55-57, ...]` (L26-L77)
### `tokenopt/ledger.py` (Python)

- **`tokenopt/ledger.py`** (74L) — One cost definition for every mechanism.
  - Vars/Constants: `OVERHEAD_KEYS` L19
  - Symbols: `_num(x)` (L29-L30), `overhead(row)` (L33-L35), `effective_exec(row)` (L38-L40), `CostLedger [__init__@49-52, add@54-62, cum_total@65-66, amortized_per_task@69-70, overhead_frac@73-74]` (L43-L74)
### `tokenopt/loopguard` (Python)

- **`tokenopt/loopguard/__init__.py`** (27L) — Failure-loop intervention: notice a prompt-turn stuck in a failing loop, redirect it once,
- **`tokenopt/loopguard/envelope.py`** (205L) — The per-repository envelope: how long a turn that ended well usually runs.
  - Vars/Constants: `ENVELOPE_HISTORY` L148, `_ENVELOPE_KEYS` L153
  - Symbols: `_percentile(xs, p)` (L14-L27), `EnvelopeTracker [__init__@50-70, update@72-80, envelope@83-88, thresholds@90-144]` (L30-L144), `load_envelope(store, level, overrides)` (L157-L164), `thresholds(tracker, overrides)` (L167-L176), `base_thresholds(level, overrides)` (L179-L184), `save_envelope(store, tracker)` (L187-L191), `record_turn(store, guard, level, stopped_normally, overrides)` (L194-L205)
- **`tokenopt/loopguard/judge.py`** (102L) — The loop guard's two optional paid calls: a stuck judge and a redirect writer.
  - Vars/Constants: `STUCK_JUDGE_SYSTEM` L15, `NUDGE_WRITER_SYSTEM` L66
  - Symbols: `llm_stuck_judge(digest, runner, model)` (L30-L63), `llm_nudge_writer(digest, runner, model)` (L83-L102)
- **`tokenopt/loopguard/rules.py`** (198L) — When a trajectory counts as stuck, and what to do about it.
  - Vars/Constants: `DEFAULT_THRESHOLDS` L20, `SPIRAL_LEVELS` L53
  - Symbols: `scaled_thresholds(level)` (L69-L75), `gate_for_judge(state, thr)` (L78-L90), `is_stuck(state, thr)` (L93-L106), `assess_abort(state, envelope, judge, thr)` (L109-L180), `nudge_text(state)` (L183-L198)
- **`tokenopt/loopguard/shell_edits.py`** (194L) — Edits made through the shell, which an edit-tool counter does not see.
  - Vars/Constants: `_HEREDOC_START` L16, `_OPS` L17, `_OUT` L18, `_SKIP_OPERAND` L19, `_SOURCE_FILE` L22, `_PYTHON` L26, `_PY_OPEN_LIT` L27, `_PY_OPEN_VAR` L28, `_PY_WRITE_PATH_LIT` L29, `_PY_WRITE_PATH_VAR` L31, `_PATCH_FILE` L34
  - Symbols: `_not_scratch(path)` (L37-L38), `_unquote(t)` (L41-L42), `_split_heredocs(cmd)` (L45-L62), `_tokens(text)` (L65-L71), `_commands(shell)` (L74-L105), `_inplace_files(tokens, inplace_flag, script_flag)` (L108-L125), `_py_writes(text)` (L128-L146), `shell_edit_targets(cmd)` (L149-L184), `fold_shell_edits(st, names)` (L187-L194)
- **`tokenopt/loopguard/state.py`** (248L) — What the loop guard reads off a trajectory: a per-call fold of its failure-loop signals.
  - Vars/Constants: `TEST_RUN_RE` L17, `ERR_RE` L20, `_EDIT_TOOLS` L29, `_CONTENT_TOOLS` L32, `_TOOL_CANON` L38
  - Symbols: `canon_tool(name)` (L49-L50), `completed_calls(line, pend)` (L53-L113), `basename(p)` (L116-L117), `_failure_sig(text)` (L120-L134), `SpiralState [__init__@143-151, edit_churn@156-157, distinct_edit_files@160-161, stagnation@164-168, update@170-212, recent_digest@214-232, ...]` (L137-L239), `state_from_trajectory(path, load_trajectory)` (L242-L248)
- **`tokenopt/loopguard/turn.py`** (431L) — `TurnGuard`: the loop guard for one prompt-turn, one tool call at a time.
  - Vars/Constants: `_SLOTS` L28, `VERIFY_RE` L36, `_SHELLS` L51, `_QUOTED_RE` L52, `_SEP_RE` L53, `_NOT_A_RUN_RE` L55, `_PREFIX_RE` L57, `_REPORT_RE` L60, `_RANK` L61, `_RUN_FAILED_RE` L105, `_RUN_PASSED_RE` L118, `_EDIT` L173
  - Symbols: `status_of_tests(cmd)` (L64-L101), `runner_verdict(text)` (L132-L170), `state_to_dict(st)` (L176-L177), `state_from_dict(d)` (L180-L185), `TurnGuard [__init__@197-219, to_dict@221-232, _track@235-253, resolved_proxy@255-264, verification_state@272-277, live_digest@279-280, ...]` (L188-L431)
### `tokenopt/microskills` (Python)

- **`tokenopt/microskills/__init__.py`** (20L) — Micro-skill synthesis and injection: learn short repository facts from finished sessions,
- **`tokenopt/microskills/distiller.py`** (794L) — The paid proposer: an LLM that authors repository facts, each with a host-run detector.
  - Vars/Constants: `PROPOSE_EVERY` L28, `WINDOW` L30, `MAX_CANDS` L31, `MIN_CITE` L32, `MAX_EXTRACTORS` L33, `RAW_SAMPLE` L34, `ABSTAIN_GATE` L35, `STATE_SUBDIR` L36, `BLOB_CAP` L37, `PYTEST_RE` L40, `REPRO_RE` L41, `BADARG_RE` L42, `CHECK_RE` L141, `TEST_RE` L148, `MISSING_CMD_RE` L152 (+11 more)
  - Symbols: `load_calls(fp)` (L46-L97), `bash_cmds(calls)` (L100-L105), `build_digest(repo, transcript_path, iid, resolved, generic)` (L109-L136), `_command_failed(out)` (L166-L171), `_relative(text, roots)` (L174-L182), `error_signature(out, roots)` (L185-L195), `build_generic_digest(repo, transcript_path, iid, resolved)` (L198-L234), `_templates(cmds, cap)` (L237-L251), `proposer_view(dg)` (L254-L256), `_rx(pat)` (L259-L265), `Detector [__init__@289-294, _exercised@296-301, _fired@303-308, verdict@310-319]` (L287-L319), `DetectorV3Scope(Detector) [__init__@325-327, _lookup@329-335, _exercised@337-338, _fired@340-341]` (L322-L341), `Extractor [__init__@348-352, compute@354-361, to_dict@363-364]` (L345-L364), `Fact [__init__@369-376, state@379-380, injectable@382-383, firing_rate@385-386, observe@388-394, to_dict@396-397, ...]` (L368-L403), `build_proposer_prompt(repo, window, existing, existing_feats, raw_excerpts, ...)` (L479-L514), `parse_payload(raw)` (L517-L529), `_reparse_cmds(dg)` (L532-L536), `Distiller [__init__@550-565, _observe_fact@568-569, _featurize@571-579, _sensed@581-585, _coverage@587-597, _abstaining_excerpts@599-611, ...]` (L540-L794)
- **`tokenopt/microskills/envfacts.py`** (560L) — Environment facts: micro-skills learned for free from recurring failures.
  - Vars/Constants: `STATE_SUBDIR` L43, `MAX_FACTS` L44, `MAX_TOKENS` L45, `HEADER` L46, `GENERIC_HEADER` L48, `_LINT_RE` L51, `_ERROR_PHRASE` L54, `CONTRADICT_STREAK` L146
  - Symbols: `EnvFact [__init__@67-74, state@78-79, injectable@81-82, firing_rate@84-85, claim@88-117, _best@119-121, ...]` (L66-L143), `fold(fact, now, verdict, fired, exercised, ...)` (L149-L167), `typed_ok(o)` (L170-L174), `_repairs(form, a_form, intent)` (L177-L181), `_moves_shell(form)` (L184-L185), `_usage(form, args)` (L188-L192), `_root(form)` (L195-L203), `_join(items)` (L206-L212), `lint_ok(text)` (L215-L216), `EnvFactsDistiller [__init__@235-245, header@249-250, render@252-258, injected_ids@260-262, seed_injected@264-269, injectable_claims@271-273, ...]` (L222-L560)
- **`tokenopt/microskills/lifecycle.py`** (117L) — The lifecycle every learned fact goes through, whoever proposed it.
  - Vars/Constants: `K_PROMOTE` L15, `GAMMA` L16, `LAMBDA` L17, `SCORE_FLOOR` L18, `HARD_KILL` L19, `FIRE_GATE` L20, `FIRE_MIN_N` L21
  - Symbols: `edited_pyfiles(calls)` (L24-L35), `edited_files(calls)` (L38-L50), `Lifecycle [__init__@54-64, to_dict@66-70, from_dict@73-76, _drifted_confirms@78-86, score@88-91, firing_rate@93-94, ...]` (L53-L117)
- **`tokenopt/microskills/observe.py`** (709L) — What a finished session shows about its environment: classified commands and outcomes.
  - Vars/Constants: `PYTHON_GIT` L49, `NODE_WEB` L60, `GENERIC` L72, `BUILD_SUBS` L92, `_RUN_SCRIPT_HEADS` L94, `DEFAULT_VOCAB` L96, `INTERPRETERS` L98, `RUNNER_HEADS` L99, `RUNNER_SCRIPTS` L100, `RUNNER_MODULES` L101, `PACKAGE_TOOLS` L102, `FETCH_HEADS` L103, `GIT_FETCH_SUBS` L104, `GIT_PROBE_SUBS` L105, `ENV_PROBE_HEADS` L107 (+29 more)
  - Symbols: `Vocabulary` (L26-L46), `unwrap(cmd)` (L167-L179), `segments(cmd)` (L182-L205), `_tokens(seg)` (L208-L209), `Observation [__init__@217-222, __repr__@224-225]` (L212-L225), `repository_top(start)` (L228-L241), `_cd_target(cur, target, root, top)` (L244-L272), `_shell_path(p)` (L278-L285), `_shell_isabs(p)` (L288-L289), `classify_command(cmd, call_index, vocab, cwd, root, ...)` (L292-L367), `_runner_script(rest, vocab)` (L370-L378), `_classify(head, base, rest, body, prefix, ...)` (L381-L446), `_probe_kind(sub, args)` (L449-L463), `error_class(output)` (L466-L470), `_exit_code_hint(output)` (L473-L475), `_label_failed(labels, out)` (L486-L492), `_test_labels(o)` (L517-L540), `label_rule(a, b)` (L543-L558), `_env_calls(cmd, out, success)` (L561-L567), `form_failed(o)` (L570-L577), `form_worked(o)` (L580-L584), `observe_task(transcript_path, vocab)` (L587-L692), `_error_line(out, err)` (L695-L702), `is_bare(form)` (L705-L709)
- **`tokenopt/microskills/stage.py`** (132L) — `PrefixStage`: the micro-skill lifecycle hook -- render before a session, learn after it.
  - Symbols: `ComposedDistiller [__init__@22-23, opt_tokens@26-27, now@30-31, render@33-36, injected_ids@38-39, seed_injected@41-42, ...]` (L16-L56), `PrefixStage(Stage) [__init__@66-106, render@108-110, injected_ids@112-115, after_task@117-132]` (L60-L132)
### `tokenopt/plugin` (Python)

- **`tokenopt/plugin/__init__.py`** (30L) — The plugin runtime: the three mechanisms inside a person's own sessions, through the hooks
- **`tokenopt/plugin/accounting.py`** (121L) — The session ledger: what each session cost, on the experiments' basis, and what the plugin
  - Vars/Constants: `FALLBACK_WEIGHTS` L14
  - Symbols: `effective(usage)` (L17-L26), `overhead_total(overhead)` (L29-L30), `summarize(records)` (L33-L53), `summarize_project(ctx, records)` (L56-L110), `fmt_tokens(n)` (L113-L121)
- **`tokenopt/plugin/adapter.py`** (163L) — `LiveAdapter`: the DomainAdapter for a real repository in a real session.
  - Vars/Constants: `INTERACTIVE_PROTECTED` L37, `COPILOT_PROTECTED` L52, `HIGH_RISK` L60, `HIGH_RISK_FACTOR` L61, `_PY_MARKERS` L76, `_NODE_MARKERS` L78
  - Symbols: `_Protected(frozenset) [__new__@67-70, __contains__@72-74]` (L64-L74), `detect_vocabulary(repo_root, preference)` (L81-L89), `catalog_path(state_root, host)` (L92-L93), `load_catalog(state_root, host)` (L96-L103), `LiveAdapter [__init__@109-114, load_trajectory@117-118, tool_usage@120-121, parse_catalog@123-124, parse_catalog_with_source@126-141, protected_tools@144-146, ...]` (L106-L163)
- **`tokenopt/plugin/antigravity_mcp.py`** (458L) — TokenOpt MCP App server for Antigravity Desktop (side pane & global sidebar).
  - Vars/Constants: `_HERE` L17, `_REPO_ROOT` L18, `APP_URI` L27, `PROTOCOL_VERSION` L28, `TOOLS` L277
  - Symbols: `_app_html_path()` (L31-L42), `_read_app_html()` (L45-L50), `_transcript_meta(tp)` (L53-L102), `_discover_antigravity_transcripts(limit)` (L105-L133), `_clean_repo_label(label, root_path)` (L136-L142), `_build_dashboard(cwd, session_id, transcript)` (L145-L274), `_handle_request(req)` (L331-L431), `main()` (L434-L454)
- **`tokenopt/plugin/changes.py`** (334L) — Log frequent file edits and surface repeated hardcoded changes as variable candidates.
  - Vars/Constants: `EDIT_TOOLS` L6, `_ASSIGN_RE` L12
  - Symbols: `_extract_pairs(args)` (L17-L44), `_extract_keys(pairs)` (L47-L57), `record_edit(store, session_id, tool_name, args)` (L60-L76), `summarize_changes(store, min_edits)` (L79-L130), `_flow_signature(tool_name, args)` (L133-L155), `_automation_hint(sig, is_sequence)` (L158-L169), `record_flow(store, session_id, tool_name, args)` (L172-L183), `summarize_flows(store, min_repeats)` (L186-L235), `_snippet_for(flow)` (L238-L248), `deterministic_candidates(store, min_repeats, min_sessions)` (L251-L258), `_slug(text)` (L261-L263), `_extract_command(flow)` (L266-L273), `auto_materialize(store, repo_root, min_repeats, min_sessions)` (L276-L334)
- **`tokenopt/plugin/cli.py`** (977L) — `te` -- inspect and steer what TokenOpt does in your sessions.
  - Symbols: `_ctx(args, env, session_id)` (L51-L53), `_unwritable(path)` (L56-L68), `_refuse_unwritable(path)` (L71-L80), `_session_ctx(args, session_id)` (L83-L92), `_session_note(ctx, env)` (L95-L104), `cmd_status(args)` (L108-L184), `cmd_microskills(args)` (L187-L205), `_toolprune_show(ctx, unt)` (L209-L268), `_wait_and_apply(args)` (L271-L298), `_proposal(ctx, unt)` (L301-L306), `cmd_toolprune(args)` (L309-L396), `cmd_repomap(args)` (L400-L419), `_rtk_hook()` (L422-L432), `_config_view(cfg)` (L436-L463), `cmd_config(args)` (L466-L512), `cmd_fold(args)` (L515-L523), `cmd_judge(args)` (L526-L530), `_when(ts)` (L534-L535), `_print_moves(done)` (L538-L547), `cmd_repos(args)` (L550-L613), `cmd_probe(args)` (L616-L621), `_latest_session_transcript(ctx, session_id)` (L624-L649), `cmd_context(args)` (L652-L722), `cmd_changes(args)` (L725-L748), `cmd_flows(args)` (L751-L782), `cmd_doctor(args)` (L785-L874), `build_parser()` (L877-L945), `_recent_host(cwd)` (L948-L962), `main(argv)` (L965-L973)
- **`tokenopt/plugin/config.py`** (386L) — The plugin's settings: which mechanisms act in real sessions, and how far each may go.
  - Vars/Constants: `MICROSKILLS` L66, `TOOLPRUNE` L67, `LOOPGUARD` L68, `REPOMAP` L69, `MODES` L70, `AGGR` L71, `ON_VALUE` L74, `_ON` L76, `_OFF` L77, `_VALUE_ALIASES` L79, `ALIASES` L82, `_THRESHOLD_PREFIXES` L94, `OBSOLETE` L98, `LOOPGUARD_KEYS` L107, `_ENV` L253 (+1 more)
  - Symbols: `canonical(key)` (L124-L129), `_threshold_name(key)` (L132-L137), `LiveConfig [as_dict@175-178, set@180-228, _set_threshold@230-249]` (L141-L249), `_read(path)` (L276-L282), `_old_names_first(items)` (L285-L287), `load_config(root, repo_dir, env)` (L290-L314), `_drop_old_names(current, key)` (L317-L321), `write_config(path, updates)` (L324-L354), `unset_config(path, keys)` (L357-L378), `_write(path, obj)` (L381-L386)
- **`tokenopt/plugin/context.py`** (96L) — `LiveContext`: everything one hook call or CLI command needs about where it is running.
  - Symbols: `LiveContext [mech_dir@24-26, headless@29-30, is_headless@32-39, build@42-59, settle@61-71, spawn@73-96]` (L14-L96)
- **`tokenopt/plugin/controller.py`** (477L) — `LiveController`: what the plugin does at each hook.
  - Vars/Constants: `TURN_HISTORY` L31
  - Symbols: `LiveController [__init__@35-41, _sess_name@44-45, _session@47-55, _save@57-62, _cmd@64-74, _log@76-78, ...]` (L34-L477)
- **`tokenopt/plugin/denylist.py`** (548L) — Writing an approved tool-pruning proposal into each agent's own settings, and taking it back.
  - Vars/Constants: `SETTINGS_REL` L52, `CODEX_CONFIG_REL` L53, `COPILOT_SETTINGS_REL` L54, `_SETTINGS` L56, `_UNITS` L57, `CODEX_TOGGLES` L61, `CODEX_LIVE_CAPABILITIES` L72, `MARK` L73, `APPLIED` L173, `_HEADER_RE` L288, `_ANY_HEADER_RE` L289
  - Symbols: `supports(host)` (L76-L77), `unit(host, plural)` (L80-L82), `settings_path(repo_root, host)` (L85-L86), `_read_settings(path)` (L89-L108), `_guard_target(repo_root, path)` (L111-L121), `write_json(path, obj)` (L124-L130), `_write_text(path, text)` (L133-L138), `_exclude_from_git(repo_root, rel)` (L141-L167), `_canon(path)` (L176-L177), `applied_by_path(doc)` (L180-L186), `kept_by_path(doc)` (L189-L193), `write_applied(store, by_path, kept)` (L196-L201), `kept_for(store, repo_root, host)` (L204-L207), `set_kept(store, repo_root, host, add, remove)` (L210-L216), `applied(store, path)` (L219-L224), `applied_for(store, repo_root, host)` (L227-L229), `_record(store, items, path)` (L232-L236), `_json_list_keys(host)` (L240-L241), `_apply_json_list(repo_root, items, store, host)` (L244-L260), `_restore_json_list(repo_root, store, items, host)` (L263-L284), `_sections(lines)` (L292-L301), `_key_set(lines, table, key)` (L304-L317), `_toml_insert(text, table, key, value, tag)` (L320-L346), `_toml_remove(text, tags)` (L349-L370), `_toml_valid(text)` (L373-L382), `_git_tracked(repo_root, rel)` (L385-L392), `codex_config_error(repo_root, cli, timeout)` (L395-L410), `_apply_codex(repo_root, capabilities, store)` (L413-L447), `_restore_codex(repo_root, store, capabilities)` (L450-L465), `copilot_trusted_folders(env)` (L468-L477), `copilot_folder_trusted(path, env)` (L480-L490), `codex_home(env)` (L493-L495), `codex_project_trusted(repo_root, env)` (L498-L518), `apply(repo_root, tools, store, host)` (L522-L526), `restore(repo_root, store, tools, host)` (L529-L533), `copilot_server_proposal(raw, catalog, used, servers)` (L536-L545)
- **`tokenopt/plugin/fold.py`** (461L) — Folding a finished session into what the plugin knows about its repository.
  - Vars/Constants: `STALE_S` L32, `FOLD_LOCK_WAIT_S` L40, `PENDING_MAX_S` L51, `WAITER_POLL_S` L52, `CODEX_HIGH_RISK` L355
  - Symbols: `_run_dir(workdir, trace_path)` (L55-L63), `_fold_microskills(ctx, adapter, run_dir, session_id, injected)` (L66-L94), `enough_evidence(sessions, prompts, cfg, high_risk)` (L97-L106), `_fold_toolprune(ctx, adapter, run_dir, session_id, transcript, ...)` (L109-L193), `_server_summary(stage, servers, prompt_streaks)` (L196-L211), `_fold_toolprune_codex(ctx, adapter, session_id, transcript, workdir, ...)` (L214-L277), `_hold(doc, prior, proposal, root)` (L280-L287), `last_activity(ctx)` (L290-L309), `apply_pending(ctx, now)` (L312-L341), `schedule_pending(ctx)` (L344-L350), `fold_session(ctx, session_id, transcript_path)` (L358-L425), `pending_sessions(ctx, exclude, stale_s, now)` (L428-L451), `spawn_fold(ctx, session_ids)` (L454-L461)
- **`tokenopt/plugin/hook.py`** (85L) — The entry point every plugin hook executes: hook JSON on stdin, hook JSON on stdout.
  - Symbols: `_truthy(v)` (L19-L20), `run(payload, env, host_hint)` (L23-L31), `_record_error(env)` (L34-L43), `main(argv, stdin, stdout, env)` (L46-L81)
- **`tokenopt/plugin/hosts.py`** (596L) — Host adapters: one per coding agent whose hooks the live controller runs under.
  - Vars/Constants: `_RESPONSE_KEYS` L49, `_EXIT_RE` L51, `_COPILOT_EXIT_RE` L53, `_PATCH_FILE_RE` L54, `RESULT_CAP` L55, `PROGRESS` L58, `_CODEX_SHELL` L267, `_PROMPT_FLAG` L463, `HOSTS` L556
  - Symbols: `response_text(resp, cap)` (L61-L81), `merge_outputs()` (L84-L107), `Host [session_id@123-124, transcript@126-127, cwd@129-130, env_session_id@132-135, turn_key@137-138, is_subagent@140-141, ...]` (L110-L196), `_failure_response(p)` (L199-L208), `_exit_code(resp)` (L211-L230), `ClaudeCode(Host) [turn_key@241-242, env_session_id@244-246, headless@248-255, session_usage@257-258, prompt_count@260-261, tool_usage@263-264]` (L233-L264), `Codex(Host) [turn_key@277-278, tool_call@280-293, headless@295-304, mechanism_trace@306-309, session_usage@311-312, prompt_count@314-315]` (L271-L315), `Pi(Host) [turn_key@338-339, headless@341-342, mechanism_trace@344-347, prompt_count@349-350, session_usage@352-353]` (L318-L353), `OpenCode(Host) [turn_key@379-380, headless@382-383, mechanism_trace@385-388, prompt_count@390-391, session_usage@393-394]` (L356-L394), `copilot_home(env)` (L397-L399), `Copilot(Host) [transcript@411-415, cwd@417-418, context@420-421, notice@423-424, headless@426-431, tool_call@433-436, ...]` (L402-L460), `_ancestor_args(limit)` (L466-L485), `Antigravity(Host) [session_id@496-497, transcript@499-500, cwd@502-505, context@507-508, notice@510-511, tool_call@513-534, ...]` (L488-L553), `default_host(env, recent)` (L560-L574), `detect(payload, env, hint)` (L577-L596)
- **`tokenopt/plugin/judge.py`** (104L) — The loop guard's judge, off the hook's critical path.
  - Vars/Constants: `REQUEST` L21, `RESULT` L22
  - Symbols: `AsyncJudge [__init__@28-31, start@33-40, poll@42-50]` (L25-L50), `NoVerdict [start@57-58, poll@60-61]` (L53-L61), `run_job(ctx, session_id, job_id)` (L64-L97), `spawn_job(ctx, session_id, job_id)` (L100-L104)
- **`tokenopt/plugin/paths.py`** (253L) — Where live state lives, and which repository a session belongs to.
  - Vars/Constants: `HOME_ENV` L23, `_REMOTE_RE` L160, `_URL_RE` L161
  - Symbols: `state_root(env)` (L26-L30), `secure_root(env)` (L33-L46), `launcher_path(env)` (L49-L50), `ensure_launcher(env)` (L53-L84), `home_dir(env)` (L87-L91), `_gitdir_of_file(dot)` (L94-L106), `is_git_entry(dot)` (L109-L118), `find_repo_root(start, env)` (L121-L140), `_git_common_dir(root)` (L143-L157), `origin_url(root)` (L164-L185), `normalize_remote(url)` (L188-L195), `_slug(text)` (L198-L199), `digest(canon)` (L202-L203), `RepoId` (L211-L216), `_main_checkout(root)` (L219-L226), `repo_identity(cwd, env)` (L229-L248), `repo_state_dir(repo, host, env)` (L251-L253)
- **`tokenopt/plugin/probe.py`** (245L) — `te --host copilot probe`: the plugin, end to end, in real Copilot sessions on your own model.
  - Vars/Constants: `PROMPT` L37, `_PYTEST_STUB` L43, `_RUNNER_RE` L49, `_TRAP_RE` L50
  - Symbols: `test_commands(cmds)` (L53-L56), `_write(path, text, mode)` (L59-L63), `make_repo(root)` (L66-L89), `_plugin_root()` (L92-L100), `_session_env(state, trap)` (L103-L115), `run_session(repo, env, plugin, model, cli, ...)` (L118-L135), `inspect_session(sid)` (L138-L160), `_wait_folded(ctx, sid, timeout)` (L163-L169), `_line(r)` (L172-L175), `run(sessions, model, keep, cli, out)` (L178-L245)
- **`tokenopt/plugin/repomap.py`** (219L) — The repository map: aider's ranked map of a repository's key files and symbols, in context.
  - Vars/Constants: `GEN` L36, `HEADER` L38, `PROBE` L41, `REFRESH_TIMEOUT_S` L42, `_IDENT_RES` L195
  - Symbols: `_repo_dir(ctx)` (L45-L47), `_state_path(ctx)` (L50-L51), `_cache_dir(ctx)` (L54-L55), `read_state(ctx)` (L58-L64), `_write_state(ctx, d)` (L67-L73), `head_commit(root)` (L76-L82), `_has_aider(python, env)` (L85-L90), `_aider_command_python()` (L93-L108), `find_python(ctx)` (L111-L128), `_gen_env(ctx)` (L131-L135), `generate(ctx, python, idents, timeout)` (L138-L151), `refresh(ctx)` (L154-L174), `stale(ctx)` (L177-L180), `spawn_refresh(ctx)` (L183-L187), `cached_block(ctx)` (L190-L192), `prompt_idents(text)` (L200-L206), `for_prompt(ctx, prompt)` (L209-L219)
- **`tokenopt/plugin/repomap_gen.py`** (96L) — Host-side aider repo-map generator. Prints the map to stdout.
  - Vars/Constants: `SKIP` L24, `VENDORED` L30, `MINIFIED` L32, `MAX_BYTES` L33
  - Symbols: `_git_files(repo)` (L36-L52), `main()` (L55-L92)
- **`tokenopt/plugin/repos.py`** (855L) — Which repository's state a session belongs to, over time: session pins, the checkout index,
  - Vars/Constants: `INDEX` L39, `LAYOUT` L40, `PIN_MAX_AGE_S` L41, `LOCK_WAIT_S` L42, `MIGRATE_RESPAWN_S` L43, `_FIELDS` L44, `LEARNED` L47, `_CWD_RE` L183
  - Symbols: `repos_dir(root)` (L50-L51), `_repo_dir(root, key)` (L54-L55), `_record_error(root)` (L58-L65), `_pin_store(root, host)` (L69-L70), `_pin_name(session_id)` (L73-L74), `_repo_from(d)` (L77-L80), `pinned(root, host, session_id)` (L83-L102), `pin(root, host, session_id, repo, cwd)` (L105-L107), `prune_pins(root, host, now, max_age_s)` (L110-L130), `_legacy_root(start, env)` (L134-L145), `legacy_key(cwd, env)` (L148-L154), `_host_dirs(repo_dir)` (L158-L163), `_sessions(st)` (L166-L180), `_transcript_cwd(path)` (L186-L193), `session_cwd(rec, folded)` (L196-L201), `_transcript_of(rec, folded_entry)` (L204-L205), `_has_learned(st)` (L208-L213), `dir_label(repo_dir)` (L216-L234), `note_repo(root, repo)` (L237-L245), `_write_lines(st, name, records)` (L249-L256), `_rename_label(mech_dir, label)` (L259-L289), `_take_learned(src, dst, label)` (L292-L307), `_merge_applied(src, dst)` (L310-L319), `_merge_envelope(src, dst)` (L322-L330), `_locks(stores, timeout)` (L334-L345), `_merge_host(src, dst, sids, whole, label, ...)` (L348-L428), `merge_whole(root, src_key, dst_key, label, timeout)` (L431-L458), `_resolve(cwd, env, cache)` (L461-L467), `plan_dir(root, key, env, cache)` (L470-L490), `_live(root, key, env, cache, idx)` (L493-L500), `migrate_dir(root, key, env, timeout, cache, ...)` (L503-L548), `_record_moves(idx, done)` (L552-L562), `_candidates(root, repo, env, idx)` (L565-L585), `_prune_index(idx, now)` (L588-L592), `adopt(root, repo, env, timeout)` (L595-L627), `migrate_all(root, env, timeout)` (L630-L661), `merge(root, src_key, dst_repo, timeout)` (L664-L675), `needs_migration(root)` (L678-L685), `start_migration(ctx)` (L688-L704), `run_migration(root, env)` (L707-L715), `migration_notice(root, command)` (L718-L735), `refold_moved(done, env)` (L738-L749), `settle(root, host, repo, cwd, env, ...)` (L752-L763), `how_words(how, remote)` (L767-L772), `describe(repo)` (L775-L777), `ignored_git_entries(cwd, env)` (L780-L794), `listing(root, env, current)` (L797-L843), `home_git_note(env)` (L846-L855)
- **`tokenopt/plugin/sidecall.py`** (386L) — Side calls -- the proposer, the stuck judge, the nudge writer -- on the user's own agent.
  - Vars/Constants: `TIMEOUT_S` L50, `_SIGNED_OUT_RE` L59, `_FLAGS` L110, `PI_FLAGS` L183, `OPENCODE_CONFIG` L212, `_OC_FLAGS` L217, `COPILOT_TOOLS` L267, `BYOK_DEFAULT_MODEL` L274
  - Symbols: `_env()` (L53-L54), `_no_reply(host, out)` (L62-L82), `_pause_path(host, root)` (L85-L87), `paused(host, root)` (L90-L98), `resume(host, root)` (L101-L107), `claude_flags(cli)` (L113-L124), `claude_call(prompt, model, cli, timeout)` (L127-L143), `codex_call(prompt, model, cli, timeout)` (L146-L179), `pi_call(prompt, model, cli, timeout)` (L187-L205), `opencode_flags(cli)` (L220-L233), `opencode_call(prompt, model, cli, timeout)` (L236-L262), `copilot_model(paid_model, env)` (L277-L293), `copilot_call(prompt, model, cli, timeout)` (L296-L331), `antigravity_call(prompt, model, cli, timeout)` (L334-L367), `runner_for(host_name, config)` (L370-L386)
- **`tokenopt/plugin/store.py`** (124L) — JSON state on disk, written atomically and serialized across hook processes.
  - Symbols: `_try_lock(fh)` (L29-L35), `_unlock(fh)` (L38-L43), `Store [__init__@49-50, path@52-53, ensure@55-58, read@60-65, write@67-74, append@76-80, ...]` (L46-L124)
- **`tokenopt/plugin/toolcheck.py`** (261L) — Asking the host CLIs what tools a session really loads.
  - Symbols: `verify_copilot(repo_root, servers, cli)` (L25-L32), `verify_codex(repo_root, capabilities, cli, timeout)` (L35-L54), `_init_tools(extra_args, cli, timeout)` (L57-L83), `_Capture(BaseHTTPRequestHandler) [log_message@88-89, _send@91-97, do_GET@99-100, do_POST@102-120]` (L86-L120), `copilot_capture(extra_args, cwd, cli, timeout)` (L123-L162), `_request_tools(body)` (L165-L167), `_copilot_version(cli)` (L170-L176), `refresh_catalog(state_root, cli, host)` (L179-L198), `_prompt_tokens(extra_args, cli, timeout)` (L201-L212), `_codex_prompt_chars(overrides, cli, timeout)` (L215-L222), `measure(tools, cli, host)` (L225-L261)
- **`tokenopt/plugin/winspawn.py`** (77L) — Detached processes on Windows, where a hook's children die with it.
  - Vars/Constants: `_FLAGS` L22, `_BREAKAWAY` L25
  - Symbols: `spawn(cmd, cwd, env, log_path)` (L28-L37), `_spawn_wmi(cmd, cwd, env, log_path)` (L40-L61), `_run(spec_path)` (L64-L73)
### `tokenopt/pricing.py` (Python)

- **`tokenopt/pricing.py`** (205L) — Cache-aware effective-cost weighting for token accounting.
  - Vars/Constants: `MODEL_WEIGHTS` L47, `AGENT_DEFAULT_MODEL` L94, `WEIGHTS_CLAUDE` L101, `WEIGHTS` L110, `_BREAKDOWN_KEYS` L112
  - Symbols: `resolve_model(rec)` (L116-L132), `weights_for(rec)` (L135-L160), `has_breakdown(rec)` (L163-L166), `effective_tokens(rec, weights)` (L169-L186), `approx_tokens(text)` (L189-L191), `runner_effective_or_approx(runner, prompt, raw, real)` (L194-L205)
### `tokenopt/stage.py` (Python)

- **`tokenopt/stage.py`** (29L) — `Stage`: the lifecycle hooks a mechanism offers around one task (a session, in the plugin).
  - Symbols: `Stage [before_task@19-20, build_tools@22-23, run_kwargs@25-26, after_task@28-29]` (L16-L29)
### `tokenopt/toolprune` (Python)

- **`tokenopt/toolprune/__init__.py`** (18L) — Tool pruning: stop paying, on every request, for tool definitions a repository never uses.
- **`tokenopt/toolprune/codex.py`** (612L) — `CodexUntoolProfile`: tool pruning on Codex, where the unit is a capability package.
  - Vars/Constants: `CAPABILITY_DESCRIPTIONS` L37, `CAPABILITIES` L61, `_ITEM_TYPES_BY_CAPABILITY` L63, `_NAME_TO_CAPABILITY` L75, `_NESTED_TOOL_RE` L80, `_IMAGE_HINT` L121, `_SKILL_HINT` L126, `_SKILL_USE` L135, `_FAILED_STATUSES` L139, `_HINT_BASE_RELAY` L141, `_AUDIT_CAPABILITIES` L159, `_EVIDENCE_CANDIDATES` L252, `CORE_CAPABILITIES` L255, `CANDIDATE_CAPABILITIES` L256, `MIN_LOADED_EXPOSURES` L259 (+10 more)
  - Symbols: `_item_capabilities(item)` (L83-L115), `task_hints(problem_statement)` (L145-L153), `_wire_text(item)` (L164-L174), `_audit_capabilities(item)` (L177-L187), `inspect_usage(transcript_path)` (L190-L241), `relay_capabilities(logical_capabilities)` (L307-L312), `_contract_fingerprint()` (L315-L329), `CodexUntoolProfile [__init__@345-354, _new_state@357-379, _load@381-415, save@417-422, _choose_probe@425-437, _eligible_demotions@439-450, ...]` (L335-L612)
- **`tokenopt/toolprune/stage.py`** (199L) — `ToolingStage`: tool pruning's lifecycle hook -- learn which loaded tools go unused, and propose
  - Vars/Constants: `_CODEX_AGENTS` L24
  - Symbols: `ToolingStage(Stage) [__init__@30-68, build_tools@71-114, run_kwargs@116-132, after_task@135-199]` (L27-L199)
- **`tokenopt/toolprune/tools.py`** (104L) — The tool sets tool pruning never touches, and the optional per-task tool judge.
  - Vars/Constants: `INAPPLICABLE_TOOLS` L14, `PROTECTED_TOOLS` L41, `TOOL_JUDGE_DOMAIN` L51
  - Symbols: `judge_tools_for_task(problem_statement, catalog, runner, model, domain, ...)` (L66-L104)
### `tokenopt/trace` (Python)

- **`tokenopt/trace/__init__.py`** (52L) — Reading agent session logs: the one place that knows each agent's file format.
- **`tokenopt/trace/antigravity.py`** (251L) — Antigravity (`agy`) session transcript reader: tool calls, token usage, prompt count.
  - Vars/Constants: `_EXIT_CODE_RE` L21
  - Symbols: `_parse_arg_value(val)` (L24-L36), `_normalize_args(args)` (L39-L42), `_result_ok(tool_name, content, status)` (L45-L57), `antigravity_prompt_count(path)` (L60-L64), `antigravity_tool_usage(path)` (L67-L79), `antigravity_session_usage(path)` (L82-L104), `antigravity_context_timeline(path, spike_threshold)` (L107-L177), `_to_claude_tool(name, args)` (L180-L191), `antigravity_session_to_claude(path, out_path)` (L194-L251)
- **`tokenopt/trace/calls.py`** (75L) — Every agent's tool calls as one ordered list of `(name, args, result_text, success)`.
  - Vars/Constants: `RTK_PREFIX_RE` L22
  - Symbols: `strip_rtk_prefix(command)` (L25-L27), `_is_codex_exec(lines)` (L30-L31), `load_trajectory(path)` (L34-L47), `call_cwds(path)` (L50-L66), `tool_usage(path)` (L69-L75)
- **`tokenopt/trace/catalog.py`** (213L) — The tool catalog an agent loaded for a session: `{tool_name: description}`.
  - Vars/Constants: `CODEX_DEFAULT_TOOL_CATALOG` L24, `_CATALOG_RE` L41, `_CATALOG_FLAT_BLOCK_RE` L60, `_CATALOG_FLAT_ITEM_RE` L61, `_CLAUDE_CATALOG_SNAPSHOT` L98
  - Symbols: `parse_tool_catalog_flat(debug_log_text)` (L64-L70), `parse_tool_catalog(debug_log_text, max_desc)` (L73-L92), `_load_claude_catalog_snapshot(path)` (L102-L108), `parse_tool_catalog_claude(transcript_text, max_desc, snapshot)` (L111-L133), `_read(path)` (L136-L140), `catalog_sources(run_dir_path, agent)` (L143-L159), `_catalog_rank(item)` (L162-L165), `parse_catalog_with_source(run_dir_path, agent)` (L168-L178), `parse_catalog(run_dir_path, agent)` (L181-L188), `parse_tool_names_copilot(transcript_text)` (L191-L213)
- **`tokenopt/trace/claude.py`** (169L) — Claude Code's session transcript: tool calls, token usage, subagents, deferred tools.
  - Vars/Constants: `_CLAUDE_KEYS` L19, `CONVERSATION` L21
  - Symbols: `claude_calls(lines)` (L24-L62), `_is_prompt(ev)` (L65-L79), `claude_prompt_count(transcript_path)` (L82-L91), `claude_subagent_files(transcript_path)` (L95-L100), `claude_session_usage(transcript_path, include_subagents)` (L103-L138), `claude_tool_usage(transcript_path, include_subagents)` (L141-L151), `claude_deferred_tools(transcript_path)` (L154-L169)
- **`tokenopt/trace/codex.py`** (273L) — Codex: the `exec --json` stream, and the rollout file an interactive session leaves.
  - Vars/Constants: `_SHELL_PATCH_FILE_RE` L22, `_SHELL_GIT_APPLY_PATH_RE` L23, `_ROLLOUT_ITEM_TYPES` L89
  - Symbols: `_shell_patch_paths(command)` (L26-L35), `codex_exec_calls(lines)` (L38-L86), `_command_text(command)` (L100-L103), `rollout_item_to_exec(item)` (L106-L133), `codex_rollout_to_exec(rollout_path, out_path)` (L136-L164), `codex_capability_trace(rollout_path, out_path)` (L167-L198), `codex_prompt_count(rollout_path)` (L201-L204), `_turn_starts(rollout_path)` (L207-L215), `codex_session_meta(rollout_path)` (L219-L235), `codex_session_usage(rollout_path)` (L238-L273)
- **`tokenopt/trace/copilot.py`** (162L) — The GitHub Copilot CLI's session log: tool calls, usage, prompt-turns, MCP servers.
  - Vars/Constants: `_COPILOT_EXIT_RE` L23
  - Symbols: `copilot_event_calls(lines)` (L26-L47), `copilot_session_cwd(lines)` (L50-L61), `copilot_session_meta(path)` (L64-L71), `copilot_session_usage(path)` (L74-L103), `copilot_turns(path)` (L106-L133), `copilot_prompt_count(path)` (L136-L138), `copilot_mcp_servers(env)` (L142-L153), `mcp_server_of(tool, servers)` (L156-L162)
- **`tokenopt/trace/jsonl.py`** (25L) — Reading a JSONL log line by line, skipping what does not parse.
  - Symbols: `lines(path)` (L5-L14), `records(path)` (L17-L25)
- **`tokenopt/trace/opencode.py`** (170L) — opencode (anomalyco/opencode): a session exported as JSON.
  - Symbols: `_load(path)` (L22-L35), `_role(msg)` (L38-L39), `_text(msg)` (L42-L46), `opencode_session_info(path)` (L49-L51), `opencode_prompt_count(path)` (L54-L56), `_usage(info)` (L59-L68), `opencode_session_to_claude(path, out_path)` (L71-L122), `opencode_session_usage(path)` (L125-L145), `opencode_run_reply(stdout)` (L148-L170)
- **`tokenopt/trace/pi.py`** (160L) — Pi (earendil-works/pi): a session stored as a TREE of JSONL entries.
  - Symbols: `_pi_entries(path)` (L19-L20), `pi_session_header(path)` (L23-L28), `pi_active_branch(entries)` (L31-L42), `pi_prompt_count(path)` (L45-L48), `_pi_usage(u)` (L51-L58), `_pi_text(content)` (L61-L67), `pi_session_to_claude(path, out_path)` (L70-L113), `pi_json_reply(stdout)` (L116-L136), `pi_session_usage(path)` (L139-L160)

### Other Languages (JS/TS, Go, Rust, JVM, Swift, C/C++, Shell, SQL, etc.)

- **`plugin/antigravity/ui-src/app.ts`** [JS/TS] (371L)
  - Vars/Constants: `app` L66, `currentData` L67, `selectedCwd` L68, `selectedTranscript` L69, `autoRefresh` L70, `timer` L71, `abs` L75, `diff` L89, `res` L102, `w` L133, `h` L134, `pad` L135
  - Symbols/Components: `DashboardData` L7, `fmt` L73, `pct` L82, `ago` L87, `esc` L96, `refresh` L100, `setConfig` L117, `renderTimelineSvg` L129, `render` L186, `resetTimer` L341, `init` L360
- **`plugin/antigravity/ui-src/build.mjs`** [JS/TS] (78L)
  - Imports: `esbuild`, `node:fs`, `node:path`
  - Vars/Constants: `res` L5, `js` L14, `html` L15, `outPath` L76
- **`plugin/opencode/tokenopt.ts`** [JS/TS] (488L)
  - Imports: `@opencode-ai/plugin`, `node:child_process`, `node:fs`, `node:os`, `node:path`, `node:url`
  - Vars/Constants: `HERE` L40, `SCRIPTS` L47, `HOOK_TIMEOUT_MS` L48, `truthy` L50, `disabled` L52, `mode` L55, `kind` L66, `childEnv` L70, `out` L76, `finish` L85, `timer` L93, `stateRoot` L125
  - Symbols/Components: `launch` L60, `hook` L73, `hookSync` L110, `exportSession` L132
- **`plugin/pi/tokenopt.ts`** [JS/TS] (237L)
  - Imports: `@earendil-works/pi-coding-agent`, `node:child_process`, `node:path`, `node:url`
  - Vars/Constants: `HERE` L30, `SCRIPTS` L37, `HOOK_TIMEOUT_MS` L38, `SECTION` L39, `truthy` L41, `mode` L52, `out` L65, `timer` L78, `out` L101, `SOURCE` L117, `text` L135, `open` L145
  - Symbols/Components: `launch` L46, `run` L57, `hook` L99, `notify` L111, `carriedSection` L134, `tokenopt` L152
- **`plugin/scripts/te`** [Shell] (24L)
  - Vars/Constants: `PYTHONUTF8` L10
- **`plugin/scripts/te-hook`** [Shell] (28L)
  - Vars/Constants: `PYTHONUTF8` L13

### Configs, Schemas & Styles

- **`.claude-plugin/marketplace.json`** (14L) — Keys: `name` L2, `owner` L3, `description` L6, `plugins` L7
- **`.github/workflows/tests.yml`** (41L) — Keys: `name` L1, `on` L3, `permissions` L8, `jobs` L11
- **`package.json`** (22L) — Keys: `name` L2, `version` L3, `private` L4, `description` L5, `keywords` L6, `license` L12, `repository` L13, `pi` L14, `peerDependencies` L19
- **`plugin/.claude-plugin/plugin.json`** (21L) — Keys: `name` L2, `displayName` L3, `version` L4, `description` L5, `author` L6, `repository` L9, `license` L10, `commands` L11, `keywords` L12
- **`plugin/.codex-plugin/plugin.json`** (21L) — Keys: `name` L2, `version` L3, `description` L4, `author` L5, `repository` L8, `license` L9, `keywords` L10, `hooks` L19, `skills` L20
- **`plugin/.github/plugin/plugin.json`** (21L) — Keys: `name` L2, `version` L3, `description` L4, `author` L5, `repository` L8, `license` L9, `keywords` L10, `commands` L19, `hooks` L20
- **`plugin/antigravity/hooks.json`** (37L) — Keys: `tokenopt` L2
- **`plugin/antigravity/mcp_config.json`** (8L) — Keys: `mcpServers` L2
- **`plugin/antigravity/plugin.json`** (7L) — Keys: `name` L2, `author` L3, `repository` L6
- **`plugin/antigravity/ui-src/package.json`** (15L) — Keys: `name` L2, `version` L3, `description` L4, `main` L5, `scripts` L6, `keywords` L9, `type` L10, `dependencies` L11
- **`plugin/hooks/codex-hooks.json`** (59L) — Keys: `hooks` L2
- **`plugin/hooks/copilot-hooks.json`** (71L) — Keys: `description` L2, `hooks` L3
- **`plugin/hooks/hooks.json`** (71L) — Keys: `description` L2, `hooks` L3
- **`plugin/package.json`** (22L) — Keys: `name` L2, `version` L3, `private` L4, `description` L5, `keywords` L6, `license` L12, `repository` L13, `pi` L14, `peerDependencies` L19
- **`pyproject.toml`** (60L) — Keys: `build-system` L1, `project` L5, `project.scripts` L20, `project.optional-dependencies` L25, `tool.setuptools.packages.find` L47, `tool.pytest.ini_options` L54, `tool.setuptools.package-data` L58
- **`tokenopt/trace/claude_tool_catalog.json`** (26L) — Keys: `Agent` L2, `Bash` L3, `CronCreate` L4, `CronDelete` L5, `CronList` L6, `DesignSync` L7, `Edit` L8, `EnterWorktree` L9, `ExitWorktree` L10, `ListAgents` L11
