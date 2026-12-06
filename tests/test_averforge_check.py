"""Tests for scripts/averforge_check.py: plan check, evidence gate, status, report and doctor."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import averforge_check as wc  # noqa: E402

PRD = """# PRD
| ID | Story | Criteria | Priority |
|---|---|---|---|
| AC-001 | Export | ... | must |
| AC-002 | Search | ... | must |
| NFR-001 | p95 under 300 ms | | |
"""

PLAN = """# Booking
Format: averforge-plan/1
Source PRD: docs/product/prd.md

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status |
|---|---|---|---|---|---|---|
| T1 | Export | backend-engineer | src/export.py, test/test_export.py | AC-001 | A | {s1} |
| T2 | Search | backend-engineer | {t2files} | AC-002 | A | {s2} |
| T3 | Speed | sre-engineer | src/perf.py | {t3sat} | - | todo |

## Verification
- T1: python -m unittest
"""

GOOD_SUMMARY = """Format: averforge-evidence/1
Plan: .averforge/plans/p.md
Task: {task}
Owner: backend-engineer
Satisfies: AC-001
Check: python -m unittest -q -> exit {code}, {passed}/12
Check: ruff check . -> exit 0
Review: code-reviewer {review}; security-reviewer n/a
Fix rounds: {rounds}
Finding tags: {tags}
Open: none
"""


def run(fn, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = fn(*args)
    return code, out.getvalue()


class Project:
    """A throwaway project folder with a PRD, one plan and optional evidence summaries."""

    def __init__(self, s1="todo", s2="todo", t2files="src/search.py", t3sat="NFR-001"):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs/product").mkdir(parents=True)
        (self.root / "docs/product/prd.md").write_text(PRD, encoding="utf-8")
        (self.root / ".averforge/plans").mkdir(parents=True)
        (self.root / ".averforge/plans/p.md").write_text(
            PLAN.format(s1=s1, s2=s2, t2files=t2files, t3sat=t3sat), encoding="utf-8")

    def summary(self, task="T1", code=0, passed=12, review="pass", rounds=0, tags="none"):
        d = self.root / ".averforge/evidence" / task
        d.mkdir(parents=True, exist_ok=True)
        (d / "summary.md").write_text(GOOD_SUMMARY.format(task=task, code=code, passed=passed, review=review,
                                                          rounds=rounds, tags=tags), encoding="utf-8")

    def close(self):
        self.tmp.cleanup()


class PlanCheckTest(unittest.TestCase):
    def test_clean_plan_passes(self):
        p = Project()
        self.addCleanup(p.close)
        self.assertEqual(wc.plan_problems(p.root), [])

    def test_parallel_tasks_sharing_a_file_fail(self):
        p = Project(t2files="src/export.py")
        self.addCleanup(p.close)
        msgs = [m for _, m in wc.plan_problems(p.root)]
        self.assertTrue(any("T1 and T2" in m and "src/export.py" in m for m in msgs), msgs)

    def test_folder_overlaps_file(self):
        p = Project(t2files="src/")
        self.addCleanup(p.close)
        self.assertTrue(any("parallel group A" in m for _, m in wc.plan_problems(p.root)))

    def test_uncovered_criterion_fails(self):
        p = Project(t3sat="-")
        self.addCleanup(p.close)
        self.assertIn("NFR-001 in docs/product/prd.md is not covered by any task",
                      [m for _, m in wc.plan_problems(p.root)])

    def test_cited_adrs_and_checklist_items_must_stand(self):
        p = Project()
        self.addCleanup(p.close)
        plan = p.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace(
            "Source PRD:", "Checklist: API-03, ZZZ-99\nDecisions: docs/adr/0001-db.md, docs/adr/0002-old.md, "
                           "docs/adr/0003-missing.md\nSource PRD:"), encoding="utf-8")
        (p.root / "docs/adr").mkdir(parents=True)
        (p.root / "docs/adr/0001-db.md").write_text("# Use Postgres\n- Status: accepted\n", encoding="utf-8")
        (p.root / "docs/adr/0002-old.md").write_text("# Use Mongo\nStatus: Superseded by 0001\n", encoding="utf-8")
        (p.root / ".averforge/checklist.md").write_text("| API-03 | ... |\n", encoding="utf-8")
        msgs = [m for _, m in wc.plan_problems(p.root)]
        self.assertIn("cites docs/adr/0003-missing.md, which does not exist", msgs)
        self.assertIn("cites docs/adr/0002-old.md, which is superseded, rejected or deprecated", msgs)
        self.assertIn("cites checklist item ZZZ-99, which is not in .averforge/checklist.md", msgs)
        self.assertFalse(any("0001-db" in m or "API-03" in m for m in msgs), msgs)

    def test_adr_status_and_paths_read_carefully(self):
        p = Project(t2files="docs/adr/0009-new.md")  # T2 writes this ADR, so it needn't exist yet
        self.addCleanup(p.close)
        plan = p.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace(
            "Source PRD:", "Decisions: docs/adr/0001-api.md, docs/adr/0002-heading.md, apps/billing/docs/adr/0003-x.md\n"
                           "Source PRD:"), encoding="utf-8")
        (p.root / "docs/adr").mkdir(parents=True)
        (p.root / "docs/adr/0001-api.md").write_text(
            "# Versioning\nStatus: accepted\n\n```yaml\nstatus: deprecated\n```\n", encoding="utf-8")
        (p.root / "docs/adr/0002-heading.md").write_text("# Queue\n\n## Status\n\nSuperseded by 0004\n", encoding="utf-8")
        (p.root / "apps/billing/docs/adr").mkdir(parents=True)
        (p.root / "apps/billing/docs/adr/0003-x.md").write_text("Status: accepted\n", encoding="utf-8")
        msgs = [m for _, m in wc.plan_problems(p.root)]
        self.assertEqual([m for m in msgs if "adr" in m],
                         ["cites docs/adr/0002-heading.md, which is superseded, rejected or deprecated"])

    def test_checklist_ids_fail_without_a_checklist(self):
        p = Project()
        self.addCleanup(p.close)
        plan = p.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("Source PRD:", "Checklist: API-03\nSource PRD:"),
                        encoding="utf-8")
        self.assertIn("cites checklist item API-03, which is not in .averforge/checklist.md",
                      [m for _, m in wc.plan_problems(p.root)])

    def test_superseded_prd_fails(self):
        p = Project()
        self.addCleanup(p.close)
        prd = p.root / "docs/product/prd.md"
        prd.write_text("- Status: superseded    Date: 2026-11-01\n" + PRD, encoding="utf-8")
        self.assertIn("Source PRD docs/product/prd.md is superseded, rejected or deprecated",
                      [m for _, m in wc.plan_problems(p.root)])

    def test_bad_status_fails(self):
        p = Project(s1="finished")
        self.addCleanup(p.close)
        self.assertTrue(any("status 'finished'" in m for _, m in wc.plan_problems(p.root)))


class EvidenceGateTest(unittest.TestCase):
    def test_passing_evidence(self):
        p = Project(s1="done")
        self.addCleanup(p.close)
        p.summary()
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 0, out)

    def test_failed_check_fails(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary(code=1)
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 1)
        self.assertIn("check failed (exit 1)", out)

    def test_partial_pass_fails(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary(passed=11)
        self.assertIn("only 11 of 12 passed", run(wc.cmd_evidence, p.root)[1])

    def test_failed_review_fails(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary(review="fail")
        self.assertIn("code review failed", run(wc.cmd_evidence, p.root)[1])

    def test_done_task_without_evidence_fails(self):
        p = Project(s2="done")
        self.addCleanup(p.close)
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 1)
        self.assertIn("task T2 is marked done but has no evidence summary", out)

    def test_no_averforge_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(wc.cmd_evidence, Path(tmp))[0], 0)
            self.assertEqual(run(wc.cmd_evidence, Path(tmp), True)[0], 1)


class VerifyTest(unittest.TestCase):
    """verify re-runs the state.md check commands, so a fabricated exit code fails it."""
    FAIL = f'"{sys.executable}" -c "import sys; sys.exit(1)"'
    OK = f'"{sys.executable}" -c "pass"'

    def project(self, recorded):
        p = Project(s1="done")
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(
            f"# State\n\n## Check commands\n- Tests: {recorded}\n- Lint:\n\n## Waivers\n", encoding="utf-8")
        p.summary()  # claims exit 0
        return p

    def test_fabricated_exit_code_fails(self):
        p = self.project(self.FAIL)
        self.assertEqual(run(wc.cmd_evidence, p.root)[0], 0)  # the evidence alone looks fine
        code, out = run(wc.cmd_verify, p.root)
        self.assertEqual(code, 1, out)
        self.assertIn("Tests:", out)

    def test_honest_evidence_passes(self):
        p = self.project(self.OK)
        code, out = run(wc.cmd_verify, p.root)
        self.assertEqual(code, 0, out)

    def test_placeholders_skipped_and_backticks_unwrapped(self):
        p = Project()
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(
            f"## Check commands\n- Tests: `{self.OK}` (unit)\n- Lint: none\n- Build: n/a\n- Scan: -\n", encoding="utf-8")
        self.assertEqual(wc.check_commands(p.root), {"Tests": self.OK})

    def test_no_recorded_commands_fails(self):
        p = Project()
        self.addCleanup(p.close)
        self.assertEqual(run(wc.cmd_verify, p.root)[0], 1)


class StatusAndReportTest(unittest.TestCase):
    def test_status_shows_board(self):
        p = Project(s1="done", s2="running")
        self.addCleanup(p.close)
        p.summary()
        code, out = run(wc.cmd_status, p.root)
        self.assertEqual(code, 0)
        self.assertIn("1 todo, 1 running, 1 done", out)
        self.assertIn("T2", out)

    def test_report_flags_recurring_findings(self):
        p = Project()
        self.addCleanup(p.close)
        for t in ("T1", "T2", "T3"):
            p.summary(task=t, rounds=1, tags="simplicity")
        out = run(wc.cmd_report, p.root)[1]
        self.assertIn("PROPOSE  'simplicity' found 3 times", out)
        self.assertIn("backend-engineer", out)

    def test_report_respects_existing_proposal(self):
        p = Project()
        self.addCleanup(p.close)
        for t in ("T1", "T2", "T3"):
            p.summary(task=t, tags="simplicity")
        (p.root / ".averforge/proposals").mkdir()
        (p.root / ".averforge/proposals/x.md").write_text("Status: proposed\nFinding tag: simplicity\n", encoding="utf-8")
        out = run(wc.cmd_report, p.root)[1]
        self.assertNotIn("PROPOSE", out)
        self.assertIn("proposal x.md: proposed", out)


class DoctorTest(unittest.TestCase):
    def test_finds_only_stale_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "package.json").write_text("{}", encoding="utf-8")
            (root / "AGENTS.md").write_text(
                "Run `npm test`. See `package.json`, `src/`, `docs/gone.md`. "
                "Version `v1.2.3`, glob `src/**/*.ts`, placeholder `src/<m>.ts`, URL `https://x.io/a.md`.\n",
                encoding="utf-8")
            found = wc.doctor(root, quiet=True)
            self.assertEqual([ref for _, ref, _ in found], ["docs/gone.md"])


if __name__ == "__main__":
    unittest.main()
