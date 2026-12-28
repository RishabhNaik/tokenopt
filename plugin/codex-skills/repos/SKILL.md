---
name: "repos"
description: >
  List every repository TokenOpt keeps state for (how each was identified, its agents and sessions, the checkouts seen), or merge one repository's state into another. Use when the user asks which repositories TokenOpt tracks, why state looks split or missing, or asks to merge or migrate it.
---

# TokenOpt: repos

Run this command in the repository's root directory:

```
"${TOKENOPT_HOME:-$HOME/.tokenopt}/bin/te" --host codex --cwd "$(pwd)" repos ARGS
```

Use `list` as ARGS unless the user asked to `migrate`, or to `merge KEY [INTO]` (keys as the list shows them; INTO defaults to this repository). Never run `migrate` or `merge` unless the user asked for it. Show the output verbatim in a code block.

`migrate` and `merge` move state between repositories; that writes TokenOpt's own state under `~/.tokenopt`, outside the workspace, which the sandbox keeps read-only: run that command with `sandbox_permissions` set to `"require_escalated"` and a one-line `justification`, so that Codex asks the user to approve it. `list` reads only and needs no approval.

The command reads and writes only TokenOpt's own state (under `~/.tokenopt`);
it makes no model call, and a merge keeps the old state directory under
`~/.tokenopt/merged/`. If it reports that the launcher does not exist, the plugin has
not run in a session yet: ask the user to start a new Codex session in this repository first.
