---
name: token-economizer-settings
description: View or change TokenOpt settings (context warning limits, loop guard, learned facts, repo map, shadow mode, model) for Antigravity.
---

Run `~/.tokenopt/bin/te --host antigravity config` (or pass `set <key>=<value>`, e.g. `set context_warn_tokens=100000` or `set context_spike_tokens=20000`, when the user specifies a setting) using `run_command` in the current workspace and report the result.
