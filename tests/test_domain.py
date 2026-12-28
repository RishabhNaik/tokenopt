"""Tests for per-project Domain Knowledge & Personalization (`domain.py`)."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import orch
from tokenopt.plugin import cli, domain, hook


class DomainKnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.state_home = self.root / "_te_home"
        self.env_patch = mock.patch.dict(os.environ, {"TOKENOPT_HOME": str(self.state_home)})
        self.env_patch.start()
        orch.init_orch(self.root)

    def tearDown(self):
        self.env_patch.stop()
        self.tmp.cleanup()

    def test_scan_and_manual_protection(self):
        (self.root / "README.md").write_text(
            "# App\n\n## Glossary\n"
            "- **LedgerEntry**: Immutable double-entry accounting record.\n\n"
            "## Domain Rules\n"
            "- Wallet balance must never go negative after settlement.\n",
            encoding="utf-8",
        )
        added = domain.scan_repo_domain(self.root)
        self.assertGreaterEqual(added, 2)
        self.assertTrue((self.root / ".orch" / "DOMAIN.md").exists())

        # Manual entry should not be overwritten by a subsequent scan.
        entry, created = domain.add_entry(
            self.root, "glossary", "LedgerEntry", "Custom manual definition.", source="manual"
        )
        self.assertFalse(created)
        self.assertEqual(entry["content"], "Custom manual definition.")
        domain.scan_repo_domain(self.root)
        loaded = domain.load_domain(self.root)
        found = [e for e in loaded["entries"] if e["id"] == entry["id"]][0]
        self.assertEqual(found["content"], "Custom manual definition.")

    def test_learn_from_prompt_and_ranked_budgeted_retrieval(self):
        learned = domain.learn_from_prompt(
            self.root,
            "In this project, always use Decimal for currency amounts.\n"
            "Domain rule: Invoices are immutable once finalized.\n"
            "Glossary: SKU = Stock Keeping Unit identifier",
        )
        self.assertEqual(len(learned), 3)

        domain.add_entry(
            self.root,
            "rule",
            "Auth token TTL",
            "Access tokens expire in 15 minutes.",
            tags=["auth", "jwt"],
            files=["src/auth/"],
        )

        # Querying about invoices should rank invoice/currency above unrelated auth rule.
        block, ids = domain.build_prompt_domain_context(
            self.root,
            "Update invoice total calculation with Decimal",
            max_chars=450,
        )
        self.assertIn("Invoices are immutable", block)
        self.assertLessEqual(len(block), 450)
        self.assertTrue(ids)

        # Excluding already-injected IDs prevents duplicate injection in the same session.
        block2, ids2 = domain.build_prompt_domain_context(
            self.root,
            "Update invoice total calculation with Decimal",
            exclude_ids=ids,
            max_chars=450,
        )
        self.assertEqual(set(ids) & set(ids2), set())

    def test_orch_build_prompt_includes_domain_section_and_parts(self):
        domain.add_entry(
            self.root,
            "rule",
            "Double-entry invariant",
            "Every debit must have a matching credit.",
            tags=["ledger", "billing"],
            files=["src/billing/"],
            priority=2,
        )
        task = {
            "id": "01-ledger",
            "title": "Add ledger posting",
            "model": "low",
            "depends_on": [],
            "files": ["src/billing/ledger.py"],
            "notes": [],
            "routine": "",
            "body": "Implement posting with invariant checks.",
            "handoff": "",
        }
        cfg = orch.load_config(self.root)
        _, full, parts = orch.build_prompt(self.root, task, cfg)
        self.assertIn("## Domain Knowledge & Preferences", full)
        self.assertIn("Every debit must have a matching credit.", full)
        self.assertGreater(parts.get("domain", 0), 0)

    def test_cli_domain_lifecycle(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main([
                "--host", "antigravity", "--cwd", str(self.root),
                "domain", "add",
                "--kind", "preference",
                "--title", "Test runner",
                "--content", "Always use python3 -m unittest.",
                "--tags", "tests,python",
                "--pin",
            ])
        self.assertEqual(rc, 0)
        self.assertIn("Added pref-test-runner", buf.getvalue())

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["--host", "antigravity", "--cwd", str(self.root), "domain", "query", "run tests"])
        self.assertEqual(rc, 0)
        self.assertIn("python3 -m unittest", buf.getvalue())

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["--host", "antigravity", "--cwd", str(self.root), "domain", "remove", "pref-test-runner"])
        self.assertEqual(rc, 0)
        self.assertIn("Removed pref-test-runner", buf.getvalue())

    def test_hooks_session_start_and_user_prompt_harness_domain(self):
        (self.root / "README.md").write_text(
            "# Demo\n\n## Glossary\n- **Widget**: Core UI building block.\n",
            encoding="utf-8",
        )
        out_start = hook.run({
            "hookEventName": "SessionStart",
            "conversationId": "s-dom-1",
            "workspacePaths": [str(self.root)],
            "cwd": str(self.root),
            "source": "startup",
        }, os.environ, host_hint="antigravity")
        self.assertIn("Domain Knowledge Index", json.dumps(out_start))

        out_prompt = hook.run({
            "hookEventName": "UserPromptSubmit",
            "conversationId": "s-dom-1",
            "workspacePaths": [str(self.root)],
            "cwd": str(self.root),
            "prompt": "In this project, always keep Widget components stateless.",
        }, os.environ, host_hint="antigravity")
        self.assertIn("tokenopt saved preference", json.dumps(out_prompt))

    def test_multi_agent_orch_presets_and_cross_host_domain(self):
        # Any coding agent can configure orch.py workers via --agent
        for agent, expected_bin in (
            ("claude", "claude"),
            ("codex", "codex"),
            ("cursor", "cursor-agent"),
            ("grok", "grok"),
            ("copilot", "copilot"),
            ("pi", "pi"),
            ("opencode", "opencode"),
            ("antigravity", "agy"),
        ):
            rc = orch.main(["--root", str(self.root), "init", "--agent", agent])
            self.assertEqual(rc, 0)
            cfg = orch.load_config(self.root)
            self.assertEqual(cfg["worker_cmd"][0], expected_bin)

        # Domain knowledge also injects on Claude Code, Cursor, and Grok Build
        domain.add_entry(
            self.root, "preference", "Style", "Use dataclasses everywhere.", priority=2
        )
        out_claude = hook.run({
            "hook_event_name": "SessionStart",
            "session_id": "claude-dom-1",
            "cwd": str(self.root),
            "source": "startup",
        }, os.environ, host_hint="claude")
        self.assertIn("Use dataclasses everywhere.", json.dumps(out_claude))

        out_cursor = hook.run({
            "hook_event_name": "sessionStart",
            "conversation_id": "cursor-dom-1",
            "workspace_roots": [str(self.root)],
            "cursor_version": "0.50",
        }, os.environ)
        self.assertIn("Use dataclasses everywhere.", json.dumps(out_cursor))

        out_grok = hook.run({
            "hook_event_name": "SessionStart",
            "session_id": "grok-dom-1",
            "cwd": str(self.root),
            "source": "startup",
        }, os.environ, host_hint="grok")
        self.assertIn("Use dataclasses everywhere.", json.dumps(out_grok))


if __name__ == "__main__":
    unittest.main()
