---
name: "microskills"
description: >
  Show the repository facts (micro-skills) TokenOpt learned and injects at the start of each session here, and the ones still forming. Use when the user asks what TokenOpt learned or injects, or about its facts or micro-skills.
---

# TokenOpt: microskills

Run this command in the repository's root directory:

```
"${TOKENOPT_HOME:-$HOME/.tokenopt}/bin/te" --host codex --cwd "$(pwd)" microskills
```

Show the output verbatim in a code block, with no commentary.

The command reads and writes only TokenOpt's own state (under `~/.tokenopt`); it
makes no model call. If it reports that the launcher does not exist, the plugin has not run in a session yet:
ask the user to start a new Codex session in this repository first.
