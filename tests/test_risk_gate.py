"""Tests for hooks/risk_gate.py: decisions, answer formats per tool, and fail-closed behaviour."""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "risk_gate.py"
spec = importlib.util.spec_from_file_location("risk_gate", HOOK)
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)


def hook(payload, target="claude"):
    """Run the hook as the tools do: JSON on stdin, answer on stdout/stderr, exit code."""
    r = subprocess.run([sys.executable, "-I", str(HOOK), "--target", target], input=payload,
                       capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


class DecideTest(unittest.TestCase):
    def test_builtin_self_test(self):
        rg._self_test()  # raises AssertionError on any wrong decision

    def test_risky_and_safe_commands(self):
        ask = lambda cmd: rg.decide({"tool_name": "Bash", "tool_input": {"command": cmd}})
        self.assertTrue(ask("terraform apply"))
        self.assertTrue(ask("npm test && git push origin main"))
        self.assertIsNone(ask("pytest -q"))

    def test_protected_files(self):
        edit = lambda path: rg.decide({"tool_name": "Write", "tool_input": {"file_path": path}})
        for path in (".env", ".git/config", ".mcp.json", ".vscode/settings.json", ".averforge-guard/risk_gate.py"):
            self.assertTrue(edit(path), path)
        self.assertIsNone(edit("src/app.py"))

    def test_agents_cannot_edit_project_state(self):
        ev = {"tool_name": "Edit", "tool_input": {"file_path": ".averforge/state.md"}, "agent_type": "averforge:qa-engineer"}
        self.assertTrue(rg.decide(ev))
        del ev["agent_type"]
        self.assertIsNone(rg.decide(ev))


class ActiveTaskTest(unittest.TestCase):
    """While .averforge/active-task is fresh, edits outside that task's Files column ask."""
    PLAN = ("Format: averforge-plan/1\n\n## Tasks\n| ID | Task | Owner | Files | Satisfies | Parallel | Status |\n"
            "|---|---|---|---|---|---|---|\n| T1 | Export | backend-engineer | src/export.py, tests/ | AC-001 | - | running |\n")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".averforge/plans").mkdir(parents=True)
        (self.root / ".averforge/plans/p.md").write_text(self.PLAN, encoding="utf-8")

    def marker(self, task="T1", hours=2, encoding="utf-8"):
        expires = (datetime.now(timezone.utc) + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.root / ".averforge/active-task").write_text(
            f"Plan: .averforge/plans/p.md\nTask: {task}\nExpires: {expires}\n", encoding=encoding)

    def edit(self, path, cwd=None):
        return rg.decide({"tool_name": "Write", "tool_input": {"file_path": path}, "cwd": str(cwd or self.root)})

    def test_no_marker_allows_any_edit(self):
        self.assertIsNone(self.edit("src/other.py"))

    def test_inside_and_outside_the_task(self):
        self.marker()
        for ok in ("src/export.py", "tests/test_export.py", str(self.root / "src" / "export.py"),
                   ".averforge/evidence/T1/x", "../repo-wt-T2/src/a.py"):  # another worktree isn't this task's
            self.assertIsNone(self.edit(ok), ok)
        for bad in ("src/other.py", "src/export.py.bak", ".averforge/../src/other.py", "tests/../src/other.py"):
            self.assertIn("outside the files of active task T1", self.edit(bad), bad)

    def test_session_in_a_subfolder_still_frozen(self):
        self.marker()
        (self.root / "src").mkdir()
        self.assertIn("outside", self.edit(str(self.root / "lib" / "x.py"), cwd=self.root / "src"))

    def test_marker_with_base_and_dirty_is_read(self):
        self.marker()
        marker = self.root / ".averforge/active-task"
        marker.write_text(marker.read_text(encoding="utf-8") + "Base: 3f2a9c1e8b7d\nDirty: notes.txt, src/scratch.py\n",
                          encoding="utf-8")
        self.assertIsNone(self.edit("src/export.py"))
        self.assertIn("outside the files of active task T1", self.edit("src/other.py"))

    def test_marker_with_bom_is_read(self):
        self.marker(encoding="utf-8-sig")
        self.assertIsNone(self.edit("src/export.py"))

    def test_files_column_read_like_plan_check(self):
        plan = self.PLAN.replace("src/export.py, tests/", "./src/export.py, none, `tests/`")
        (self.root / ".averforge/plans/p.md").write_text("| ID | Files |\n|---|---|\n| T1 | docs/ |\n\n" + plan,
                                                         encoding="utf-8")  # an earlier table must not win
        self.marker()
        self.assertIsNone(self.edit("tests/a.py"))
        self.assertIsNone(self.edit("src/export.py"))
        self.assertIn("outside", self.edit("docs/a.md"))

    @unittest.skipUnless(os.name == "nt", "case folding is Windows-only")
    def test_windows_case_is_ignored(self):
        self.marker()
        self.assertIsNone(self.edit(str(self.root) + "\\SRC\\Export.py"))

    def test_windows_style_path(self):
        self.marker()
        self.assertIsNone(self.edit(str(self.root) + "\\src\\export.py"))

    def test_expired_marker_is_ignored(self):
        self.marker(hours=-1)
        self.assertIsNone(self.edit("src/other.py"))

    def test_unreadable_task_fails_closed(self):
        self.marker(task="T9")
        self.assertIn("could not be read", self.edit("src/export.py"))


