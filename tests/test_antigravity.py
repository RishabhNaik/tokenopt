import json
import os
import tempfile
import unittest

from tokeneconomizer import trace
from tokeneconomizer.plugin import hook, hosts


class AntigravityTraceTests(unittest.TestCase):
    def test_transcript_usage_prompts_and_conversion(self):
        with tempfile.TemporaryDirectory() as td:
            tp = os.path.join(td, "transcript.jsonl")
            entries = [
                {"step_index": 0, "type": "USER_INPUT", "content": "Run tests"},
                {
                    "step_index": 1,
                    "type": "PLANNER_RESPONSE",
                    "model": "gemini-4-hydrogen-medium",
                    "input_tokens": 1000,
                    "cache_read_tokens": 500,
                    "output_tokens": 50,
                    "tool_calls": [
                        {"name": "run_command", "args": {"CommandLine": "\"pytest -q\""}},
                        {"name": "read_file", "args": {"Path": "/tmp/a.py"}},
                    ],
                },
                {
                    "step_index": 2,
                    "type": "GENERIC",
                    "status": "DONE",
                    "content": "Command exited with code 1.\n\nCommand output:\nfail",
                },
                {
                    "step_index": 3,
                    "type": "GENERIC",
                    "status": "DONE",
                    "content": "file contents",
                },
            ]
            with open(tp, "w", encoding="utf-8") as fh:
                for e in entries:
                    fh.write(json.dumps(e) + "\n")

            self.assertEqual(trace.antigravity_prompt_count(tp), 1)
            self.assertEqual(
                trace.antigravity_tool_usage(tp),
                {"run_command": 1, "read_file": 1},
            )
            usage = trace.antigravity_session_usage(tp)
            self.assertEqual(usage["input_tokens"], 1000)
            self.assertEqual(usage["cache_read_input_tokens"], 500)
            self.assertEqual(usage["output_tokens"], 50)
            self.assertEqual(usage["requests"], 1)
            self.assertEqual(usage["model"], "gemini-4-hydrogen-medium")

            out = os.path.join(td, "claude.jsonl")
            n = trace.antigravity_session_to_claude(tp, out)
            self.assertEqual(n, 2)
            calls = trace.load_trajectory(out)
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][0], "Bash")
            self.assertEqual(calls[0][1], {"command": "pytest -q"})
            self.assertFalse(calls[0][3])
            self.assertEqual(calls[1][0], "Read")
            self.assertTrue(calls[1][3])

    def test_context_timeline_cache_miss_compaction_and_spike(self):
        with tempfile.TemporaryDirectory() as td:
            tp = os.path.join(td, "transcript.jsonl")
            entries = [
                {"step_index": 1, "type": "PLANNER_RESPONSE", "input_tokens": 10000,
                 "cache_read_tokens": 0, "output_tokens": 100, "tool_calls": [{"name": "read_file"}]},
                {"step_index": 2, "type": "PLANNER_RESPONSE", "input_tokens": 9000,
                 "cache_read_tokens": 10000, "output_tokens": 100, "tool_calls": [{"name": "run_command"}]},
                {"step_index": 3, "type": "PLANNER_RESPONSE", "input_tokens": 20000,
                 "cache_read_tokens": 0, "output_tokens": 100, "tool_calls": [{"name": "read_file"}]},
                {"step_index": 4, "type": "PLANNER_RESPONSE", "input_tokens": 2000,
                 "cache_read_tokens": 6000, "output_tokens": 50, "tool_calls": []},
            ]
            with open(tp, "w", encoding="utf-8") as fh:
                for e in entries:
                    fh.write(json.dumps(e) + "\n")
            tl = trace.antigravity_context_timeline(tp, spike_threshold=8000)
            sm = tl["summary"]
            self.assertEqual(sm["steps"], 4)
            self.assertEqual(sm["peak_ctx"], 20000)
            self.assertEqual(sm["final_ctx"], 8000)
            self.assertEqual(sm["cache_misses"], 1)
            self.assertEqual(sm["miss_tokens"], 20000)
            self.assertEqual(sm["compactions"], 1)
            self.assertEqual(sm["compacted_tokens"], 12000)
            self.assertIn("spike", tl["steps"][1]["events"])
            self.assertIn("cache_miss", tl["steps"][2]["events"])
            self.assertIn("compaction", tl["steps"][3]["events"])

    def test_frequent_changes_and_variable_candidates(self):
        from tokeneconomizer.plugin import changes
        from tokeneconomizer.plugin.store import Store

        with tempfile.TemporaryDirectory() as td:
            st = Store(td)
            changes.record_edit(st, "s1", "edit_file", {
                "path": "/repo/config.py",
                "Target": "TIMEOUT = 10",
                "Replacement": "TIMEOUT = 30",
            })
            changes.record_edit(st, "s2", "edit_file", {
                "path": "/repo/config.py",
                "Target": "TIMEOUT = 30",
                "Replacement": "TIMEOUT = 60",
            })
            sm = changes.summarize_changes(st, min_edits=2)
            self.assertEqual(sm["total_edits"], 2)
            self.assertEqual(len(sm["hot_files"]), 1)
            self.assertEqual(sm["hot_files"][0]["edits"], 2)
            self.assertEqual(len(sm["variable_candidates"]), 1)
            self.assertEqual(sm["variable_candidates"][0]["key"], "TIMEOUT")
            self.assertEqual(sm["variable_candidates"][0]["recent_values"], ["30", "60"])


