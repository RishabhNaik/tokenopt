import json
import os
import re
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import orch


FAKE_WORKER_PY = r'''
import os, re, sys, time
from pathlib import Path

prompt_file = sys.argv[1]
task_id = sys.argv[2]
text = Path(prompt_file).read_text(encoding="utf-8")

m = re.search(r"Write your final report to `([^`]+)`", text)
outbox = Path(m.group(1))
log_dir = outbox.parent.parent / "logs"
marker_dir = outbox.parent.parent / "_test_markers"
marker_dir.mkdir(exist_ok=True)
(marker_dir / f"{task_id}-{int(time.time()*1000)}.start").write_text(str(time.time()))

# Track attempt count per task
cnt_file = marker_dir / f"{task_id}.count"
cnt = int(cnt_file.read_text()) + 1 if cnt_file.exists() else 1
cnt_file.write_text(str(cnt))

# Sleep briefly so parallel scheduling can be observed
time.sleep(0.15)

if task_id == "02" and cnt == 1:
    outbox.write_text(
        "STATUS: partial\n"
        "SUMMARY: half done\n"
        "FILES: b.txt\n"
        "NOTES: none needed\n"
        "COMMANDS: echo step1\n"
        "NEXT: finish second half\n",
        encoding="utf-8",
    )
    print("usage: prompt=1200 output=300")
    sys.exit(0)

if task_id == "03" and cnt == 1:
    print("usage: prompt=1200 output=300")
    sys.exit(3)

if task_id in ("02", "03") and cnt == 2:
    assert "Handoff Note" in text, f"Expected handoff note in {task_id} attempt 2"

if task_id == "06-stale":
    # Modify covered file
    covered = Path("src/auth.py")
    covered.parent.mkdir(parents=True, exist_ok=True)
    covered.write_text("# changed v2\n", encoding="utf-8")
    if cnt == 1:
        # First attempt forgets to list/update note
        outbox.write_text(
            "STATUS: done\n"
            "SUMMARY: updated auth\n"
            "FILES: src/auth.py\n"
            "NOTES:\n"
            "COMMANDS: pytest\n",
            encoding="utf-8",
        )
        print("usage: prompt=1200 output=300")
        sys.exit(0)
    else:
        assert "covered notes not updated" in text
        note = Path(".orch/notes/auth.md")
        note.write_text("---\nsummary: auth\ncovers: src/auth.py\nverified: old\n---\nUpdated!\n", encoding="utf-8")
        outbox.write_text(
            "STATUS: done\n"
            "SUMMARY: updated auth and note\n"
            "FILES: src/auth.py\n"
            "NOTES: auth.md\n"
            "COMMANDS: pytest\n",
            encoding="utf-8",
        )
        print("usage: prompt=1200 output=300")
        sys.exit(0)

outbox.write_text(
    f"STATUS: done\n"
    f"SUMMARY: finished {task_id}\n"
    f"FILES: file_{task_id}.txt\n"
    f"NOTES: none needed\n"
    f"COMMANDS: python3 -c \"print('ok')\"\n",
    encoding="utf-8",
)
print("usage: prompt=1200 output=300")
'''


class OrchAcceptanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        orch.init_orch(self.root)
        self.worker_script = self.root / "fake_worker.py"
        self.worker_script.write_text(FAKE_WORKER_PY, encoding="utf-8")

        cfg = orch.load_config(self.root)
        cfg.update(
            {
                "worker_cmd": [sys.executable, str(self.worker_script), "{prompt_file}", "{task_id}"],
                "prompt_mode": "file",
                "usage_regex": r"usage:\s*prompt=(?P<prompt>\d+)\s+output=(?P<output>\d+)",
                "progress_budget_chars": 220,
                "keep_recent_entries": 2,
                "max_parallel": 3,
                "max_attempts": 3,
                "spawn_terminal": False,
            }
        )
        orch.write_json(self.root / ".orch" / "config.json", cfg)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_plan(self, filename: str, content: str) -> None:
        (self.root / ".orch" / "plan" / filename).write_text(content, encoding="utf-8")

    def test_milestone_1_bad_task_skipped(self) -> None:
        self._write_plan("bad.md", "no frontmatter here\njust text")
        state = orch.load_state(self.root)
        warnings = orch.ingest_plan(self.root, state)
        self.assertTrue(any("bad.md" in w for w in warnings))
        self.assertEqual(state["tasks"], {})

    def test_full_acceptance_suite(self) -> None:
        # 5 tasks: 01(a), 02(b), 03(c), 04(a), 05(depends on 02, 03)
        self._write_plan("01-a.md", "---\nid: 01\ntitle: Task A\nfiles: a.txt\n---\nDo A")
        self._write_plan("02-b.md", "---\nid: 02\ntitle: Task B\nfiles: b.txt\n---\nDo B")
        self._write_plan("03-c.md", "---\nid: 03\ntitle: Task C\nfiles: c.txt\n---\nDo C")
        self._write_plan("04-a2.md", "---\nid: 04\ntitle: Task A2\nfiles: a.txt\n---\nDo A2")
        self._write_plan("05-dep.md", "---\nid: 05\ntitle: Task Dep\ndepends_on: 02, 03\nfiles: d.txt\n---\nDo Dep")

        # Dry run first
        rc = orch.main(["--root", str(self.root), "run", "--dry-run"])
        self.assertEqual(rc, 0)

        # Run queue
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)

        state = orch.load_state(self.root)
        for tid in ("01", "02", "03", "04", "05"):
            self.assertEqual(state["tasks"][tid]["status"], "done", tid)
        self.assertEqual(state["tasks"]["02"]["attempts"], 2)
        self.assertEqual(state["tasks"]["03"]["attempts"], 2)

        # Usage: 7 lines for first 5 tasks (01:1, 02:2, 03:2, 04:1, 05:1)
        usage_rows = orch.load_usage(self.root)
        self.assertEqual(len(usage_rows), 7)
        report = orch.format_usage_report(self.root)
        self.assertIn("Total: 10500", report)
        self.assertIn("Retry cost (non-done attempts): 3000", report)

        # Compaction filled archive/
        archives = list((self.root / ".orch" / "archive").glob("progress-*.md"))
        self.assertGreaterEqual(len(archives), 1)

        # Milestone 7: Freshness / stale notes rejection
        auth_src = self.root / "src" / "auth.py"
        auth_src.parent.mkdir(parents=True, exist_ok=True)
        auth_src.write_text("# v1\n", encoding="utf-8")
        digest, _ = orch.compute_covers_hash(self.root, ["src/auth.py"])
        (self.root / ".orch" / "notes" / "auth.md").write_text(
            f"---\nsummary: auth\ncovers: src/auth.py\nverified: {digest}\n---\nInitial\n",
            encoding="utf-8",
        )
        # External change -> check flags STALE
        auth_src.write_text("# externally modified\n", encoding="utf-8")
        clean, msgs = orch.check_freshness(self.root)
        self.assertFalse(clean)
        self.assertTrue(any("STALE" in m for m in msgs))
        self.assertTrue((self.root / ".orch" / "stale.md").exists())

        # Task 06-stale changes covered file without updating note on attempt 1 -> rejected -> passes on attempt 2
        self._write_plan("06-stale.md", "---\nid: 06-stale\ntitle: Update auth\nfiles: src/auth.py\nnotes: auth.md\n---\nFix auth")
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)
        state = orch.load_state(self.root)
        self.assertEqual(state["tasks"]["06-stale"]["status"], "done")
        self.assertEqual(state["tasks"]["06-stale"]["attempts"], 2)

        # Milestone 8: 3 similar tasks -> candidate appears -> approve -> 4th runs with 0 tokens
        for idx, name in enumerate(["foo", "bar", "baz"], start=1):
            self._write_plan(
                f"1{idx}-ep.md",
                f"---\nid: 1{idx}-ep\ntitle: Add endpoint {name}\nfiles: api/{name}.py\n---\nAdd {name}",
            )
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)

        cands = list((self.root / ".orch" / "routines" / "candidates").glob("*.md"))
        self.assertGreaterEqual(len(cands), 1)

        # Create a routine script in candidates and approve it
        cand_py = self.root / ".orch" / "routines" / "candidates" / "add-endpoint.py"
        cand_py.write_text(
            '# routine: add-endpoint\n'
            '# match: title contains "add endpoint"\n'
            '# verify: python3 -c "print(\'verified\')"\n'
            'import os\nprint("created", os.environ.get("ORCH_TASK_ID"))\n',
            encoding="utf-8",
        )
        rc = orch.main(["--root", str(self.root), "approve", "add-endpoint.py"])
        self.assertEqual(rc, 0)

        # Low daily_token_budget stops model workers, but routine still runs!
        cfg = orch.load_config(self.root)
        cfg["daily_token_budget"] = 1  # already exceeded
        orch.write_json(self.root / ".orch" / "config.json", cfg)

        self._write_plan("14-ep.md", "---\nid: 14-ep\ntitle: Add endpoint qux\nfiles: api/qux.py\n---\nAdd qux")
        self._write_plan("15-model.md", "---\nid: 15-model\ntitle: Other model task\nfiles: other.py\n---\nShould wait")
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)

        state = orch.load_state(self.root)
        self.assertEqual(state["tasks"]["14-ep"]["status"], "done")
        self.assertEqual(state["tasks"]["14-ep"]["tokens_used"], 0)
        self.assertEqual(state["tasks"]["15-model"]["status"], "pending")

        final_report = orch.format_usage_report(self.root)
        self.assertIn("Routine runs: 1", final_report)
        self.assertIn("est. tokens avoided:", final_report)

    def test_routine_failure_fallback_and_disable(self) -> None:
        rpath = self.root / ".orch" / "routines" / "flaky.py"
        rpath.write_text(
            '# routine: flaky\n'
            '# match: title contains "flaky"\n'
            'import sys; sys.exit(2)\n',
            encoding="utf-8",
        )
        for i in range(1, 4):
            self._write_plan(f"f{i}.md", f"---\nid: f{i}\ntitle: Run flaky {i}\nfiles: f{i}.txt\n---\nDo flaky")
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)
        state = orch.load_state(self.root)
        for i in range(1, 4):
            self.assertEqual(state["tasks"][f"f{i}"]["status"], "done")
        rdata = orch.read_json(self.root / ".orch" / "routines.json", {})
        self.assertIn("flaky", rdata.get("disabled", []))

    def test_tokeneconomizer_per_project_injection_and_cli(self) -> None:
        from tokeneconomizer.plugin import cli as te_cli
        from tokeneconomizer.plugin import controller, hosts, context as te_ctx

        with tempfile.TemporaryDirectory() as proj_tmp:
            proj = Path(proj_tmp)
            env = {**os.environ, "TOKENECONOMIZER_HOME": str(proj / ".te_state"), "TE_HOST": "antigravity", "TE_REPOMAP": "off"}
            ctx = te_ctx.LiveContext.build(hosts.Antigravity(), str(proj), env, session_id="sess-orch-1")
            ctrl = controller.LiveController(
                ctx, {"hook_event_name": "SessionStart", "session_id": "sess-orch-1", "source": "startup", "cwd": str(proj)}
            )
            out = ctrl.handle()
            self.assertTrue((proj / ".orch" / "config.json").exists())
            self.assertTrue((proj / ".orch" / "PLANNER.md").exists())
            self.assertTrue((proj / ".orch" / "orch.py").exists())
            steps = out.get("injectSteps") or []
            joined = "\n".join(str(s) for s in steps)
            self.assertIn("Project Orchestrator", joined)
            rc = te_cli.main(["--cwd", str(proj), "--host", "antigravity", "orch", "status"])
            self.assertEqual(rc, 0)

    def test_preflight_and_anti_loop_guards(self) -> None:
        # Empty body & missing dependency blocked with 0 tokens spent
        self._write_plan("p1-empty.md", "---\nid: p1-empty\ntitle: Empty\nfiles: e.txt\n---\n")
        self._write_plan("p2-missing-dep.md", "---\nid: p2-missing-dep\ntitle: Missing dep\ndepends_on: nope\nfiles: m.txt\n---\nDo it")
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)
        state = orch.load_state(self.root)
        self.assertEqual(state["tasks"]["p1-empty"]["status"], "blocked")
        self.assertEqual(state["tasks"]["p2-missing-dep"]["status"], "blocked")
        self.assertEqual(orch.load_usage(self.root), [])

        # Repeated identical failure stops at attempt 2 instead of looping to max_attempts=3
        self._write_plan("03.md", "---\nid: 03\ntitle: Always fail\nfiles: x.txt\n---\nRun")
        # Make worker always exit 3
        bad_worker = self.root / "always_fail.py"
        bad_worker.write_text("import sys; print('usage: prompt=100 output=10'); sys.exit(3)\n", encoding="utf-8")
        cfg = orch.load_config(self.root)
        cfg["worker_cmd"] = [sys.executable, str(bad_worker), "{prompt_file}", "{task_id}"]
        cfg["max_attempts"] = 4
        orch.write_json(self.root / ".orch" / "config.json", cfg)
        rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)
        state = orch.load_state(self.root)
        self.assertEqual(state["tasks"]["03"]["status"], "blocked")
        self.assertEqual(state["tasks"]["03"]["attempts"], 2)

    def test_spawn_terminal_runner_script(self) -> None:
        import subprocess as sp
        from unittest import mock

        self._write_plan("t1.md", "---\nid: t1\ntitle: Term task\nfiles: a.txt\n---\nDo it")
        cfg = orch.load_config(self.root)
        cfg["spawn_terminal"] = True
        orch.write_json(self.root / ".orch" / "config.json", cfg)

        orig_run = sp.run

        def fake_osa(cmd, **kwargs):
            # Simulate Terminal.app running the generated .run.sh script
            logs_dir = self.root / ".orch" / "logs"
            runner = logs_dir / "t1.run.sh"
            self.assertTrue(runner.exists())
            orig_run(["bash", str(runner)], check=False)
            return mock.Mock(returncode=0)

        with mock.patch("orch.subprocess.run", side_effect=fake_osa):
            rc = orch.main(["--root", str(self.root), "run"])
        self.assertEqual(rc, 0)
        state = orch.load_state(self.root)
        self.assertEqual(state["tasks"]["t1"]["status"], "done")
        self.assertTrue((self.root / ".orch" / "logs" / "t1.raw.log").exists())


if __name__ == "__main__":
    unittest.main()
