#!/usr/bin/env python3
"""Generate docs/PROJECT_GRAPH.md: git-aware, multi-language project tracker, dependency graph, and symbol index.

Standard-library only. Supports Python (full AST) plus a generalized table-driven parser for
JS/TS/React/Vue/Svelte, Go, Rust, Java/Kotlin/C#/Scala, Swift, C/C++, Ruby, PHP, Shell, SQL,
and config/markup files (JSON, YAML, TOML, HTML, CSS).

Usage:
  python3 scripts/update_project_graph.py [--root /path/to/repo] [--out docs/PROJECT_GRAPH.md]
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIP_PREFIXES = (".git/", "docs/assets/", "experiments/workloads/")
SKIP_CONTAINS = ("/__pycache__/", "/node_modules/", "/.venv/", "/venv/", "/dist/", "/build/", "/target/")
MAX_BYTES = 512 * 1024

# Table-driven language specs: ext -> (language_label, import_re, symbol_re, var_re)
_JS_SPEC = (
    "JS/TS",
    re.compile(r"""^\s*import\s+.*?\s+from\s+['"]([^'"]+)['"]|^\s*(?:const|let|var)\s+.*?require\(['"]([^'"]+)['"]\)"""),
    re.compile(r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function\*?\s+|class\s+|interface\s+|type\s+|enum\s+)([A-Za-z0-9_]+)"),
    re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z0-9_]+)\s*(?::[^=]+)?="),
)
_GO_SPEC = (
    "Go",
    re.compile(r'^\s*(?:import\s+)?"([^"]+)"'),
    re.compile(r"^\s*(?:func\s+(?:\([^)]+\)\s+)?|type\s+)([A-Za-z0-9_]+)"),
    re.compile(r"^\s*(?:const|var)\s+([A-Za-z0-9_]+)\b"),
)
_RUST_SPEC = (
    "Rust",
    re.compile(r"^\s*(?:pub\s+)?(?:use|mod)\s+([A-Za-z0-9_:]+)"),
    re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait|impl(?:<[^>]+>)?)\s+([A-Za-z0-9_]+)"),
    re.compile(r"^\s*(?:pub\s+)?(?:const|static)\s+([A-Za-z0-9_]+)"),
)
_JVM_CS_SPEC = (
    "JVM/C#",
    re.compile(r"^\s*(?:import|using)\s+([A-Za-z0-9_.]+)"),
    re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|abstract|override|async|open|data|sealed)\s+)*(?:class|interface|enum|struct|record|object|fun|def|void|[A-Za-z0-9_<>\[\]]+)\s+([A-Za-z0-9_]+)\s*(?:\(|<|\{|extends|implements|:)"),
    re.compile(r"^\s*(?:(?:public|private|protected|internal|static|final|readonly|const|val|var)\s+)+([A-Za-z0-9_]+)\s*(?::[^=]+)?="),
)
_SWIFT_SPEC = (
    "Swift",
    re.compile(r"^\s*import\s+([A-Za-z0-9_.]+)"),
    re.compile(r"^\s*(?:(?:public|private|internal|open|fileprivate|static|final)\s+)*(?:class|struct|enum|protocol|extension|func)\s+([A-Za-z0-9_]+)"),
    re.compile(r"^\s*(?:(?:public|private|internal|static)\s+)*(?:let|var)\s+([A-Za-z0-9_]+)"),
)
_C_CPP_SPEC = (
    "C/C++",
    re.compile(r'^\s*#include\s+[<"]([^>"]+)[>"]'),
    re.compile(r"^\s*(?:template\s*<[^>]+>\s*)?(?:class|struct|enum|namespace)\s+([A-Za-z0-9_]+)|^[A-Za-z_][A-Za-z0-9_:*&\s]+\s+([A-Za-z0-9_]+)\s*\([^;]*\)\s*(?:const\s*)?\{"),
    re.compile(r"^\s*#define\s+([A-Za-z0-9_]+)"),
)
_RUBY_SPEC = (
    "Ruby",
    re.compile(r"""^\s*require(?:_relative)?\s+['"]([^'"]+)['"]"""),
    re.compile(r"^\s*(?:class|module|def)\s+([A-Za-z0-9_:?!]+)"),
    re.compile(r"^\s*([A-Z][A-Za-z0-9_]*)\s*="),
)
_PHP_SPEC = (
    "PHP",
    re.compile(r"^\s*use\s+([A-Za-z0-9_\\]+)"),
    re.compile(r"^\s*(?:(?:abstract|final|public|protected|private|static)\s+)*(?:class|interface|trait|function)\s+([A-Za-z0-9_]+)"),
    re.compile(r"^\s*(?:const|define\()\s*['\"]?([A-Za-z0-9_]+)"),
)
_SHELL_SPEC = (
    "Shell",
    re.compile(r"^\s*(?:source|\.)\s+([^\s;#]+)"),
    re.compile(r"^\s*(?:function\s+([A-Za-z0-9_:-]+)|([A-Za-z0-9_:-]+)\s*\(\)\s*\{)"),
    re.compile(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*="),
)
_SQL_SPEC = (
    "SQL",
    None,
    re.compile(r"^\s*CREATE\s+(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW|MATERIALIZED\s+VIEW|FUNCTION|PROCEDURE|INDEX|TRIGGER)\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z0-9_.\"`]+)", re.IGNORECASE),
    None,
)

LANGUAGE_SPECS = {
    ".js": _JS_SPEC, ".jsx": _JS_SPEC, ".ts": _JS_SPEC, ".tsx": _JS_SPEC,
    ".mjs": _JS_SPEC, ".cjs": _JS_SPEC, ".vue": _JS_SPEC, ".svelte": _JS_SPEC,
    ".go": _GO_SPEC,
    ".rs": _RUST_SPEC,
    ".java": _JVM_CS_SPEC, ".kt": _JVM_CS_SPEC, ".kts": _JVM_CS_SPEC,
    ".cs": _JVM_CS_SPEC, ".scala": _JVM_CS_SPEC,
    ".swift": _SWIFT_SPEC,
    ".c": _C_CPP_SPEC, ".h": _C_CPP_SPEC, ".cpp": _C_CPP_SPEC,
    ".hpp": _C_CPP_SPEC, ".cc": _C_CPP_SPEC,
    ".rb": _RUBY_SPEC,
    ".php": _PHP_SPEC,
    ".sh": _SHELL_SPEC, ".bash": _SHELL_SPEC, ".zsh": _SHELL_SPEC,
    ".sql": _SQL_SPEC,
}
CONFIG_EXTS = (".json", ".yaml", ".yml", ".toml", ".css", ".scss", ".html")


def _git(root: str, *args: str) -> str:
    try:
        res = subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, timeout=5
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _discover_files(root: str) -> tuple[list[str], list[str], list[str]]:
    """Use `git ls-files` (respects .gitignore), falling back to os.walk outside git repos."""
    raw = _git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    if raw:
        candidates = sorted(f for f in raw.split("\0") if f)
    else:
        candidates = []
        for dp, dns, fns in os.walk(root):
            dns[:] = sorted(d for d in dns if d not in {".git", "__pycache__", "node_modules", ".venv", "venv"})
            for fn in sorted(fns):
                candidates.append(os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, "/"))

    py_files: list[str] = []
    other_code: list[str] = []
    config_files: list[str] = []
    for rel in candidates:
        norm = "/" + rel
        if rel.startswith(SKIP_PREFIXES) or any(s in norm for s in SKIP_CONTAINS):
            continue
        full = os.path.join(root, rel)
        try:
            if not os.path.isfile(full) or os.path.getsize(full) > MAX_BYTES:
                continue
        except OSError:
            continue
        ext = os.path.splitext(rel)[1].lower()
        if ext == ".py":
            py_files.append(rel)
        elif ext in LANGUAGE_SPECS or os.path.basename(rel) in {"te", "te-hook"}:
            other_code.append(rel)
        elif ext in CONFIG_EXTS and "/skills/" not in rel and "package-lock.json" not in rel:
            config_files.append(rel)
    return py_files, other_code, config_files


def _git_hotspots(root: str, limit_commits: int = 30, top_n: int = 10) -> list[tuple[str, int]]:
    raw = _git(root, "log", f"-n{limit_commits}", "--name-only", "--pretty=format:")
    counts: Counter[str] = Counter()
    for line in raw.splitlines():
        f = line.strip()
        if f and (f.endswith(".py") or os.path.splitext(f)[1].lower() in LANGUAGE_SPECS):
            counts[f] += 1
    return counts.most_common(top_n)


def _module_name(rel_path: str) -> str:
    no_ext = rel_path[:-3] if rel_path.endswith(".py") else rel_path
    parts = no_ext.split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _resolve_py_import(current_mod: str, module: str | None, level: int, top_pkgs: set[str]) -> str | None:
    if level > 0:
        pkg_parts = current_mod.split(".")[:-level] if level <= len(current_mod.split(".")) else []
        target = ".".join(pkg_parts + ([module] if module else []))
    else:
        target = module or ""
    if target and target.split(".")[0] in top_pkgs:
        return target
    return None


def _analyze_python(root: str, rel_path: str, known_mods: set[str], top_pkgs: set[str]) -> dict:
    full = os.path.join(root, rel_path)
    with open(full, encoding="utf-8", errors="replace") as fh:
        src = fh.read()
    lines = src.splitlines()
    mod_name = _module_name(rel_path)

    info = {
        "path": rel_path, "module": mod_name, "lines": len(lines), "doc": "",
        "imports": set(), "vars": [], "symbols": [],
    }
    try:
        tree = ast.parse(src, filename=rel_path)
    except SyntaxError as exc:
        info["doc"] = f"SyntaxError: {exc.msg} (line {exc.lineno})"
        return info

    doc = ast.get_docstring(tree)
    if doc:
        info["doc"] = doc.splitlines()[0].strip()[:120]

    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in top_pkgs:
                    info["imports"].add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            resolved = _resolve_py_import(mod_name, node.module, node.level, top_pkgs)
            if resolved:
                matched = False
                for alias in node.names:
                    cand = f"{resolved}.{alias.name}"
                    if cand in known_mods:
                        info["imports"].add(cand)
                        matched = True
                if not matched or resolved in known_mods:
                    info["imports"].add(resolved)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("__"):
                    info["vars"].append((t.id, node.lineno))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if not node.target.id.startswith("__"):
                info["vars"].append((node.target.id, node.lineno))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [a.arg for a in node.args.args]
            sig = f"({', '.join(args[:5])}{', ...' if len(args) > 5 else ''})"
            info["symbols"].append(("fn", f"{node.name}{sig}", node.lineno, node.end_lineno or node.lineno))
        elif isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases] if hasattr(ast, "unparse") else []
            base_str = f"({', '.join(bases)})" if bases else ""
            methods = [
                f"{m.name}@{m.lineno}-{m.end_lineno or m.lineno}"
                for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            m_summary = f" [{', '.join(methods[:6])}{', ...' if len(methods) > 6 else ''}]" if methods else ""
            info["symbols"].append(("cls", f"{node.name}{base_str}{m_summary}", node.lineno, node.end_lineno or node.lineno))
    return info


def _analyze_generic(root: str, rel_path: str) -> dict:
    full = os.path.join(root, rel_path)
    with open(full, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    ext = os.path.splitext(rel_path)[1].lower()
    spec = LANGUAGE_SPECS.get(ext)
    if not spec and lines and lines[0].startswith("#!") and ("sh" in lines[0] or "bash" in lines[0]):
        spec = _SHELL_SPEC
    lang, imp_re, sym_re, var_re = spec or ("Code", None, None, None)

    imports, syms, vars_list = [], [], []
    for idx, line in enumerate(lines, 1):
        if imp_re and (m := imp_re.match(line)):
            val = next((g for g in m.groups() if g), None)
            if val and val not in imports:
                imports.append(val)
        elif sym_re and (m := sym_re.match(line)):
            val = next((g for g in m.groups() if g), None)
            if val:
                syms.append(f"`{val}` L{idx}")
        elif var_re and (m := var_re.match(line)):
            val = next((g for g in m.groups() if g), None)
            if val:
                vars_list.append(f"`{val}` L{idx}")

    return {"path": rel_path, "lang": lang, "lines": len(lines), "imports": imports, "symbols": syms, "vars": vars_list}


def _analyze_config(root: str, rel_path: str) -> dict:
    full = os.path.join(root, rel_path)
    with open(full, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    ext = os.path.splitext(rel_path)[1].lower()
    keys: list[str] = []
    if ext == ".toml":
        keys = [f"`{m.group(1)}` L{i}" for i, l in enumerate(lines, 1) if (m := re.match(r"^\s*\[([^\]]+)\]", l))]
    elif ext in (".yaml", ".yml"):
        keys = [f"`{m.group(1)}` L{i}" for i, l in enumerate(lines, 1) if (m := re.match(r"^([A-Za-z0-9_-]+)\s*:", l))]
    elif ext in (".css", ".scss"):
        keys = [f"`{m.group(1)}` L{i}" for i, l in enumerate(lines, 1) if (m := re.match(r"^\s*(--[A-Za-z0-9_-]+|[.#][A-Za-z0-9_-]+)\s*[:{]", l))]
    elif ext == ".json":
        keys = [f"`{m.group(1)}` L{i}" for i, l in enumerate(lines, 1) if (m := re.match(r'^\s{1,2}"([^"]+)"\s*:', l))]
    return {"path": rel_path, "lines": len(lines), "keys": keys}


def _build_mermaid(analyses: list[dict]) -> list[str]:
    pkg_edges: set[tuple[str, str]] = set()

    def _pkg(mod: str) -> str:
        parts = mod.split(".")
        return f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else parts[0]

    for a in analyses:
        src_pkg = _pkg(a["module"])
        for imp in a["imports"]:
            dst_pkg = _pkg(imp)
            if src_pkg != dst_pkg:
                pkg_edges.add((src_pkg, dst_pkg))
    if not pkg_edges:
        return []
    lines = ["```mermaid", "flowchart LR"]
    for s, d in sorted(pkg_edges):
        sid = re.sub(r"[^A-Za-z0-9_]", "_", s)
        did = re.sub(r"[^A-Za-z0-9_]", "_", d)
        lines.append(f'  {sid}["{s}"] --> {did}["{d}"]')
    lines.append("```")
    return lines


def generate(root: str, out_rel: str) -> str:
    py_files, other_code, config_files = _discover_files(root)
    py_files = [f for f in py_files if not f.startswith("experiments/")]
    other_code = [f for f in other_code if not f.startswith("experiments/")]

    known_mods = {_module_name(p) for p in py_files}
    top_pkgs = {m.split(".")[0] for m in known_mods if m}
    analyses = [_analyze_python(root, p, known_mods, top_pkgs) for p in py_files]

    imported_by: dict[str, set[str]] = defaultdict(set)
    for a in analyses:
        for imp in a["imports"]:
            imported_by[imp].add(a["module"])

    branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD") or "unknown"
    head = _git(root, "rev-parse", "--short", "HEAD") or "unknown"
    status_lines = [l for l in _git(root, "status", "-s").splitlines() if not l.endswith(out_rel)]
    diff_stat = _git(root, "diff", "--stat")
    recent_commits = _git(root, "log", "-n", "5", "--oneline").splitlines()
    hotspots = _git_hotspots(root)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    repo_name = os.path.basename(os.path.abspath(root))

    out: list[str] = [
        f"# {repo_name} — Project Graph & Fast Context Index",
        "",
        "> **Auto-generated** by `scripts/update_project_graph.py` (do not edit manually).",
        f"> **Updated:** {now} | **Branch:** `{branch}` (`{head}`)",
        "> **How to use:** Read this file *first* to locate modules, components, variables, dependencies, and exact `Lstart-Lend` line ranges before opening source files.",
        "",
        "## 1. Git Change Tracker & Hotspots",
        "",
        f"- **Working tree changes ({len(status_lines)}):**",
    ]
    if status_lines:
        for s in status_lines[:25]:
            out.append(f"  - `{s.strip()}`")
        if len(status_lines) > 25:
            out.append(f"  - ...and {len(status_lines) - 25} more")
    else:
        out.append("  - Clean working tree")

    if diff_stat:
        out.extend(["- **Uncommitted diff summary:**", "```text", diff_stat, "```"])
    if hotspots:
        out.append(f"- **Recent hotspots (last 30 commits):** {', '.join(f'`{f}` ({n}x)' for f, n in hotspots)}")
    if recent_commits:
        out.append("- **Recent commits:**")
        out.extend(f"  - `{c}`" for c in recent_commits)

    mermaid = _build_mermaid(analyses)
    if mermaid or analyses:
        out.extend(["", "## 2. Package & Module Dependency Graph", "", *mermaid, ""])
        for a in analyses:
            imps = sorted(a["imports"])
            rev = sorted(imported_by.get(a["module"], set()))
            if imps or rev:
                out.append(
                    f"- **`{a['module']}`** ({a['lines']}L)"
                    + (f" → imports: {', '.join(f'`{x}`' for x in imps)}" if imps else "")
                    + (f" | used by: {', '.join(f'`{x}`' for x in rev)}" if rev else "")
                )

    out.extend([
        "",
        "## 3. Code Map: Components, Variables & Line Ranges",
        "",
        "Jump directly with `read_file(Path, StartLine, EndLine)` using the line ranges below.",
        "",
    ])

    current_group = ""
    for a in analyses:
        group = "/".join(a["path"].split("/")[:2]) if "/" in a["path"] else a["path"]
        if group != current_group:
            current_group = group
            out.extend([f"### `{current_group}` (Python)", ""])
        doc_part = f" — {a['doc']}" if a["doc"] else ""
        out.append(f"- **`{a['path']}`** ({a['lines']}L){doc_part}")
        if a["vars"]:
            var_strs = [f"`{name}` L{ln}" for name, ln in a["vars"][:15]]
            extra = f" (+{len(a['vars']) - 15} more)" if len(a["vars"]) > 15 else ""
            out.append(f"  - Vars/Constants: {', '.join(var_strs)}{extra}")
        if a["symbols"]:
            sym_strs = [f"`{name}` (L{s}-L{e})" for _k, name, s, e in a["symbols"]]
            out.append(f"  - Symbols: {', '.join(sym_strs)}")

    if other_code:
        out.extend(["", "### Other Languages (JS/TS, Go, Rust, JVM, Swift, C/C++, Shell, SQL, etc.)", ""])
        for rel in other_code:
            info = _analyze_generic(root, rel)
            out.append(f"- **`{rel}`** [{info['lang']}] ({info['lines']}L)")
            if info["imports"]:
                out.append(f"  - Imports: {', '.join(f'`{i}`' for i in info['imports'][:10])}")
            if info["vars"]:
                out.append(f"  - Vars/Constants: {', '.join(info['vars'][:12])}")
            if info["symbols"]:
                out.append(f"  - Symbols/Components: {', '.join(info['symbols'][:15])}")

    if config_files:
        out.extend(["", "### Configs, Schemas & Styles", ""])
        for rel in config_files:
            info = _analyze_config(root, rel)
            keys_part = f" — Keys: {', '.join(info['keys'][:10])}" if info["keys"] else ""
            out.append(f"- **`{rel}`** ({info['lines']}L){keys_part}")

    out.append("")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a git-aware multi-language PROJECT_GRAPH.md")
    parser.add_argument("--root", default=DEFAULT_ROOT, help="Repository root directory")
    parser.add_argument("--out", default=os.path.join("docs", "PROJECT_GRAPH.md"), help="Output path relative to --root")
    args = parser.parse_args()
    root = os.path.abspath(args.root)
    out_path = os.path.join(root, args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    content = generate(root, args.out)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"Updated {args.out} ({len(content.splitlines())} lines)")


if __name__ == "__main__":
    main()
