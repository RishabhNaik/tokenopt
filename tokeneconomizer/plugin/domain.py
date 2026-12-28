"""Per-project Domain Knowledge & Personalization for tokenopt.

Stores structured domain knowledge (glossary terms, business rules/invariants,
key entities) and user personalization (project-specific preferences and style)
in `<repo_root>/.orch/domain.json` with a human-readable `.orch/DOMAIN.md` mirror.

Zero-token by default: bootstraps from existing docs/notes, captures explicit
preferences/rules from user prompts, and retrieves only the most relevant entries
within a strict character/token budget for both IDE sessions and orch workers.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

KINDS = ("preference", "rule", "glossary", "entity")

_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "when", "where",
    "what", "which", "your", "their", "about", "have", "will", "should", "must",
    "never", "always", "use", "using", "used", "make", "made", "file", "files",
    "code", "repo", "project", "task", "work", "only", "also", "then", "than",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slug(text: str, max_len: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:max_len].strip("-")) or "item"


def _tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9_]{2,}", (text or "").lower())
    return {w for w in words if w not in _STOPWORDS}


def domain_json_path(repo_root: str | Path) -> Path:
    return Path(repo_root).resolve() / ".orch" / "domain.json"


def domain_md_path(repo_root: str | Path) -> Path:
    return Path(repo_root).resolve() / ".orch" / "DOMAIN.md"


def load_domain(repo_root: str | Path) -> Dict[str, Any]:
    path = domain_json_path(repo_root)
    if not path.exists():
        return {"version": 1, "entries": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), list):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"version": 1, "entries": []}


def render_domain_md(data: Dict[str, Any]) -> str:
    entries = list(data.get("entries") or [])
    lines = [
        "# Project Domain Knowledge & Personalization",
        "",
        "Managed by `tokenopt` (`te domain ...`). Relevant entries are injected within token budgets.",
        "",
    ]
    by_kind: Dict[str, List[Dict[str, Any]]] = {k: [] for k in KINDS}
    for e in entries:
        k = e.get("kind", "rule")
        by_kind.setdefault(k, []).append(e)

    titles = {
        "preference": "Preferences & Style",
        "rule": "Domain Rules & Invariants",
        "glossary": "Glossary & Terminology",
        "entity": "Key Domain Entities",
    }
    for k in KINDS:
        items = by_kind.get(k) or []
        if not items:
            continue
        lines.append(f"## {titles[k]}")
        for e in items:
            pin = " [pinned]" if int(e.get("priority", 1)) >= 2 else ""
            tags = f" _(tags: {', '.join(e['tags'])})_" if e.get("tags") else ""
            files = f" _(files: {', '.join(e['files'])})_" if e.get("files") else ""
            lines.append(f"- **{e.get('title', e.get('id'))}** (`{e.get('id')}`){pin}: {e.get('content', '')}{tags}{files}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def save_domain(repo_root: str | Path, data: Dict[str, Any]) -> None:
    jpath = domain_json_path(repo_root)
    jpath.parent.mkdir(parents=True, exist_ok=True)
    jpath.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    domain_md_path(repo_root).write_text(render_domain_md(data), encoding="utf-8")


def add_entry(
    repo_root: str | Path,
    kind: str,
    title: str,
    content: str,
    *,
    tags: Optional[Iterable[str]] = None,
    files: Optional[Iterable[str]] = None,
    priority: int = 1,
    source: str = "manual",
) -> Tuple[Dict[str, Any], bool]:
    """Add or update a domain entry. Returns `(entry, created_new)`."""
    k = kind.strip().lower()
    if k not in KINDS:
        raise ValueError(f"Unsupported domain kind '{kind}'; choose from {', '.join(KINDS)}")
    clean_title = " ".join((title or "").split()).strip()
    clean_content = " ".join((content or "").split()).strip()
    if not clean_title or not clean_content:
        raise ValueError("Both title and content are required.")

    tag_list = sorted({t.strip().lower() for t in (tags or []) if t and t.strip()})
    file_list = sorted({f.strip() for f in (files or []) if f and f.strip()})
    entry_id = f"{k[:4]}-{_slug(clean_title)}"

    data = load_domain(repo_root)
    entries = list(data.get("entries") or [])
    for idx, existing in enumerate(entries):
        if existing.get("id") == entry_id or (
            existing.get("kind") == k
            and existing.get("title", "").lower() == clean_title.lower()
        ):
            # Never let an automated scan overwrite a manual or prompt-learned entry.
            if source == "scan" and existing.get("source") in ("manual", "prompt"):
                return existing, False
            updated = dict(existing)
            updated["title"] = clean_title
            updated["content"] = clean_content
            updated["tags"] = sorted(set(existing.get("tags") or []) | set(tag_list))
            updated["files"] = sorted(set(existing.get("files") or []) | set(file_list))
            updated["priority"] = max(int(existing.get("priority", 1)), int(priority))
            updated["source"] = source if source != "scan" else existing.get("source", source)
            updated["updated_at"] = _now_iso()
            entries[idx] = updated
            data["entries"] = entries
            save_domain(repo_root, data)
            return updated, False

    entry = {
        "id": entry_id,
        "kind": k,
        "title": clean_title,
        "content": clean_content,
        "tags": tag_list,
        "files": file_list,
        "priority": int(priority),
        "source": source,
        "created_at": _now_iso(),
    }
    entries.append(entry)
    data["entries"] = entries
    save_domain(repo_root, data)
    return entry, True


def remove_entry(repo_root: str | Path, entry_id: str) -> bool:
    data = load_domain(repo_root)
    entries = list(data.get("entries") or [])
    kept = [e for e in entries if e.get("id") != entry_id]
    if len(kept) == len(entries):
        return False
    data["entries"] = kept
    save_domain(repo_root, data)
    return True


def _extract_from_markdown(text: str, rel_path: str) -> List[Dict[str, Any]]:
    """Heuristically extract glossary terms and domain rules from markdown."""
    extracted: List[Dict[str, Any]] = []
    heading = ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#"):
            heading = line.lstrip("#").strip().lower()
            continue
        if not line.startswith(("-", "*")) and ":" not in line:
            continue

        bullet = re.sub(r"^[-*]\s+", "", line).strip()
        if not bullet or len(bullet) < 12 or len(bullet) > 260:
            continue

        # 1) Glossary-style definitions: **Term**: meaning or `Term` - meaning
        m_gloss = re.match(
            r"^(?:\*\*([^*]{2,48})\*\*|`([^`]{2,48})`)\s*(?::|-|—|–)\s+(.+)$",
            bullet,
        )
        if m_gloss and (
            "glossary" in heading
            or "terminology" in heading
            or "domain" in heading
            or "concept" in heading
            or "definition" in heading
        ):
            term = (m_gloss.group(1) or m_gloss.group(2) or "").strip()
            meaning = m_gloss.group(3).strip()
            if term and meaning:
                extracted.append({
                    "kind": "glossary",
                    "title": term,
                    "content": meaning,
                    "tags": sorted(_tokenize(term))[:4],
                    "files": [rel_path],
                    "priority": 1,
                })
            continue

        # 2) Explicit rules/invariants
        low = bullet.lower()
        rule_heading = any(
            kw in heading
            for kw in ("rule", "invariant", "constraint", "convention", "domain", "architecture", "guideline")
        )
        rule_cue = any(
            cue in low
            for cue in ("must ", "must not ", "never ", "always ", "invariant", "constraint")
        )
        if rule_heading and rule_cue:
            clean = re.sub(r"\*\*|`", "", bullet)
            title = " ".join(clean.split()[:7]).rstrip(":.,;")
            extracted.append({
                "kind": "rule",
                "title": title,
                "content": clean,
                "tags": sorted(_tokenize(clean))[:5],
                "files": [rel_path],
                "priority": 1,
            })
    return extracted


def scan_repo_domain(repo_root: str | Path) -> int:
    """Zero-token scan of docs and `.orch/notes/` to bootstrap domain knowledge.

    Returns the number of newly added entries.
    """
    root = Path(repo_root).resolve()
    candidates: List[Path] = []
    for name in ("README.md", "CLAUDE.md", "AGENTS.md", ".orch/project.md"):
        p = root / name
        if p.is_file():
            candidates.append(p)
    for sub in ("docs", ".orch/notes", ".orch/domain"):
        d = root / sub
        if d.is_dir():
            for p in sorted(d.glob("*.md"))[:15]:
                if p.is_file():
                    candidates.append(p)

    added = 0
    seen_paths = set()
    for path in candidates:
        rp = str(path.resolve())
        if rp in seen_paths:
            continue
        seen_paths.add(rp)
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(path.relative_to(root))
        for item in _extract_from_markdown(text, rel):
            _, created = add_entry(
                root,
                item["kind"],
                item["title"],
                item["content"],
                tags=item.get("tags"),
                files=item.get("files"),
                priority=item.get("priority", 1),
                source="scan",
            )
            if created:
                added += 1
    return added


_PREF_PATTERNS = [
    (re.compile(r"^\s*(?:remember(?:\s+that)?|note(?:\s+that)?|in this (?:project|repo),?)\s+(.+)$", re.I), "preference"),
    (re.compile(r"^\s*(?:always|never)\s+[^.!?\n]{8,180}", re.I), "preference"),
    (re.compile(r"^\s*(?:domain\s+rule|invariant|business\s+rule)\s*:\s*(.+)$", re.I), "rule"),
    (re.compile(r"^\s*glossary\s*:\s*([^:=\n]{2,48})\s*(?::|=|means)\s*(.+)$", re.I), "glossary"),
]


def learn_from_prompt(repo_root: str | Path, prompt_text: str) -> List[Dict[str, Any]]:
    """Capture explicit project preferences, domain rules, or glossary terms from a prompt."""
    if not prompt_text or len(prompt_text) > 2000:
        return []
    learned: List[Dict[str, Any]] = []
    for raw_line in prompt_text.splitlines():
        line = raw_line.strip()
        if len(line) < 12 or len(line) > 220:
            continue
        for pat, kind in _PREF_PATTERNS:
            m = pat.match(line)
            if not m:
                continue
            if kind == "glossary":
                title = m.group(1).strip()
                content = m.group(2).strip()
            else:
                content = (m.group(1) if m.lastindex else m.group(0)).strip()
                title = " ".join(content.split()[:7]).rstrip(":.,;")
            if len(content) < 10:
                continue
            entry, created = add_entry(
                repo_root,
                kind,
                title,
                content,
                tags=sorted(_tokenize(content))[:5],
                priority=2,
                source="prompt",
            )
            if created:
                learned.append(entry)
            break
    return learned


def _file_matches(entry_files: Sequence[str], target_files: Sequence[str]) -> int:
    if not entry_files or not target_files:
        return 0
    hits = 0
    norm_targets = [t.strip().lstrip("./").rstrip("/") for t in target_files if t and t.strip()]
    for ef in entry_files:
        ef_clean = ef.strip().lstrip("./").rstrip("/")
        if not ef_clean:
            continue
        for tf in norm_targets:
            if ef_clean == tf or tf.startswith(ef_clean + "/") or ef_clean.startswith(tf + "/"):
                hits += 1
            elif ef_clean.startswith("*.") and tf.endswith(ef_clean[1:]):
                hits += 1
    return hits


def query_domain(
    repo_root: str | Path,
    query_text: str = "",
    *,
    target_files: Optional[Sequence[str]] = None,
    exclude_ids: Optional[Iterable[str]] = None,
    limit: int = 8,
) -> List[Tuple[int, Dict[str, Any]]]:
    """Rank domain entries by relevance to `query_text` and `target_files`."""
    data = load_domain(repo_root)
    entries = list(data.get("entries") or [])
    excluded = set(exclude_ids or ())
    q_tokens = _tokenize(query_text)
    t_files = list(target_files or ())

    scored: List[Tuple[int, Dict[str, Any]]] = []
    for e in entries:
        if e.get("id") in excluded:
            continue
        score = 3 if int(e.get("priority", 1)) >= 2 else 0
        score += 5 * _file_matches(e.get("files") or (), t_files)
        if q_tokens:
            tags = {t.lower() for t in (e.get("tags") or ())}
            title_toks = _tokenize(e.get("title", ""))
            content_toks = _tokenize(e.get("content", ""))
            score += 3 * len(q_tokens & tags)
            score += 2 * len(q_tokens & title_toks)
            score += len(q_tokens & content_toks)
        if score > 0 or not q_tokens:
            scored.append((score, e))

    scored.sort(key=lambda item: (-item[0], -int(item[1].get("priority", 1)), item[1].get("id", "")))
    return scored[:limit]


def _format_capped_entries(
    ranked: Sequence[Tuple[int, Dict[str, Any]]],
    header: str,
    max_chars: int,
) -> Tuple[str, List[str]]:
    if not ranked or max_chars <= 0:
        return "", []
    lines = [header]
    total = len(header) + 1
    used_ids: List[str] = []
    for _, e in ranked:
        line = f"- [{e.get('kind', 'rule')}] **{e.get('title', '')}**: {e.get('content', '')}"
        if total + len(line) + 1 > max_chars:
            break
        lines.append(line)
        total += len(line) + 1
        if e.get("id"):
            used_ids.append(str(e["id"]))
    if not used_ids:
        return "", []
    return "\n".join(lines), used_ids


def build_session_domain_context(repo_root: str | Path, max_chars: int = 1200) -> Tuple[str, List[str]]:
    """Compact SessionStart block: pinned preferences/rules + glossary index."""
    data = load_domain(repo_root)
    entries = list(data.get("entries") or [])
    if not entries:
        return "", []

    pinned = [
        (int(e.get("priority", 1)), e)
        for e in entries
        if int(e.get("priority", 1)) >= 2 or e.get("kind") == "preference"
    ]
    pinned.sort(key=lambda item: (-item[0], item[1].get("id", "")))
    block, used_ids = _format_capped_entries(
        pinned,
        "### Domain Preferences & Key Rules (`.orch/DOMAIN.md`)",
        max_chars=max(200, max_chars - 240),
    )

    terms = [e.get("title", "") for e in entries if e.get("kind") in ("glossary", "entity") and e.get("title")]
    if terms:
        index_line = f"- Glossary/Entities indexed ({len(terms)}): {', '.join(terms[:12])}"
        if len(block) + len(index_line) + 2 <= max_chars:
            block = (block + "\n" + index_line).strip() if block else (
                "### Domain Knowledge Index (`.orch/DOMAIN.md`)\n" + index_line
            )
    return block, used_ids


def build_prompt_domain_context(
    repo_root: str | Path,
    query_text: str,
    *,
    target_files: Optional[Sequence[str]] = None,
    exclude_ids: Optional[Iterable[str]] = None,
    max_chars: int = 1000,
) -> Tuple[str, List[str]]:
    """Task/prompt-specific domain entries, strictly capped by `max_chars`."""
    ranked = query_domain(
        repo_root,
        query_text,
        target_files=target_files,
        exclude_ids=exclude_ids,
        limit=8,
    )
    # Only inject entries that actually matched the prompt or target files.
    relevant = [(sc, e) for sc, e in ranked if sc >= 2]
    return _format_capped_entries(
        relevant,
        "### Relevant Domain Knowledge & Preferences",
        max_chars=max_chars,
    )