class AntigravityHookTests(unittest.TestCase):
    def test_detect_and_lifecycle(self):
        with tempfile.TemporaryDirectory() as td:
            repo = os.path.join(td, "repo")
            os.makedirs(repo)
            te_home = os.path.join(td, "te_home")
            env = dict(os.environ, TOKENECONOMIZER_HOME=te_home)

            start_payload = {
                "conversationId": "conv-123",
                "workspacePaths": [repo],
                "cwd": repo,
                "hookEventName": "SessionStart",
                "modelName": "gemini-4-hydrogen-medium",
            }
            self.assertIsInstance(hosts.detect(start_payload, env), hosts.Antigravity)
            out = hook.run(start_payload, env, host_hint="antigravity")
            self.assertIsInstance(out, dict)

            pre1 = {
                "conversationId": "conv-123",
                "cwd": repo,
                "hookEventName": "PreInvocation",
                "invocationNum": 1,
                "lastUserInput": "Fix the bug",
            }
            out_pre = hook.run(pre1, env, host_hint="antigravity")
            self.assertIsInstance(out_pre, dict)

            post = {
                "conversationId": "conv-123",
                "cwd": repo,
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "id": "t1",
                    "name": "run_command",
                    "args": {"CommandLine": "pytest"},
                },
                "error": "exit status 1",
            }
            out_post = hook.run(post, env, host_hint="antigravity")
            self.assertEqual(out_post, {})

            stop = {
                "conversationId": "conv-123",
                "cwd": repo,
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
            }
            out_stop = hook.run(stop, env, host_hint="antigravity")
            self.assertEqual(out_stop, {})

    def test_context_budget_warning_and_spike(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            transcript = Path(tmp) / "transcript.jsonl"
            transcript.write_text(
                "\n".join([
                    json.dumps({"type": "PLANNER_RESPONSE", "step_index": 1,
                                "input_tokens": 10000, "cache_read_tokens": 0, "output_tokens": 200}),
                    json.dumps({"type": "PLANNER_RESPONSE", "step_index": 2,
                                "input_tokens": 25000, "cache_read_tokens": 10000, "output_tokens": 300}),
                ]) + "\n",
                encoding="utf-8",
            )
            env = {**os.environ, "TOKENECONOMIZER_HOME": str(Path(tmp) / "state"),
                   "TE_SHADOW": "0", "TE_CONTEXT_WARN_TOKENS": "100000",
                   "TE_CONTEXT_SPIKE_TOKENS": "20000"}
            pre = {
                "hook_event_name": "PreInvocation",
                "conversationId": "conv-ctx-warn",
                "workspacePaths": [str(repo)],
                "transcriptPath": str(transcript),
                "invocationNum": 2,
            }
            out = hook.run(pre, env, host_hint="antigravity")
            steps = out.get("injectSteps", [])
            self.assertTrue(any("spiked context" in s.get("systemMessage", {}).get("metadata", {}).get("user_markdown", "")
                                for s in steps))
            # Same spike is not repeated twice
            out2 = hook.run(pre, env, host_hint="antigravity")
            self.assertEqual(out2, {})

            # Crossing high-context threshold warns once per tier
            with transcript.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"type": "PLANNER_RESPONSE", "step_index": 3,
                                     "input_tokens": 15000, "cache_read_tokens": 95000,
                                     "output_tokens": 400}) + "\n")
            out3 = hook.run(pre, env, host_hint="antigravity")
            steps3 = out3.get("injectSteps", [])
            self.assertTrue(any("context is now ~110k tokens" in s.get("systemMessage", {}).get("metadata", {}).get("user_markdown", "")
                                for s in steps3))
            out4 = hook.run(pre, env, host_hint="antigravity")
            self.assertEqual(out4, {})

    def test_redundant_flows_detected(self):
        from tokeneconomizer.plugin import changes
        from tokeneconomizer.plugin.store import Store

        with tempfile.TemporaryDirectory() as tmp:
            st = Store(tmp)
            for sid in ("s1", "s2", "s3"):
                changes.record_flow(st, sid, "edit_file", {"Path": "/repo/app.ts"})
                changes.record_flow(st, sid, "run_command", {"CommandLine": "cd /repo && node build.mjs"})
            summary = changes.summarize_flows(st, min_repeats=3)
            self.assertEqual(summary["total_calls"], 6)
            flows = [c["flow"] for c in summary["candidates"]]
            self.assertIn("edit:app.ts → cmd:node build.mjs", flows)
            self.assertIn("cmd:node build.mjs", flows)
            det = changes.deterministic_candidates(st, min_repeats=3, min_sessions=2)
            self.assertTrue(any("node build.mjs" in c["snippet"] for c in det))

            repo_dir = os.path.join(tmp, "proj")
            os.makedirs(repo_dir, exist_ok=True)
            created = changes.auto_materialize(st, repo_dir, min_repeats=3, min_sessions=2)
            self.assertTrue(created)
            script_path = os.path.join(repo_dir, created[0]["script"])
            self.assertTrue(os.path.exists(script_path))
            self.assertTrue(os.access(script_path, os.X_OK))
            self.assertTrue(os.path.exists(os.path.join(repo_dir, ".tokeneconomizer", "automations", "README.md")))
            # Second call is idempotent
            self.assertEqual(changes.auto_materialize(st, repo_dir, min_repeats=3, min_sessions=2), [])


if __name__ == "__main__":
    unittest.main()
