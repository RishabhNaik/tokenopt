---
trigger: always_on
---

# Project Graph & Fast Context Rule

1. **Read `docs/PROJECT_GRAPH.md` first** before opening large source files in this repository. Use its dependency graph and `Lstart-Lend` symbol line ranges with `read_file(Path, StartLine, EndLine)` instead of reading entire files for a 2-line reference.
2. **Keep it updated on every change**: After creating, modifying, or deleting any code or plugin files in this repository, run:
   ```bash
   python3 scripts/update_project_graph.py
   ```
   so `docs/PROJECT_GRAPH.md` reflects the latest structure, line numbers, and working-tree changes.
