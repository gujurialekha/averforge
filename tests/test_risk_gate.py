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

    def test_reviewers_are_read_only(self):
        """A design audit is read-only because the design reviewer is: any write by a reviewer asks."""
        for agent in ("averforge:design-reviewer", "code-reviewer", "averforge:security-reviewer"):
            for tool, path in (("Write", "docs/design/audit.md"), ("Edit", "web/styles.css")):
                ev = {"tool_name": tool, "tool_input": {"file_path": path}, "agent_type": agent}
                self.assertIn("read-only", rg.decide(ev) or "", (agent, tool, path))
        ev = {"tool_name": "Write", "tool_input": {"file_path": "docs/design/audit.md"},
              "agent_type": "averforge:frontend-engineer"}
        self.assertIsNone(rg.decide(ev))
        ev = {"tool_name": "Read", "tool_input": {"file_path": "web/styles.css"}, "agent_type": "design-reviewer"}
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


class PlanApprovalGateTest(unittest.TestCase):
    """An averforge-plan/2 task runs only under an approval of its plan's current version and content."""
    PLAN = ("# Export\nFormat: averforge-plan/2\nStatus: {state}\nVersion: {version}\nApproved: {approved}\n\n"
            "## Tasks\n| ID | Task | Owner | Files | Satisfies | Parallel | Status |\n|---|---|---|---|---|---|---|\n"
            "| T1 | Export | backend-engineer | src/export.py | AC-001 | - | running |\n")
    setUp, marker, edit = ActiveTaskTest.setUp, ActiveTaskTest.marker, ActiveTaskTest.edit

    def plan(self, version=1, approved="-", stamp=True, state="executing"):
        text = self.PLAN.format(state=state, version=version, approved=approved)
        if stamp:
            text = text.replace(f"Version: {version}\n", f"Version: {version} sha256:{rg.plan_fingerprint(text)}\n")
        (self.root / ".averforge/plans/p.md").write_text(text, encoding="utf-8")
        self.marker()

    def builder(self, path, agent="averforge:backend-engineer"):
        return rg.decide({"tool_name": "Edit", "tool_input": {"file_path": path}, "cwd": str(self.root),
                          "agent_type": agent})

    def test_approved_plan_runs_inside_its_files(self):
        self.plan(approved="v1 2026-12-05T11:00Z")
        self.assertIsNone(self.edit("src/export.py"))
        self.assertIn("outside the files of active task T1", self.edit("src/other.py"))

    def test_unapproved_plan_asks_on_every_edit(self):
        self.plan()
        self.assertIn("not approved: no Approved line", self.edit("src/export.py"))

    def test_old_approval_does_not_cover_a_new_version(self):
        self.plan(version=2, approved="v1 2026-12-05T11:00Z")
        self.assertIn("the approval is for v1, not the current v2", self.edit("src/export.py"))

    def test_edit_after_approval_asks(self):
        self.plan(approved="v1 2026-12-05T11:00Z")
        plan = self.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("| Export |", "| Export and import |"),
                        encoding="utf-8")
        self.assertIn("changed after v1 was approved", self.edit("src/export.py"))

    def test_task_status_changes_keep_the_approval(self):
        self.plan(approved="v1 2026-12-05T11:00Z")
        plan = self.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("| running |", "| fix-1 |"), encoding="utf-8")
        self.assertIsNone(self.edit("src/export.py"))

    def test_builder_without_an_active_task_asks(self):
        self.assertIn("builder backend-engineer is editing src/app.py with no active task", self.builder("src/app.py"))
        self.assertIn("no active task", self.builder("src/app.py", agent="backend_engineer"))  # Codex names
        for free in ("docs/design/study-x.md", "tests/security/test_sec_f1.py"):
            self.assertIsNone(self.builder(free), free)
        self.assertIsNone(self.builder("../repo-wt-T2/src/a.py"))  # a parallel builder's own worktree
        self.assertIsNone(rg.decide({"tool_name": "Edit", "tool_input": {"file_path": "src/app.py"},
                                     "cwd": str(self.root)}))  # the coordinator: governed by the skill's steps

    def test_builder_in_a_linked_worktree_without_a_marker_asks(self):
        # Before 2.0 a linked worktree was exempt; now a builder there needs its task's marker (see WorktreeTaskTest).
        (self.root / ".git").write_text("gitdir: /repo/.git/worktrees/wt-T2\n", encoding="utf-8")
        self.assertIn("no fresh task marker", self.builder("src/app.py"))

    def install(self, command):
        return rg.decide({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(self.root)})

    def planned(self, packages, **kw):
        self.PLAN = PlanApprovalGateTest.PLAN.replace("Approved: {approved}\n",
                                                      f"Approved: {{approved}}\nNew packages: {packages}\n")
        self.plan(**kw)

    def test_package_named_in_the_approved_plan_installs_without_a_prompt(self):
        self.planned("npm zod@3.23.8, pip requests==2.32.3", approved="v1 2026-12-05T11:00Z")
        for ok in ("npm install zod@3.23.8", "npm i -D zod@3.23.8", "pip install requests==2.32.3",
                   "python -m pip install requests==2.32.3", "npm test && npm install --save-exact zod@3.23.8"):
            self.assertIsNone(self.install(ok), ok)

    def test_anything_not_exactly_planned_still_asks(self):
        self.planned("npm zod@3.23.8", approved="v1 2026-12-05T11:00Z")
        for bad in ("npm install zod",                                  # not the pinned version
                    "npm install zod@3.23.8 lodash",                    # one package not in the plan
                    "pnpm add zod@3.23.8",                              # another package manager
                    "pip install zod@3.23.8",                           # same name, another registry
                    "npm install zod@3.23.8 --registry https://evil.example",  # changes what is fetched
                    "npm publish"):                                     # other rules still apply
            self.assertTrue(self.install(bad), bad)

    def test_planned_package_asks_without_a_current_approval(self):
        self.planned("npm zod@3.23.8")  # under review: not approved yet
        self.assertIn("adds a new package", self.install("npm install zod@3.23.8"))
        self.planned("npm zod@3.23.8", version=2, approved="v1 2026-12-05T11:00Z")
        self.assertIn("adds a new package", self.install("npm install zod@3.23.8"))
        (self.root / ".averforge/active-task").unlink()  # no active task
        self.assertIn("adds a new package", self.install("npm install zod@3.23.8"))

    def test_v1_plan_needs_no_approval(self):
        (self.root / ".averforge/plans/p.md").write_text(ActiveTaskTest.PLAN, encoding="utf-8")
        self.marker()
        self.assertIsNone(self.edit("src/export.py"))