class HardeningTest(unittest.TestCase):
    def test_crash_fails_closed(self):
        boom = lambda event: 1 / 0
        with mock.patch.object(rg, "decide", boom), mock.patch.object(sys, "stdin", io.StringIO('{"tool_name": "Bash"}')), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(rg.main(["--target", "claude"]), 0)
        self.assertIn('"permissionDecision": "ask"', out.getvalue())
        with mock.patch.object(rg, "decide", boom), mock.patch.object(sys, "stdin", io.StringIO('{"tool_name": "Bash"}')), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rg.main(["--target", "codex"]), 2)

    @unittest.skipUnless(os.name == "nt", "8.3 short names are Windows-only")
    def test_short_name_of_protected_folder(self):
        import ctypes
        with tempfile.TemporaryDirectory() as tmp:
            hooks = Path(tmp) / ".git" / "hooks"
            hooks.mkdir(parents=True)
            buf = ctypes.create_unicode_buffer(1024)
            ctypes.windll.kernel32.GetShortPathNameW(str(hooks), buf, 1024)
            if ".git" in buf.value.lower():
                self.skipTest("8.3 names are off on this volume")
            ev = {"tool_name": "Write", "tool_input": {"file_path": buf.value + "\\pre-commit"}, "cwd": tmp}
            self.assertIn("protected file", rg.decide(ev))


class PayloadFixtureTest(unittest.TestCase):
    """Each tool's hook event, in the shape its documentation gives, gets the right answer in that tool's format.

    Fixtures live in tests/fixtures/payloads/<tool>/; `_source` says where the shape comes from.
    """
    FIXTURES = Path(__file__).resolve().parent / "fixtures" / "payloads"

    def test_every_fixture(self):
        files = sorted(self.FIXTURES.glob("*/*.json"))
        self.assertGreaterEqual(len({f.parent.name for f in files}), 4)
        for f in files:
            doc = json.loads(f.read_text(encoding="utf-8"))
            target, want = f.parent.name, doc["_expect"]
            with tempfile.TemporaryDirectory() as tmp:  # no .averforge/ around, so no active task changes the answer
                r = subprocess.run([sys.executable, "-I", str(HOOK), "--target", target],
                                   input=json.dumps(doc["event"]), capture_output=True, text=True, cwd=tmp)
            if want == "pass":
                self.assertEqual((r.returncode, r.stdout), (0, ""), f.name)
            elif target in ("codex", "gemini"):  # these tools can't ask from a hook, so it blocks
                self.assertEqual((r.returncode, r.stdout), (2, ""), f.name)
            else:
                out = json.loads(r.stdout)
                decision = out.get("decision") or out["hookSpecificOutput"]["permissionDecision"]
                self.assertIn(decision, ("ask", "force_ask"), f.name)
                self.assertEqual(r.returncode, 0, f.name)


class McpUrlTest(unittest.TestCase):
    """Browser MCP tools may open local URLs and the ones listed under `## Run` in .averforge/state.md."""

    def test_run_section_allows_staging(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".averforge").mkdir()
            (Path(tmp) / ".averforge" / "state.md").write_text(
                "# State\n## Run\n- Start: npm run dev\n- Local: http://localhost:3000\n"
                "- Staging: https://staging.example.com\n## Waivers\n- https://prod.example.com\n", encoding="utf-8")
            nav = lambda url: rg.decide({"tool_name": "mcp__playwright__browser_navigate", "tool_input": {"url": url},
                                         "cwd": tmp})
            self.assertIsNone(nav("https://staging.example.com/login"))
            self.assertIn("neither local nor listed", nav("https://prod.example.com"))  # outside ## Run


class AnswerFormatTest(unittest.TestCase):
    RISKY = json.dumps({"tool_name": "Bash", "tool_input": {"command": "terraform destroy"}})

    def test_claude_asks(self):
        code, out, _ = hook(self.RISKY, "claude")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_codex_denies_with_exit_2(self):
        code, out, err = hook(self.RISKY, "codex")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Blocked", err)

    def test_safe_call_prints_nothing(self):
        self.assertEqual(hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})), (0, "", ""))

    def test_unreadable_input_fails_closed(self):
        code, out, _ = hook("not json", "claude")
        self.assertEqual(code, 0)
        self.assertIn('"ask"', out)
        self.assertEqual(hook("not json", "cursor")[0], 2)


if __name__ == "__main__":
    unittest.main()
