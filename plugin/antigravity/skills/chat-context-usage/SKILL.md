---
name: chat-context-usage
description: See how much context a chat is using, where token spikes or cache misses happened, and whether compaction occurred.
---

Run `~/.tokeneconomizer/bin/te --host antigravity context` (pass `--steps` for every step, or `--transcript <path>` for a specific `transcript.jsonl`) using `run_command` in the current workspace and explain to the user where context grew, where cache hits/misses happened, and whether compaction occurred.