class FrozenCasesTest(unittest.TestCase):
    """Every decide() call the self-test made before 2.0's worktree freeze keeps its answer (cases only grow)."""
    FROZEN = Path(__file__).resolve().parent / "fixtures" / "risk_gate_frozen.json"

    def test_every_frozen_case_keeps_its_answer(self):
        real, seen = rg.decide, {}

        def record(event):
            answer = real(event)
            seen[json.dumps(event, sort_keys=True, ensure_ascii=False)] = "ask" if answer else "pass"
            return answer
        with mock.patch.object(rg, "decide", record), contextlib.redirect_stdout(io.StringIO()):
            rg._self_test()
        cases = json.loads(self.FROZEN.read_text(encoding="utf-8"))["cases"]
        self.assertGreater(len(cases), 300)
        changed = [(e, want, seen.get(e)) for e, want in cases if seen.get(e) != want]
        self.assertEqual(changed, [])


class WorktreeTaskTest(unittest.TestCase):
    """A parallel task in a linked worktree is held to its Files by its marker in .averforge/active-tasks/."""
    PLAN = PlanApprovalGateTest.PLAN.replace(
        "| running |\n", "| running |\n| T2 | Import | backend-engineer | src/import.py, tests/ | AC-002 | a | running |\n")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.main, self.wt = base / "repo", base / "repo-wt-T2"
        (self.main / ".git/worktrees/repo-wt-T2").mkdir(parents=True)
        (self.main / ".averforge/active-tasks").mkdir(parents=True)
        (self.wt / "src").mkdir(parents=True)
        (self.wt / ".git").write_text(f"gitdir: {self.main / '.git/worktrees/repo-wt-T2'}\n", encoding="utf-8")
        self.plan()
        self.marker()

    def plan(self, approved="v1 2026-12-05T11:00Z"):
        text = self.PLAN.format(state="executing", version=1, approved=approved)
        text = text.replace("Version: 1\n", f"Version: 1 sha256:{rg.plan_fingerprint(text)}\n")
        (self.main / ".averforge/plans").mkdir(exist_ok=True)
        (self.main / ".averforge/plans/p.md").write_text(text, encoding="utf-8")

    def marker(self, hours=2, worktree=None, extra=""):
        expires = (datetime.now(timezone.utc) + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.main / ".averforge/active-tasks/T2").write_text(
            f"Plan: .averforge/plans/p.md\nTask: T2\nExpires: {expires}\nWorktree: {worktree or self.wt}\n{extra}",
            encoding="utf-8")

    def edit(self, path, agent="averforge:backend-engineer", cwd=None):
        ev = {"tool_name": "Edit", "tool_input": {"file_path": path}, "cwd": str(cwd or self.wt)}
        if agent:
            ev["agent_type"] = agent
        return rg.decide(ev)

    def test_edit_inside_the_task_files_passes(self):
        for ok in ("src/import.py", "tests/test_import.py", str(self.wt / "src" / "import.py")):
            self.assertIsNone(self.edit(ok), ok)

    def test_edit_outside_the_task_files_asks(self):
        for bad in ("src/export.py", "src/../README.md", str(self.wt / "src" / "export.py")):
            self.assertIn("outside the files of task T2", self.edit(bad) or "", bad)
        self.assertIn("outside the files of task T2", self.edit(str(self.wt / "src/export.py"), cwd=self.main))
        self.assertIn("outside the files of task T2", self.edit("src/export.py", agent=None))  # anyone, as in main

    def test_no_marker_asks_a_builder(self):
        (self.main / ".averforge/active-tasks/T2").unlink()
        self.assertIn("no fresh task marker", self.edit("src/import.py"))
        self.assertIn("no fresh task marker", self.edit("src/import.py", agent="backend_engineer"))  # Codex names
        self.assertIsNone(self.edit("src/import.py", agent=None))  # your own session in your own worktree
        self.assertIsNone(self.edit("docs/notes.md"))  # builder-free paths, as in the main tree

    def test_expired_marker_asks_a_builder(self):
        self.marker(hours=-1)
        self.assertIn("no fresh task marker", self.edit("src/import.py"))

    def test_marker_of_another_worktree_does_not_apply(self):
        self.marker(worktree=self.main.parent / "repo-wt-T9")
        self.assertIn("no fresh task marker", self.edit("src/import.py"))

    def test_unreadable_marker_fails_closed(self):
        (self.main / ".averforge/active-tasks/T2").write_text("Task: T2\n", encoding="utf-8")
        self.assertIn("could not be read", self.edit("src/import.py"))
        self.assertIn("could not be read", self.edit("src/import.py", agent=None))
        (self.wt / ".git").write_text("not a gitdir line\n", encoding="utf-8")
        self.assertIn("could not be read", self.edit("src/import.py"))

    def test_stale_plan_approval_asks(self):
        self.plan(approved="-")
        self.assertIn("not approved", self.edit("src/import.py"))

    def test_relative_gitdir(self):
        (self.wt / ".git").write_text("gitdir: ../repo/.git/worktrees/repo-wt-T2\n", encoding="utf-8")
        self.assertIsNone(self.edit("src/import.py"))
        self.assertIn("outside the files of task T2", self.edit("src/export.py"))

    def test_marker_with_bom_base_and_dirty_is_read(self):
        self.marker(extra="Base: 3f2a9c1e8b7d\nDirty: none\n")
        p = self.main / ".averforge/active-tasks/T2"
        p.write_text(p.read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assertIsNone(self.edit("src/import.py"))

    def test_worktree_with_its_own_active_task_stays_frozen(self):
        # Review finding: a session working in a linked worktree that holds its own .averforge/active-task.
        (self.main / ".averforge/active-tasks/T2").unlink()
        (self.wt / ".averforge/plans").mkdir(parents=True)
        (self.wt / ".averforge/plans/p.md").write_text(ActiveTaskTest.PLAN, encoding="utf-8")
        expires = (datetime.now(timezone.utc) + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.wt / ".averforge/active-task").write_text(
            f"Plan: .averforge/plans/p.md\nTask: T1\nExpires: {expires}\n", encoding="utf-8")
        self.assertIn("outside the files of active task T1", self.edit("src/other.py", agent=None))
        self.assertIsNone(self.edit("src/export.py"))  # the builder, inside its task

    def test_nested_worktree_without_a_marker_keeps_the_main_freeze(self):
        nested = self.main / ".worktrees/x"
        (nested / "src").mkdir(parents=True)
        (self.main / ".git/worktrees/x").mkdir()
        (nested / ".git").write_text(f"gitdir: {self.main / '.git/worktrees/x'}\n", encoding="utf-8")
        (self.main / ".averforge/plans/p1.md").write_text(ActiveTaskTest.PLAN, encoding="utf-8")
        expires = (datetime.now(timezone.utc) + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.main / ".averforge/active-task").write_text(
            f"Plan: .averforge/plans/p1.md\nTask: T1\nExpires: {expires}\n", encoding="utf-8")
        self.assertIn("outside the files of active task T1",
                      self.edit(str(nested / "src/b.py"), agent=None, cwd=self.main))

    def test_session_in_a_worktree_keeps_the_main_freeze(self):
        # Audit finding: the freeze was looked up from the session's folder only, so a session in a worktree
        # could edit the main working tree unchecked.
        for path in (str(self.main / "src/x.py"), "../repo/src/x.py"):
            self.assertIn("no active task", self.edit(path) or "", path)  # a builder needs a task in main too
        (self.main / ".averforge/plans/p1.md").write_text(ActiveTaskTest.PLAN, encoding="utf-8")
        expires = (datetime.now(timezone.utc) + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.main / ".averforge/active-task").write_text(
            f"Plan: .averforge/plans/p1.md\nTask: T1\nExpires: {expires}\n", encoding="utf-8")
        self.assertIn("outside the files of active task T1", self.edit(str(self.main / "src/x.py"), agent=None))
        self.assertIsNone(self.edit(str(self.main / "src/export.py"), agent=None))
        self.assertIsNone(self.edit("src/import.py"))  # the worktree's own task is unaffected

    def test_expired_marker_does_not_hide_a_fresh_one(self):
        expired = (datetime.now(timezone.utc) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.main / ".averforge/active-tasks/T0").write_text(
            f"Plan: .averforge/plans/p.md\nTask: T1\nExpires: {expired}\nWorktree: {self.wt}\n", encoding="utf-8")
        self.assertIn("outside the files of task T2", self.edit("src/export.py", agent=None))

    def test_dotfiles_in_the_marker_folder_are_skipped(self):
        (self.main / ".averforge/active-tasks/.gitkeep").write_text("", encoding="utf-8")
        self.assertIsNone(self.edit("src/import.py"))

    def test_relative_worktree_value_is_read_from_the_main_repository(self):
        self.marker(worktree="../repo-wt-T2")
        self.assertIsNone(self.edit("src/import.py"))
        self.assertIn("outside the files of task T2", self.edit("src/export.py"))

    def test_main_repository_from_commondir(self):
        # A worktree of a bare-style layout: <gitdir>/commondir names the common git folder.
        common = self.main.parent / "store.git"
        (common / "worktrees/w").mkdir(parents=True)
        (common / "worktrees/w/commondir").write_text("../..\n", encoding="utf-8")
        (self.wt / ".git").write_text(f"gitdir: {common / 'worktrees/w'}\n", encoding="utf-8")
        self.assertEqual(rg.linked_worktree(str(self.wt / "src/a.py")), (str(self.wt), str(common)))

    def test_a_submodule_is_not_a_worktree(self):
        (self.wt / ".git").write_text("gitdir: ../repo/.git/modules/lib\n", encoding="utf-8")
        self.assertIsNone(self.edit("src/export.py"))  # no .averforge/ here: unfrozen, as before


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
        self.assertGreaterEqual(len({f.parent.name for f in files}), 5)
        for f in files:
            doc = json.loads(f.read_text(encoding="utf-8"))
            target, want = f.parent.name, doc["_expect"]
            with tempfile.TemporaryDirectory() as tmp:  # no .averforge/ around, so no active task changes the answer
                r = subprocess.run([sys.executable, "-I", str(HOOK), "--target", target],
                                   input=json.dumps(doc["event"]), capture_output=True, text=True, cwd=tmp)
            if want == "pass":  # Antigravity expects JSON even when the call is allowed
                quiet = '{"decision": "allow"}\n' if target == "antigravity" else ""
                self.assertEqual((r.returncode, r.stdout), (0, quiet), f.name)
            elif target in ("codex", "gemini", "devin", "kiro"):  # these tools can't ask from a hook, so it blocks
                self.assertEqual((r.returncode, r.stdout), (2, ""), f.name)
            else:
                out = json.loads(r.stdout)
                decision = out.get("decision") or out.get("permissionDecision") or out.get("effect") or \
                    out["hookSpecificOutput"]["permissionDecision"]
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


class NetworkScopeTest(unittest.TestCase):
    """Scanners and state-changing requests reach only local hosts, `## Run` hosts or a current engagement scope."""

    def project(self, intrusive="yes", days=7, authorised="Dana Reyes (written approval, ticket SEC-14)",
                scope="*.staging.example.com, staging.example.com, 10.0.0.0/24, !admin.staging.example.com, "
                      "https://scope.example.com"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        expires = (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d")
        (Path(tmp.name) / ".averforge").mkdir()
        (Path(tmp.name) / ".averforge" / "state.md").write_text(
            "# State\n## Run\n- Start: npm run dev\n- Local URL: http://localhost:3000\n"
            f"- Staging URL: https://staging.example.com\n- Assessment scope: {scope}\n"
            f"- Authorised by: {authorised}\n- Expires: {expires}\n- Intrusive: {intrusive}\n## Waivers\n",
            encoding="utf-8")
        return tmp.name

    def sh(self, cmd, cwd):
        return rg.decide({"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": cwd})

    def test_scanner_inside_a_current_intrusive_engagement(self):
        cwd = self.project()
        for ok in ("nmap staging.example.com", "nmap -sV api.staging.example.com", "nuclei -u https://staging.example.com",
                   "nmap 10.0.0.5", "sqlmap -u 'https://api.staging.example.com/item?id=1' --batch"):
            self.assertIsNone(self.sh(ok, cwd), ok)
        for bad in ("nmap admin.staging.example.com", "nmap 10.0.1.5", "nmap prod.example.com",
                    "nikto -h https://example.com"):
            self.assertIn("engagement", self.sh(bad, cwd), bad)

    def test_engagement_must_be_intrusive_current_and_authorised(self):
        for cwd in (self.project(intrusive="no"), self.project(days=-2), self.project(authorised="")):
            self.assertIn("engagement", self.sh("nmap staging.example.com", cwd))
            self.assertIsNone(self.sh("nmap localhost", cwd))

    def test_state_changing_requests(self):
        cwd = self.project(intrusive="no")
        self.assertIsNone(self.sh("curl -X POST https://staging.example.com/api/orders -d '{}'", cwd))  # a ## Run host
        self.assertIsNone(self.sh("curl -X POST http://localhost:3000/api/orders", cwd))
        self.assertIsNone(self.sh("curl -s https://docs.python.org/3/library/re.html", cwd))  # a plain GET anywhere
        for bad in ("curl -X POST https://prod.example.com/api/orders", "curl -d a=1 https://prod.example.com",
                    "wget --post-data a=1 https://prod.example.com", "http POST prod.example.com/orders name=x",
                    "curl -X DELETE https://api.staging.example.com/users/1"):  # in scope, but Intrusive: no
            self.assertTrue(self.sh(bad, cwd), bad)

    def test_scope_line_hosts_are_not_run_hosts(self):
        cwd = self.project()
        nav = lambda url: rg.decide({"tool_name": "mcp__playwright__browser_navigate", "tool_input": {"url": url},
                                     "cwd": cwd})
        self.assertIsNone(nav("https://staging.example.com/login"))
        self.assertTrue(nav("https://scope.example.com/"))

    def test_lookalike_and_numeric_hosts(self):
        cwd = self.project()
        homoglyph = "https://ѕtaging.example.com/login"  # Cyrillic dze, not the Latin s
        self.assertTrue(rg.decide({"tool_name": "mcp__playwright__browser_navigate", "tool_input": {"url": homoglyph},
                                   "cwd": cwd}))
        self.assertTrue(self.sh(f"curl -X POST {homoglyph}", cwd))
        for bad in ("curl http://2130706433/", "curl http://0x7f.1/", "curl http://017700000001/", "nmap 2130706433",
                    "curl -X POST 'https://staging.example.com@evil.example/'",
                    "curl -X POST 'https://staging.example.com\\@evil.example/'"):
            self.assertTrue(self.sh(bad, cwd), bad)

    def test_editing_the_scope_lines_asks(self):
        cwd = self.project(intrusive="no")
        state = ".averforge/state.md"
        edit = lambda old, new: rg.decide({"tool_name": "Edit", "cwd": cwd, "tool_input": {
            "file_path": state, "old_string": old, "new_string": new}})
        self.assertIn("scope", edit("- Intrusive: no", "- Intrusive: yes"))
        self.assertIn("scope", edit("- Staging URL: https://staging.example.com", "- Staging URL: https://prod.example.com"))
        self.assertIsNone(edit("- Start: npm run dev", "- Start: pnpm dev"))
        text = (Path(cwd) / state).read_text(encoding="utf-8")
        write = lambda content: rg.decide({"tool_name": "Write", "cwd": cwd, "tool_input": {
            "file_path": state, "content": content}})
        self.assertIsNone(write(text + "## Lessons\n- one\n"))  # the scope lines are unchanged
        self.assertIn("scope", write(text.replace("10.0.0.0/24", "0.0.0.0/0")))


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
