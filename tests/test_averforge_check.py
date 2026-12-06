"""Tests for scripts/averforge_check.py: plan check, evidence gate, status, report and doctor."""
import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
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

    def test_business_rules_cited_must_exist(self):
        p = Project(t3sat="NFR-001, BR-001, BR-002")
        self.addCleanup(p.close)
        msgs = [m for _, m in wc.plan_problems(p.root)]
        self.assertIn("cites business rule BR-001, which is not in docs/domain/rules.md (no such file)", msgs)
        (p.root / "docs/domain").mkdir()
        (p.root / "docs/domain/rules.md").write_text(
            "| BR-ID | Rule | Source | Enforced at | Test |\n|---|---|---|---|---|\n"
            "| BR-001 | A booking can't overlap another | ops policy | src/book.py | tests/test_book.py |\n",
            encoding="utf-8")
        msgs = [m for _, m in wc.plan_problems(p.root)]
        self.assertIn("cites business rule BR-002, which is not in docs/domain/rules.md", msgs)
        self.assertFalse(any("BR-001" in m for m in msgs), msgs)
        self.assertFalse(any("checklist item BR" in m for m in msgs), msgs)

    def test_task_writing_the_rules_file_may_cite_new_rules(self):
        p = Project(t2files="src/search.py, docs/domain/rules.md", t3sat="NFR-001, BR-003")
        self.addCleanup(p.close)
        self.assertFalse(any("BR-003" in m for _, m in wc.plan_problems(p.root)))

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


TDD_PLAN = """# Retry failed payments
Format: averforge-plan/2
Status: executing
Version: 1
Created: 2026-12-05T10:00Z
Approved: v1 2026-12-05T11:00Z

## Requirements
- AC-001 a failed payment is retried once
- AC-002 the failure is logged
- AC-003 the retry is documented

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Tier | Depends |
|---|---|---|---|---|---|---|---|---|
| T1 | Retry | backend-engineer | src/pay.py, tests/test_pay.py | AC-001 | - | done | standard | - |
| T2 | Log | backend-engineer | src/log.py | AC-002 | - | done | standard | T1 |
| T3 | Docs | qa-engineer | tests/test_docs.py, docs/pay.md | AC-003 | - | done | standard | T2 |

## Verification
- T1: python -m unittest tests.test_pay -> all pass
"""

RED = "Red: python -m unittest tests.test_pay -> exit 1, tests.test_pay.RetryTest.test_retries_once\n"
GREEN = "Green: python -m unittest tests.test_pay -> exit 0, 3/3\n"


class TddRecordTest(unittest.TestCase):
    """A code task's evidence records its new test failing first (Red) and passing after (Green)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".averforge/plans").mkdir(parents=True)
        text = TDD_PLAN.replace("Version: 1\n", f"Version: 1 sha256:{wc.plan_fingerprint(TDD_PLAN)}\n")
        (self.root / ".averforge/plans/p.md").write_text(text, encoding="utf-8")
        for task in ("T1", "T2", "T3"):
            self.summary(task, RED + GREEN)

    def summary(self, task, extra="", plan="p.md"):
        d = self.root / ".averforge/evidence" / task
        d.mkdir(parents=True, exist_ok=True)
        body = GOOD_SUMMARY.format(task=task, code=0, passed=12, review="pass", rounds=0, tags="none")
        (d / "summary.md").write_text(body.replace("plans/p.md", f"plans/{plan}") + extra, encoding="utf-8")
        return d

    def evidence(self):
        return run(wc.cmd_evidence, self.root)

    def fails(self, message):
        """The evidence gate exits 1 and reports `message` as a FAIL line, not a warning."""
        code, out = self.evidence()
        self.assertEqual(code, 1, out)
        self.assertTrue(any(l.startswith("FAIL") and message in l for l in out.splitlines()), out)

    def test_red_then_green_passes(self):
        code, out = self.evidence()
        self.assertEqual(code, 0, out)
        self.assertNotIn("Red", out)

    def test_standard_code_task_without_red_fails(self):
        self.summary("T1")
        code, out = self.evidence()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  .averforge/evidence/T1/summary.md: no Red line", out)

    def test_task_without_a_tier_only_warns(self):
        # Code is never Lite in a v2 plan (triage raises it), so only a row with no Tier runs at the default.
        one = TDD_PLAN.split("| T2 |")[0] + "\n## Verification\n- L1: python -m unittest\n"
        one = one.replace("| T1 | Retry", "| L1 | Retry").replace("| done | standard | - |", "| done |  | - |")
        one = one.replace("- AC-002 the failure is logged\n- AC-003 the retry is documented\n", "")
        one = one.replace("Version: 1\n", f"Version: 1 sha256:{wc.plan_fingerprint(one)}\n")
        (self.root / ".averforge/plans/q.md").write_text(one, encoding="utf-8")
        self.summary("L1", plan="q.md")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  .averforge/evidence/L1/summary.md: no Red line", out)

    def test_task_changing_only_tests_and_docs_needs_no_red(self):
        self.summary("T3")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)
        self.assertNotIn("T3/summary.md: no Red", out)

    def test_v1_plan_only_warns(self):
        p = Project(s1="done")
        self.addCleanup(p.close)
        p.summary()
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  .averforge/evidence/T1/summary.md: no Red line", out)

    def test_red_that_passed_fails(self):
        self.summary("T1", RED.replace("exit 1", "exit 0") + GREEN)
        self.fails("the Red run exited 0")

    def test_red_must_name_the_failing_test(self):
        self.summary("T1", "Red: python -m unittest tests.test_pay -> exit 1\n" + GREEN)
        self.fails("the Red line names no failing test")

    def test_unreadable_red_fails(self):
        self.summary("T1", "Red: it failed\n" + GREEN)
        self.fails("can't read Red line 'it failed'")

    def test_green_must_rerun_the_red_command_and_pass(self):
        self.summary("T1", RED)
        self.fails("no Green line")
        self.summary("T1", RED + "Green: python -m unittest -> exit 0\n")
        self.fails("Green re-ran 'python -m unittest', not the Red command")
        self.summary("T1", RED + GREEN.replace("exit 0, 3/3", "exit 1, 2/3"))
        self.fails("the Green run failed (exit 1)")

    def test_placeholder_green_after_a_real_red_fails(self):  # audit: 'Green: n/a' passed
        for value in ("n/a", "none", "-"):
            self.summary("T1", RED + f"Green: {value}\n")
            self.fails("no Green line")

    def test_debug_removal_in_another_file_does_not_cancel(self):  # audit finding
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text("+++ b/src/a.py\n+    print(x)  # averforge-debug\n"
                                      "--- a/src/b.py\n+++ b/src/b.py\n-    print(y)  # averforge-debug\n",
                                      encoding="utf-8")
        self.fails("debug instrumentation (averforge-debug) is still in the change")

    def test_red_not_applicable_needs_a_reason(self):
        self.summary("T1", "Red: n/a\n")
        self.fails("'Red: n/a' needs a reason")
        self.summary("T1", "Red: n/a (refactor; behaviour pinned by the existing suite)\n")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)

    def test_failed_refactor_run_fails(self):
        self.summary("T1", RED + GREEN + "Refactor: python -m unittest -> exit 1, 2/3\n")
        self.fails("the Refactor run failed (exit 1)")
        self.summary("T1", RED + GREEN + "Refactor: none\n")
        self.assertEqual(self.evidence()[0], 0)

    def test_debug_instrumentation_left_in_fails(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text("+++ b/src/pay.py\n+    print('averforge-debug-T1', attempt)\n",
                                      encoding="utf-8")
        code, out = self.evidence()
        self.assertEqual(code, 1, out)
        self.assertIn("T1/diff.patch:2: debug instrumentation (averforge-debug) is still in the change", out)
        (d / "fix-1.patch").write_text("--- a/src/pay.py\n+++ b/src/pay.py\n-    print('averforge-debug-T1', attempt)\n",
                                       encoding="utf-8")
        self.assertEqual(self.evidence()[0], 0)

    def test_red_must_be_specific(self):
        self.summary("T1", "Red: python -m unittest tests.test_pay -> exit 1, 2/3\n" + GREEN)
        self.fails("the Red line names no failing test")
        self.summary("T1", "Red: n/a ( )\n")
        self.fails("'Red: n/a' needs a reason")

    def test_green_is_checked_after_red_not_applicable(self):
        self.summary("T1", "Red: n/a (config only)\nGreen: python -m unittest -> exit 1, 2/3\n")
        self.fails("the Green run failed (exit 1)")

    def test_refactor_counts_are_checked(self):
        self.summary("T1", RED + GREEN + "Refactor: python -m unittest -> exit 0, 2/3\n")
        self.fails("the Refactor run failed (2/3 passed)")

    def test_removed_sql_comment_debug_line_counts_as_removed(self):
        # A removed '-- averforge-debug' SQL line shows in a patch as '--- ...'; only a '---' before '+++' is a header.
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text("+++ b/db/q.sql\n+-- averforge-debug-T1\n", encoding="utf-8")
        (d / "fix-1.patch").write_text("--- a/db/q.sql\n+++ b/db/q.sql\n--- averforge-debug-T1\n", encoding="utf-8")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)

    def test_blank_red_does_not_read_the_next_line(self):
        self.summary("T1", "Red:\n" + GREEN)
        code, out = self.evidence()
        self.assertEqual(code, 1, out)
        self.assertIn("T1/summary.md: no Red line", out)
        self.assertNotIn("can't read Red line 'Green", out)

    def test_tierless_task_uses_the_default_tier(self):
        plan = self.root / ".averforge/plans/p.md"
        text = TDD_PLAN.replace("| Tier | Depends |", "| Depends |").replace("|---|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|")
        for row in ("standard | - |", "standard | T1 |", "standard | T2 |"):
            text = text.replace("| " + row, "| " + row.split(" | ", 1)[1])
        plan.write_text(text.replace("Version: 1\n", f"Version: 1 sha256:{wc.plan_fingerprint(text)}\n"),
                        encoding="utf-8")
        (self.root / ".averforge/state.md").write_text("# State\n- Default tier: standard\n", encoding="utf-8")
        self.summary("T1")
        self.fails("no Red line")

    def test_debug_tag_in_docs_or_the_checker_is_not_instrumentation(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text(
            "+++ b/docs/debugging.md\n+Tag temporary lines `averforge-debug`.\n"
            "+++ b/.averforge-guard/averforge_check.py\n+DEBUG_MARKER = \"averforge-debug\"\n", encoding="utf-8")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)

    def test_fix_patches_apply_in_numeric_order(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text("+++ b/src/pay.py\n+    log('averforge-debug-T1')\n", encoding="utf-8")
        (d / "fix-2.patch").write_text("+++ b/src/pay.py\n+    log('averforge-debug-T1 again')\n", encoding="utf-8")
        (d / "fix-10.patch").write_text("--- a/src/pay.py\n+++ b/src/pay.py\n-    log('averforge-debug-T1')\n"
                                        "-    log('averforge-debug-T1 again')\n", encoding="utf-8")
        self.assertEqual(self.evidence()[0], 0)

    def test_removed_waiver_or_debt_annotation_warns(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text(
            "--- a/src/pay.py\n+++ b/src/pay.py\n-    color: #fff;  /* averforge-allow UI-06: brand */\n"
            "-    retry = 1  # averforge-debt: one retry; upgrade when payments exceed 1k/day\n", encoding="utf-8")
        _, out = self.evidence()
        self.assertIn("T1/summary.md: diff.patch removes 'averforge-allow UI-06' in src/pay.py, and task T1 "
                      "doesn't name it", out)
        self.assertIn("removes 'averforge-debt' in src/pay.py", out)

    def test_moved_or_named_annotation_does_not_warn(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text(
            "--- a/src/pay.py\n+++ b/src/pay.py\n-  a  /* averforge-allow UI-06: brand */\n"
            "+  b  /* averforge-allow UI-06: brand */\n", encoding="utf-8")
        self.assertNotIn("removes", self.evidence()[1])
        plan = self.root / ".averforge/plans/p.md"
        text = TDD_PLAN.replace("| T1 | Retry |", "| T1 | Retry; drop the UI-06 waiver |")
        plan.write_text(text.replace("Version: 1\n", f"Version: 1 sha256:{wc.plan_fingerprint(text)}\n"),
                        encoding="utf-8")
        (d / "diff.patch").write_text("--- a/src/pay.py\n+++ b/src/pay.py\n-  a  /* averforge-allow UI-06: x */\n",
                                      encoding="utf-8")
        self.assertNotIn("removes", self.evidence()[1])

    def test_import_from_a_prototype_fails(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text("+++ b/src/pay.py\n+from prototypes.retry_spike import backoff\n",
                                      encoding="utf-8")
        self.fails("T1/diff.patch:2: src/pay.py imports from prototypes/")
        (d / "diff.patch").write_text("+++ b/web/app.ts\n+import { chart } from '../prototypes/chart/chart';\n"
                                      "+const x = require(\"./prototypes/x\");\n", encoding="utf-8")
        self.fails("T1/diff.patch:2: web/app.ts imports from prototypes/")
        for line in ("+from src.prototypes.spike import f", "+const p = require('./prototypes');"):  # audit
            (d / "diff.patch").write_text(f"+++ b/src/pay.py\n{line}\n", encoding="utf-8")
            self.fails("T1/diff.patch:2: src/pay.py imports from prototypes/")

    def test_prototype_importing_itself_or_docs_naming_it_pass(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diff.patch").write_text(
            "+++ b/prototypes/chart/main.ts\n+import { x } from './x';\n+import y from '../../prototypes/chart/y';\n"
            "+++ b/docs/notes.md\n+We import nothing from prototypes/ in src.\n"
            "+++ b/src/pay.py\n+# the prototypes/ folder is not imported\n+important = 1\n", encoding="utf-8")
        code, out = self.evidence()
        self.assertEqual(code, 0, out)

    def test_diagnosis_is_scanned_for_secrets(self):
        d = self.summary("T1", RED + GREEN + "Diagnosis: token reuse\n")
        (d / "diagnosis.md").write_text("1. header was Bearer abcdefghijklmnopqrstuvwxyz0123456789\n",
                                        encoding="utf-8")
        self.fails("diagnosis.md:1: looks like a bearer token")

    def test_diagnosis_file_without_a_diagnosis_line_warns(self):
        d = self.summary("T1", RED + GREEN)
        (d / "diagnosis.md").write_text("1. off by one in the retry count\n", encoding="utf-8")
        self.assertIn("diagnosis.md lists hypotheses but no Diagnosis line names the confirmed one",
                      self.evidence()[1])
        self.summary("T1", RED + GREEN + "Diagnosis: the retry counter started at 1, not 0\n")
        self.assertNotIn("Diagnosis line", self.evidence()[1])


class EvidenceSecretsTest(unittest.TestCase):
    """Committed evidence (summary.md, diagnosis.md, diff.patch, fix-*.patch) must not carry secrets; personal emails warn.

    Secret-shaped samples are built at run time so this file never holds one literally."""
    SECRETS = {
        "AWS access key": "aws_key = " + "AKIA" + "QWERTYUIOPASDFGH",
        "AWS temporary key": "AWS_ACCESS_KEY_ID=" + "ASIA" + "ZXCVBNMLKJHGFDSA",
        "GitHub token": "token: " + "ghp_" + "a1B2" * 9,
        "JWT": "cookie: " + "eyJ" + "hbGciOiJIUzI1" + ".eyJ" + "zdWIiOiIxMjM0" + "." + "sig",
        "private key": "-----BEGIN " + "RSA PRIVATE KEY-----",
        "bearer token": "Authorization: Bearer " + "9f8e7d6c5b4a" * 3,
        "session cookie": "Set-Cookie: session=" + "Zx81Qp0w" * 3 + "; HttpOnly",
    }

    def project(self, files):
        p = Project(s1="done")
        self.addCleanup(p.close)
        p.summary()
        d = p.root / ".averforge/evidence/T1"
        for name, text in files.items():
            (d / name).parent.mkdir(parents=True, exist_ok=True)
            (d / name).write_text(text, encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    def test_each_secret_kind_fails_without_printing_it(self):
        for kind, line in self.SECRETS.items():
            for name in ("diff.patch", "fix-1.patch"):
                with self.subTest(kind=kind, file=name):
                    code, out = self.project({name: f"+++ b/src/app.py\n@@ -1 +1,2 @@\n+x = 1\n+{line}\n"})
                    self.assertEqual(code, 1, out)
                    self.assertIn(f".averforge/evidence/T1/{name}:4: looks like a {kind}", out)
                    self.assertNotIn(line.split()[-1], out)

    def test_secret_in_the_summary_fails(self):
        p = Project(s1="done")
        self.addCleanup(p.close)
        p.summary()
        f = p.root / ".averforge/evidence/T1/summary.md"
        f.write_text(f.read_text(encoding="utf-8") + "Note: " + self.SECRETS["GitHub token"] + "\n", encoding="utf-8")
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 1)
        self.assertIn("summary.md:12: looks like a GitHub token", out)

    def test_clean_evidence_and_placeholders_pass(self):
        clean = ("+headers = {'Authorization': f'Bearer {token}'}\n+# Authorization: Bearer <token>\n"
                 "+password = os.environ['DB_PASSWORD']\n+aws_key = '" + "AKIA" + "IOSFODNN7EXAMPLE'\n"
                 "+owner = 'test.user@example.com'\n")
        code, out = self.project({"diff.patch": clean, "raw/server.log": self.SECRETS["bearer token"]})
        self.assertEqual(code, 0, out)
        self.assertNotIn("looks like", out)
        self.assertNotIn("email", out)

    def test_personal_email_warns(self):
        code, out = self.project({"diff.patch": "+contact = 'maria.lopez@acme-corp.com'\n"})
        self.assertEqual(code, 0, out)
        self.assertIn("diff.patch:1: an email address (personal data?)", out)
        self.assertNotIn("maria.lopez", out)

    def test_patterns_match_the_risk_gate(self):
        spec = importlib.util.spec_from_file_location("risk_gate", Path(__file__).resolve().parent.parent /
                                                      "hooks" / "risk_gate.py")
        rg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rg)
        self.assertEqual(wc.SECRET_VALUE.pattern, rg.SECRET_VALUE.pattern)


TOKENS = """:root {
  --paper: oklch(98.5% 0.004 200);
  --surface: #ffffff;
  --ink: oklch(24% 0.02 220);
  --muted: {muted};
  --rule: oklch(88% 0.008 210);
  --accent: oklch(45% 0.065 195);
  --accent-ink: var(--surface);
  --focus: oklch(52% 0.08 195);
  --success: oklch(45% 0.11 150);
  --warning: #8a5a00;
  --danger: oklch(48% 0.17 27);
}
@media (prefers-color-scheme: dark) {
  :root { --paper: oklch(18% 0.012 220); --surface: oklch(22% 0.014 220); --ink: oklch(93% 0.008 210);
    --muted: oklch(74% 0.014 215); --accent: oklch(78% 0.09 190); --accent-ink: oklch(18% 0.02 195);
    --focus: oklch(80% 0.11 190); --success: oklch(78% 0.13 150); --warning: oklch(82% 0.12 80);
    --danger: {dark_danger}; }
}
"""


class TokensCheckTest(unittest.TestCase):
    """tokens-check proves a tokens file's text pairs meet 4.5:1 and its focus colour 3:1, in light and dark."""

    def check(self, muted="oklch(46% 0.018 220)", dark_danger="oklch(74% 0.14 25)", brief=True, text=None, args=()):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "web").mkdir()
        (root / "web/tokens.css").write_text(
            text if text is not None else TOKENS.replace("{muted}", muted).replace("{dark_danger}", dark_danger),
            encoding="utf-8")
        if brief:
            (root / "docs/design").mkdir(parents=True)
            (root / "docs/design/brief.md").write_text("Status: accepted\nTokens file: web/tokens.css\n", encoding="utf-8")
        return run(wc.main, ["tokens-check", str(root), *args])

    def test_passing_file_from_the_brief(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("tokens-check: 22 pairs checked (light 11, dark 11), all meet the minimum", out)

    def test_low_contrast_fails_in_either_mode(self):
        code, out = self.check(muted="oklch(70% 0.018 220)")
        self.assertEqual(code, 1)
        self.assertRegex(out, r"FAIL light: --muted on --paper [0-9.]+:1, needs 4\.5:1")
        code, out = self.check(dark_danger="oklch(40% 0.14 25)")
        self.assertEqual(code, 1)
        self.assertRegex(out, r"FAIL dark: --danger on --paper [0-9.]+:1, needs 4\.5:1")

    def test_out_of_gamut_fails(self):
        code, out = self.check(muted="oklch(46% 0.4 150)")
        self.assertEqual(code, 1)
        self.assertIn("FAIL light: --muted oklch(46% 0.4 150) is outside sRGB", out)

    def test_other_token_names_are_not_verified(self):
        code, out = self.check(text=":root { --brand: #123456; --bg: #fff; --accent: #c2610f; --accent-ink: #fff; }\n")
        self.assertEqual(code, 1)
        self.assertIn("contrast not verified", out)
        self.assertNotIn("FAIL", out)  # no guessing what --accent-ink sits on

    def test_dark_first_file_with_a_light_override(self):
        text = (":root { --paper: #111111; --ink: #f5f5f5; }\n"
                "@media (prefers-color-scheme: light) { :root { --paper: #ffffff; --ink: #777777; } }\n")
        code, out = self.check(text=text)
        self.assertEqual(code, 1)
        self.assertIn("FAIL light: --ink on --paper 4.48:1, needs 4.5:1", out)
        self.assertNotIn("FAIL dark", out)

    def test_file_option_and_json(self):
        code, out = self.check(brief=False, args=("--file", "web/tokens.css", "--json"))
        self.assertEqual(code, 0, out)
        data = json.loads(out)
        self.assertEqual(len(data["pairs"]), 22)
        self.assertEqual(data["missing"], [])
        code, out = self.check(brief=False)
        self.assertEqual(code, 1)
        self.assertIn("no tokens file", out)


SCAN_STATE = """# State
## Phase
- Default tier: {tier}
## Check commands
- Tests: python -m unittest -q
- Security scan: {scan}
"""


class SecurityScanGateTest(unittest.TestCase):
    """security-scan: required at Enterprise tier when state.md records a Security scan command."""
    CHECK = "Check: semgrep scan --error -> exit 0\n"

    def project(self, gates, tier="enterprise", scan="semgrep scan --error", checks=""):
        p = Project(s2="done")
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(SCAN_STATE.format(tier=tier, scan=scan), encoding="utf-8")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        text = f.read_text(encoding="utf-8").replace("security-reviewer n/a", "security-reviewer pass")
        f.write_text(text + checks + "".join(f"Gate: {g}\n" for g in gates), encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    def test_required_at_enterprise_when_recorded(self):
        code, out = self.project([])
        self.assertEqual(code, 1, out)
        self.assertIn("no gate security-scan, required at Enterprise tier because state.md records a Security scan", out)
        self.assertEqual(self.project(["security-scan -> pass"], checks=self.CHECK)[0], 0)

    def test_a_pass_needs_the_scan_to_have_run(self):
        code, out = self.project(["security-scan -> pass"])
        self.assertEqual(code, 1)
        self.assertIn("gate security-scan says pass but no 'Check: semgrep scan --error -> exit 0'", out)
        self.assertIn("gate security-scan failed", self.project(["security-scan -> fail"], checks=self.CHECK)[1])

    def test_not_required_below_enterprise_or_without_a_command(self):
        self.assertEqual(self.project([], tier="standard")[0], 0)
        self.assertEqual(self.project([], scan="none")[0], 0)


class ProductionGatesTest(unittest.TestCase):
    """perf-budget and observability: required at Enterprise tier when state.md records their commands."""
    STATE = ("# State\n## Phase\n- Default tier: {tier}\n## Check commands\n- Tests: python -m unittest -q\n"
             "- Perf check: k6 run perf.js\n- Telemetry check: python tools/otel_check.py\n")
    CHECKS = "Check: k6 run perf.js -> exit 0\nCheck: python tools/otel_check.py -> exit 0\n"

    def project(self, gates, tier="enterprise", checks=""):
        p = Project(s2="done")
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(self.STATE.format(tier=tier), encoding="utf-8")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        text = f.read_text(encoding="utf-8").replace("security-reviewer n/a", "security-reviewer pass")
        f.write_text(text + checks + "".join(f"Gate: {g}\n" for g in gates), encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    def test_required_at_enterprise_when_recorded(self):
        code, out = self.project([])
        self.assertEqual(code, 1, out)
        self.assertIn("no gate perf-budget, required at Enterprise tier because state.md records a Perf check", out)
        self.assertIn("no gate observability, required at Enterprise tier because state.md records a Telemetry check",
                      out)
        code, out = self.project(["perf-budget -> pass", "observability -> pass"], checks=self.CHECKS)
        self.assertEqual(code, 0, out)
        self.assertIn("gate perf-budget says pass but no 'Check: k6 run perf.js -> exit 0'",
                      self.project(["perf-budget -> pass", "observability -> pass"])[1])

    def test_not_required_below_enterprise(self):
        self.assertEqual(self.project([], tier="standard")[0], 0)


BOARD_PLAN = """# Board
Format: averforge-plan/1

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Depends |
|---|---|---|---|---|---|---|---|
| T1 | a | backend-engineer | src/a.py | - | - | {t1} | - |
| T2 | b | backend-engineer | src/b.py | - | A | {t2} | T1 |
| T3 | c | frontend-engineer | web/c.ts | - | A | {t3} | T1 |
| T4 | d | backend-engineer | src/d.py | - | - | todo | T2 |
| T5 | e | qa-engineer | tests/e.py | - | B | todo | - |
"""


class BoardFlowTest(unittest.TestCase):
    """plan-check --next (the ready set), the paused status, status --timeline and --graph."""

    def board(self, t1="done", t2="todo", t3="todo"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / ".averforge/plans").mkdir(parents=True)
        (root / ".averforge/plans/b.md").write_text(BOARD_PLAN.format(t1=t1, t2=t2, t3=t3), encoding="utf-8")
        return root

    def test_ready_set(self):
        out = run(wc.main, ["plan-check", str(self.board()), "--next"])[1]
        self.assertIn("NEXT  .averforge/plans/b.md: T2, T3 (group A)", out)  # T4 waits for T2; T5 is another group
        out = run(wc.main, ["plan-check", str(self.board(t2="running")), "--next"])[1]
        self.assertIn("NEXT  .averforge/plans/b.md: T3 (group A)", out)  # only the running group may add tasks
        out = run(wc.main, ["plan-check", str(self.board(t1="running", t2="todo")), "--next"])[1]
        self.assertIn("NEXT  .averforge/plans/b.md: none ready", out)  # T1 runs alone
        out = run(wc.main, ["plan-check", str(self.board(t1="todo")), "--next"])[1]
        self.assertIn("NEXT  .averforge/plans/b.md: T1 (alone)", out)

    def test_ready_set_keeps_the_four_builder_cap(self):
        rows = "".join(f"| G{i} | g | backend-engineer | src/g{i}.py | - | A | todo | - |\n" for i in range(6))
        root = self.board()
        plan = root / ".averforge/plans/b.md"
        plan.write_text(BOARD_PLAN.split("| T1 |")[0] + rows, encoding="utf-8")
        self.assertIn("NEXT  .averforge/plans/b.md: G0, G1, G2, G3 (group A)",
                      run(wc.main, ["plan-check", str(root), "--next"])[1])

    def test_paused_is_a_status_and_keeps_the_fingerprint(self):
        root = self.board(t2="paused")
        self.assertEqual(wc.plan_problems(root), [])
        text = BOARD_PLAN.format(t1="done", t2="todo", t3="todo")
        self.assertEqual(wc.plan_fingerprint(text), wc.plan_fingerprint(text.replace("| A | todo | T1 |\n| T3",
                                                                                     "| A | paused | T1 |\n| T3")))
        self.assertIn("NEXT  .averforge/plans/b.md: T3 (group A)",
                      run(wc.main, ["plan-check", str(root), "--next"])[1])  # a paused task isn't started again

    def test_timeline_from_events(self):
        root = self.board()
        rel = ".averforge/plans/b.md"
        events = [("2026-12-05T10:00:00+00:00", "started", "T1", "sonnet"), ("2026-12-05T10:20:00+00:00", "failed", "T1", None),
                  ("2026-12-05T10:21:00+00:00", "retried", "T1", "sonnet"),
                  ("2026-12-05T10:30:00+00:00", "reassigned", "T1", "opus"), ("2026-12-05T10:50:00+00:00", "done", "T1", None),
                  ("2026-12-05T11:00:00+00:00", "started", "T2", "sonnet")]
        (root / ".averforge/events.jsonl").write_text("".join(json.dumps(
            {"time": t, "type": k, "plan": rel, "task": i, **({"model": m} if m else {})}) + "\n" for t, k, i, m in events),
            encoding="utf-8")
        out = run(wc.main, ["status", str(root), "--timeline"])[1]
        self.assertRegex(out, r"T1\s+2026-12-05 10:00\s+2026-12-05 10:50\s+50 min\s+1\s+1\s+opus, sonnet")
        self.assertRegex(out, r"T2\s+2026-12-05 11:00\s+-\s+-\s+0\s+0\s+sonnet")

    def test_graph_is_mermaid(self):
        root = self.board()
        out = run(wc.main, ["status", str(root), "--graph"])[1]
        self.assertIn("graph TD", out)
        for edge in ("T1 --> T2", "T1 --> T3", "T2 --> T4", "coordinator -->|backend-engineer| T2",
                     "coordinator -->|qa-engineer| T5"):
            self.assertIn(edge, out)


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


PLAN_V2 = """# Retry failed payments
Format: averforge-plan/2
Status: {state}
Version: {version}
Created: 2026-12-05T10:00Z
Approved: {approved}

## Objective and scope
Retry a failed payment once.

## Requirements
- AC-001 a failed payment is retried once
- AC-002 the failure is logged

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Depends |
|---|---|---|---|---|---|---|---|
| T1 | Retry | backend-engineer | src/pay.py, tests/test_pay.py | AC-001 | - | {s1} | - |
| T2 | Log | backend-engineer | src/log.py | AC-002 | - | {s2} | T1 |

## Verification
- T1: python -m unittest tests.test_pay -> all pass

## Revisions
- v1 2026-12-05T10:00Z: first draft
"""


class PlanApprovalTest(unittest.TestCase):
    """averforge-plan/2: tasks start only under an approval of the plan's current version and content."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".averforge/plans").mkdir(parents=True)
        self.path = self.root / ".averforge/plans/2026-12-05-retry.md"

    def write(self, state="reviewing", version=1, approved="-", s1="todo", s2="todo", stamp=True, body=None):
        """Write the plan; with `stamp`, record the fingerprint of what was written, as the coordinator does."""
        text = body or PLAN_V2.format(state=state, version=version, approved=approved, s1=s1, s2=s2)
        if stamp:
            text = text.replace(f"Version: {version}\n", f"Version: {version} sha256:{wc.plan_fingerprint(text)}\n")
        self.path.write_text(text, encoding="utf-8")
        return text

    def edit(self, old, new):
        self.path.write_text(self.path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def problems(self):
        return [m for _, m in wc.plan_problems(self.root)]

    def test_plan_under_review_passes_and_reports_its_state(self):
        self.write()
        self.assertEqual(self.problems(), [])
        code, out = run(wc.cmd_plan_check, self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("v1 reviewing", out)
        self.assertIn("2 task(s), 3 file(s), 1 dependency, approval: none", out)

    def test_execution_cannot_begin_without_approval(self):
        self.write(s1="running")
        self.assertIn("T1 left todo, but v1 has no approval", self.problems())

    def test_approved_plan_may_execute(self):
        self.write(state="executing", approved="v1 2026-12-05T11:00Z", s1="done", s2="running")
        self.assertEqual(self.problems(), [])
        self.assertIn("approval: v1 current", run(wc.cmd_plan_check, self.root)[1])

    def test_pre_approval_in_a_run_with_no_human_covers_v1_only(self):
        self.write(state="executing", approved="v1 2026-12-05T11:00Z (pre-approved in the request)", s1="running")
        self.assertEqual(self.problems(), [])
        spec = importlib.util.spec_from_file_location("risk_gate", Path(__file__).resolve().parent.parent /
                                                      "hooks" / "risk_gate.py")
        rg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rg)
        rg.check_approval(self.path.read_text(encoding="utf-8"))  # raises if the hook reads it differently
        self.write(state="executing", version=2, approved="v1 2026-12-05T11:00Z (pre-approved in the request)",
                   s1="running")
        self.assertIn("T1 left todo, but the approval is for v1, not the current v2", self.problems())

    def test_board_and_log_updates_keep_the_approval(self):
        self.write(state="approved", approved="v1 2026-12-05T11:00Z")
        self.edit("| todo | T1 |", "| review | T1 |")
        self.edit("Status: approved", "Status: executing")
        self.edit("- v1 2026-12-05T10:00Z: first draft", "- v1 2026-12-05T10:00Z: first draft\n- note: T2 renamed a var")
        self.edit("\n## Verification", "\n\n\n## Verification")
        self.assertEqual(self.problems(), [])

    def test_substantive_edit_after_approval_makes_it_stale(self):
        self.write(state="executing", approved="v1 2026-12-05T11:00Z", s1="running")
        self.edit("| T1 | Retry |", "| T1 | Retry twice |")
        msgs = self.problems()
        self.assertTrue(any("T1 left todo, but the plan changed after v1 was approved" in m for m in msgs), msgs)
        self.assertTrue(any(m.startswith("Status is executing, but") for m in msgs), msgs)

    def test_old_approval_cannot_authorise_a_newer_version(self):
        self.write(state="approved", version=2, approved="v1 2026-12-05T11:00Z", s1="running")
        msgs = self.problems()
        self.assertIn("T1 left todo, but the approval is for v1, not the current v2", msgs)

    def test_manual_edit_before_approval_is_reported(self):
        self.write()
        self.edit("Retry a failed payment once.", "Retry a failed payment up to three times.")
        self.assertEqual(self.problems(), [])  # not a failure while it's under review ...
        out = run(wc.cmd_plan_check, self.root)[1]
        self.assertIn("NOTE", out)  # ... but the coordinator sees it before taking an approval
        self.assertIn("changed since v1 was presented", out)

    def test_rejected_plan_cannot_execute(self):
        self.write(state="rejected")
        self.assertEqual(self.problems(), [])
        self.write(state="rejected", approved="v1 2026-12-05T11:00Z", s1="running")
        self.assertIn("the plan is rejected, but T1 left todo", self.problems())

    def test_invalid_plan_fails_even_when_approved(self):
        self.write(state="approved", approved="v1 2026-12-05T11:00Z")
        self.edit("| AC-002 |", "| - |")  # AC-002 loses its task; the approval is now stale too
        msgs = self.problems()
        self.assertIn("AC-002 in ## Requirements is not covered by any task", msgs)
        self.assertTrue(any("Status is approved, but the plan changed" in m for m in msgs), msgs)

    def test_states_versions_and_fingerprints_are_required(self):
        self.write(state="pending")
        self.assertTrue(any("Status 'pending' is not one of" in m for m in self.problems()))
        self.write(stamp=False)
        self.assertTrue(any("records no fingerprint" in m for m in self.problems()))
        self.write(state="draft", stamp=False)
        self.assertEqual(self.problems(), [])
        self.write(body=PLAN_V2.format(state="draft", version=1, approved="-", s1="todo", s2="todo")
                   .replace("Version: 1\n", ""))
        self.assertIn("no 'Version: <n> sha256:<fingerprint>' line", self.problems())

    def test_completed_needs_every_task_done(self):
        self.write(state="completed", approved="v1 2026-12-05T11:00Z", s1="done", s2="blocked")
        self.assertIn("Status is completed, but not every task is done", self.problems())

    def test_dependencies_and_ids(self):
        self.write()
        self.edit("| - | todo | - |", "| - | todo | T2 |")  # T1 -> T2 -> T1
        self.assertTrue(any("cycle: T1 -> T2 -> T1" in m for m in self.problems()), self.problems())
        self.write()
        self.edit("| T1 | Retry |", "| T9 | Retry |")
        self.assertIn("task T2 depends on T1, which is not another task in this plan", self.problems())
        self.write()
        self.edit("| T2 | Log |", "| T1 | Log |")
        self.assertIn("task ID T1 is used more than once", self.problems())
        self.write()
        self.edit("| AC-001 | - |", "| AC-001 | A |")
        self.edit("| AC-002 | - |", "| AC-002 | A |")
        self.assertIn("task T2 depends on T1, but both run in parallel group A", self.problems())

    def test_evidence_gate_fails_a_done_task_of_an_unapproved_plan(self):
        self.write(s1="done")
        code, out = run(wc.cmd_evidence, self.root)
        self.assertEqual(code, 1)
        self.assertIn("v1 has no approval", out)

    def test_status_recovers_the_plan_state_from_the_file(self):
        self.write(state="revising", version=3)
        out = run(wc.cmd_status, self.root)[1]
        self.assertIn("2026-12-05-retry.md [v3 revising]: 2 todo", out)

    def test_v1_plans_are_unchanged(self):
        p = Project(s1="running")
        self.addCleanup(p.close)
        self.assertEqual(wc.plan_problems(p.root), [])
        self.assertNotIn("PLAN", run(wc.cmd_plan_check, p.root)[1])

    def test_risk_gate_computes_the_same_fingerprint(self):
        spec = importlib.util.spec_from_file_location("risk_gate", Path(__file__).resolve().parent.parent /
                                                      "hooks" / "risk_gate.py")
        rg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rg)
        text = PLAN_V2.format(state="approved", version=4, approved="v4", s1="todo", s2="done") + "\r\n| x |  y |\n"
        self.assertEqual(rg.plan_fingerprint(text), wc.plan_fingerprint(text))
        self.assertEqual(rg.PLAN_META.pattern, wc.PLAN_META.pattern)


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

    def add_diff(self, p, task, line):
        f = p.root / ".averforge/evidence" / task / "summary.md"
        f.write_text(f.read_text(encoding="utf-8") + line + "\n", encoding="utf-8")

    def test_report_sums_measured_diff_lines_only(self):
        p = Project()
        self.addCleanup(p.close)
        for t in ("T1", "T2", "T3"):
            p.summary(task=t)
        self.add_diff(p, "T1", "Diff: 3 files, +120/-45")
        self.add_diff(p, "T2", "Diff: 1 file, +8/-0")
        out = run(wc.cmd_report, p.root)[1]
        self.assertIn("Diff: 2 of 3 tasks recorded, 4 files, +128/-45 lines", out)
        for word in ("saved", "saving", "estimate"):  # measured totals only, never projected savings
            self.assertNotIn(word, out.lower())
        self.assertEqual(wc.evidence_problems(p.root)[0], [])

    def test_unreadable_diff_line_warns(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary()
        self.add_diff(p, "T1", "Diff: about forty lines")
        errors, warnings = wc.evidence_problems(p.root)
        self.assertTrue(any("can't read Diff" in w for w in warnings), warnings)
        self.assertNotIn("Diff:", run(wc.cmd_report, p.root)[1])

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

    def test_notes_missing_state_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".averforge").mkdir()
            (root / ".averforge/state.md").write_text("# State\n## Product\n## Phase\n", encoding="utf-8")
            code, out = run(wc.doctor, root)
            self.assertIn("## Check commands", out)  # a 1.x project upgraded to a version with more sections
            self.assertIn("## Lessons", out)
            self.assertEqual(code, [])  # a note, not a failure: CI keeps passing until the user adds them


class TriageTest(unittest.TestCase):
    """The floor tier for a change: rules only raise it, and each raise names its rule."""
    LITE = ["README.md", "docs/guide.md", "tests/test_a.py", "src/app.test.ts", "web/src/a.spec.tsx", "styles/main.css",
            "locales/fr/messages.po", "public/logo.svg", "CHANGELOG.md", "pkg/thing_test.go",
            "styles/tokens.css"]  # design tokens are styles, not auth tokens
    STANDARD = ["src/orders/service.py", "web/src/App.tsx", "lib/format.ts", "cmd/server/main.go", "api/catalog/routes.py",
                "src/components/Button.tsx", "app/models/order.rb", ".gitignore", "src/components/Author.tsx",
                "src/keyboard/shortcuts.ts"]
    ENTERPRISE = ["src/authz/policy.py", "billing_v2.py", ".github/workflows/ci.yml", "src/auth/login.ts",
                  "app/api/webhooks/stripe.ts", "migrations/0007_add_index.sql", "db/migrate/20260101_users.rb",
                  "prisma/schema.prisma", "infra/main.tf", "Dockerfile", "docker-compose.yml", "package.json",
                  "pnpm-lock.yaml", "requirements.txt", "go.mod", "src/tenancy/scope.py", "lib/session_store.py",
                  "src/uploads/handler.ts", "config/secrets.yaml", ".env.example", "src/llm/client.py",
                  "src/ai/summarise.ts", "app/payments/refund.py", "services/rbac.go", "src/crypto/box.ts",
                  "certs/dev.pem", "src/privacy/export.py", "vercel.json", ".claude/settings.json", "fly.toml",
                  "deploy/k8s.yaml", "src/roles/admin.py",
                  # names that don't say "auth" but are
                  "src/perms/check.go", "src/policies/report_policy.py", "app/guards/admin.guard.ts", "lib/csrf.ts",
                  "src/admin/users.py", "src/impersonation.py", "lib/sanitize_html.ts", "server/middleware/user.ts",
                  "src/api/keys.ts", "app/models/api_key.rb", ".github/dependabot.yml", "src/signing/jwks.ts",
                  "src/otp/totp.py", "src/mfa/setup.ts"]

    def tier(self, paths, **kw):
        return wc.triage(paths, **kw)[0]

    def test_single_paths(self):
        for p in self.LITE:
            self.assertEqual(self.tier([p]), "lite", p)
        for p in self.STANDARD:
            self.assertEqual(self.tier([p]), "standard", p)
        for p in self.ENTERPRISE:
            self.assertEqual(self.tier([p]), "enterprise", p)
        self.assertEqual(self.tier(["./src/auth/x.py"]), "enterprise")
        self.assertEqual(self.tier(["src\\Payments\\x.cs"]), "enterprise")  # Windows separators, any case

    def test_size_and_shape_raise_to_standard(self):
        self.assertEqual(self.tier(["docs/a.md", "docs/b.md", "docs/c.md"]), "lite")
        self.assertEqual(self.tier(["docs/a.md", "docs/b.md", "docs/c.md", "docs/d.md"]), "standard")
        self.assertEqual(self.tier(["docs/a.md"], lines=401), "standard")
        self.assertEqual(self.tier(["docs/a.md"], tasks=2), "standard")
        tier, why = wc.triage([])
        self.assertEqual(tier, "standard")  # nothing known: never Lite
        self.assertIn("no changed files", why[0])

    def test_sensitive_diff_lines(self):
        for added in ("token = request.headers['Authorization']", "password_hash = hash(pw)", "subprocess.run(cmd)",
                      "el.innerHTML = html", "stripe.Refund.create(x)", "tenant_id = 3", "verify_signature(b)"):
            self.assertEqual(self.tier(["src/util.py"], added=added), "enterprise", added)
        self.assertEqual(self.tier(["src/util.py"], added="return a + b"), "standard")

    def test_phase_mode_and_default(self):
        self.assertEqual(self.tier(["docs/a.md"], phase=4), "enterprise")
        self.assertEqual(self.tier(["docs/a.md"], phase=3), "lite")
        self.assertEqual(self.tier(["docs/a.md"], mode="launch"), "enterprise")
        self.assertEqual(self.tier(["docs/a.md"], default="standard"), "standard")
        self.assertEqual(self.tier(["src/auth/a.py"], default="standard"), "enterprise")  # default is a floor only

    def test_coordinator_files_ignored(self):
        self.assertEqual(self.tier(["docs/a.md", ".averforge/evidence/T1/summary.md", ".averforge/state.md",
                                    ".averforge/plans/p.md"]), "lite")

    def test_cli_paths_task_and_git(self):
        p = Project()
        try:
            (p.root / ".averforge/state.md").write_text("## Phase\n- Current phase: P2 Build\n", encoding="utf-8")
            code, out = run(wc.main, ["triage", str(p.root), "--paths", "docs/a.md"])
            self.assertEqual(code, 0)
            self.assertIn("Tier: lite", out)
            code, out = run(wc.main, ["triage", str(p.root), "--task", "T3"])  # src/perf.py in a 3-task plan
            self.assertIn("Tier: standard", out)
            self.assertIn("the plan has 3 tasks", out)
            code, out = run(wc.main, ["triage", str(p.root), "--task", "T9"])
            self.assertEqual(code, 2)
            code, out = run(wc.main, ["triage", str(p.root)])
            self.assertEqual(code, 2)  # not a git repository and no paths
            if wc.git(p.root, "init", "-q") is not None:  # untracked files in a repository with no commits yet
                (p.root / "src").mkdir()
                (p.root / "src" / "billing.py").write_text("x = 1\n", encoding="utf-8")
                code, out = run(wc.main, ["triage", str(p.root)])
                self.assertIn("Tier: enterprise", out)
                self.assertIn("src/billing.py", out)
        finally:
            p.close()


class TriageGitTest(unittest.TestCase):
    def test_prose_about_passwords_stays_lite_but_code_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            if wc.git(root, "init", "-q") is None:
                self.skipTest("git is not available")
            (root / "README.md").write_text("Reset your password from the session menu.\n", encoding="utf-8")
            self.assertIn("Tier: lite", run(wc.main, ["triage", tmp])[1])
            (root / "tests").mkdir()
            (root / "tests" / "test_x.py").write_text("password = 'x'\n", encoding="utf-8")
            out = run(wc.main, ["triage", tmp])[1]
            self.assertIn("Tier: enterprise", out)
            self.assertIn("the added lines mention 'passw'", out)


class TierInPlansTest(unittest.TestCase):
    TIERED = PLAN.replace("| Parallel | Status |\n|---|---|---|---|---|---|---|",
                          "| Parallel | Status | Tier |\n|---|---|---|---|---|---|---|---|")

    def project(self, t1="standard", t2="standard", t3="standard"):
        p = Project()
        text = self.TIERED.format(s1="todo", s2="todo", t2files="src/search.py", t3sat="NFR-001")
        rows = text.splitlines()
        for i, (tid, tier) in enumerate((("T1", t1), ("T2", t2), ("T3", t3))):
            j = next(k for k, r in enumerate(rows) if r.startswith(f"| {tid} |"))
            rows[j] += f" {tier} |"
        (p.root / ".averforge/plans/p.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
        return p

    def test_plan_without_tier_column_still_passes(self):
        p = Project()
        try:
            self.assertEqual(run(wc.cmd_plan_check, p.root)[0], 0)
        finally:
            p.close()

    def test_tier_at_or_above_floor_passes(self):
        p = self.project(t1="enterprise")
        try:
            code, out = run(wc.cmd_plan_check, p.root)
            self.assertEqual(code, 0, out)
        finally:
            p.close()

    def test_tier_below_floor_fails(self):
        p = self.project(t2="lite")  # application code in a 3-task plan needs standard
        try:
            code, out = run(wc.cmd_plan_check, p.root)
            self.assertEqual(code, 1)
            self.assertIn("task T2: tier lite is below the standard floor", out)
        finally:
            p.close()

    def test_unknown_tier_fails(self):
        p = self.project(t3="gold")
        try:
            self.assertIn("tier 'gold' is not one of", run(wc.cmd_plan_check, p.root)[1])
        finally:
            p.close()

    def test_enterprise_task_needs_security_verdict(self):
        p = self.project(t1="enterprise")
        try:
            p.summary("T1")  # GOOD_SUMMARY says security-reviewer n/a
            code, out = run(wc.cmd_evidence, p.root)
            self.assertEqual(code, 1)
            self.assertIn("Enterprise tier but has no security-reviewer verdict", out)
        finally:
            p.close()



def adr(status="accepted", supersedes="none", superseded_by="none", decision="Use PostgreSQL."):
    return (f"# ADR\nStatus: {status}\nDate: 2026-01-01\nSupersedes: {supersedes}\nSuperseded by: {superseded_by}\n\n"
            f"## Decision\n{decision}\n")


class AdrCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "docs/adr").mkdir(parents=True)

    def write(self, name, text):
        (self.root / "docs/adr" / name).write_text(text, encoding="utf-8")

    def problems(self, base=None):
        return wc.adr_problems(self.root, base)[0]

    def test_clean_supersede_chain_passes(self):
        self.write("0001-db.md", adr("superseded", superseded_by="ADR-0002"))
        self.write("0002-db.md", adr("accepted", supersedes="ADR-0001", decision="Use MySQL."))
        self.write("README.md", "# Index\n")
        self.assertEqual(self.problems(), [])
        self.assertEqual(run(wc.main, ["adr-check", str(self.root)])[0], 0)

    def test_yaml_frontmatter_style_is_read(self):
        self.write("0001-a.md", "---\nstatus: superseded\nsuperseded_by: [2]\n---\n# A\n")
        self.write("0002-b.md", "---\nstatus: accepted\nsupersedes: [1]\n---\n# B\n")
        self.assertEqual(self.problems(), [])

    def test_each_structural_failure(self):
        self.write("0001-a.md", adr("superseded"))                          # names no successor
        self.write("0002-b.md", adr("approved"))                            # not a status
        self.write("0002-c.md", adr())                                      # duplicate number
        self.write("0003-d.md", adr(superseded_by="0009"))                  # successor missing
        self.write("0004-e.md", adr(supersedes="0005"))                     # 0005 isn't marked superseded
        self.write("0005-f.md", adr())
        found = "\n".join(self.problems())
        for text in ("0001-a.md: superseded, but doesn't name", "status 'approved'", "number 0002 is also used",
                     "superseded by 0009, which doesn't exist", "0004-e.md: supersedes 0005-f.md, which isn't marked"):
            self.assertIn(text, found)

    def test_legacy_adr_without_status_is_noted_not_failed(self):
        self.write("0001-old.md", "# Use Postgres\nWe chose Postgres.\n")
        problems, notes = wc.adr_problems(self.root)
        self.assertEqual(problems, [])
        self.assertIn("legacy ADR", notes[0])

    def fake_git(self, base_files):
        def git(root, *args):
            if args[0] == "ls-tree":
                return "\n".join(f"docs/adr/{n}" for n in base_files)
            if args[0] == "show":
                return base_files[args[1].split(":", 1)[1].rsplit("/", 1)[1]]
            return None
        return mock.patch.object(wc, "git", git)

    def test_accepted_adr_may_only_change_status_and_successor(self):
        self.write("0001-db.md", adr("superseded", superseded_by="0002"))
        self.write("0002-db.md", adr("accepted", supersedes="0001", decision="Use MySQL."))
        with self.fake_git({"0001-db.md": adr()}):
            self.assertEqual(self.problems(base="main"), [])
        self.write("0001-db.md", adr(decision="Use MySQL."))                # rewritten in place
        with self.fake_git({"0001-db.md": adr()}):
            self.assertIn("its text changed", "\n".join(self.problems(base="main")))
        (self.root / "docs/adr/0001-db.md").unlink()
        with self.fake_git({"0001-db.md": adr()}):
            self.assertIn("has been deleted", "\n".join(self.problems(base="main")))

    def test_proposed_adr_may_be_edited(self):
        self.write("0001-db.md", adr("proposed", decision="Use MySQL."))
        with self.fake_git({"0001-db.md": adr("proposed")}):
            self.assertEqual(self.problems(base="main"), [])

    def test_unreadable_base_fails(self):
        with mock.patch.object(wc, "git", lambda root, *a: None):
            self.assertIn("can't read docs/adr at main", "\n".join(self.problems(base="main")))


class SetupCheckTest(unittest.TestCase):
    """setup-check shows what the guardrails need before anything is installed."""

    def run_check(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = wc.main(["setup-check", *args])
        return code, out.getvalue()

    def test_all_met_in_this_repository(self):
        with mock.patch.object(wc.subprocess, "run", return_value=mock.Mock(stdout="git version 2.45.0", stderr="")):
            code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"git\s+2\.45\.0\s+ok")

    def test_missing_git_is_named_not_installed(self):
        with mock.patch.object(wc.subprocess, "run", side_effect=FileNotFoundError):
            code, out = self.run_check("guard")
        self.assertEqual(code, 1)
        self.assertIn("MISSING (install git)", out)

    def test_unknown_add_on(self):
        self.assertEqual(self.run_check("nope")[0], 2)


def fake_git(answers):
    """A stand-in for wc.git: the first answer whose key starts the argument list, else ''."""
    def git(root, *args):
        for key, value in answers.items():
            if args[:len(key)] == key:
                return value
        return ""
    return git


class CodemapTest(unittest.TestCase):
    MAP = "# Codemap\nFormat: averforge-codemap/1\nCommit: abc1234def\n\n## Modules\n- src/: app\n"

    def state(self, text, answers):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            if text is not None:
                (root / ".averforge").mkdir()
                (root / ".averforge/codemap.md").write_text(text, encoding="utf-8")
            with mock.patch.object(wc, "git", fake_git(answers)):
                return wc.codemap_state(root)

    def test_missing(self):
        self.assertEqual(self.state(None, {})[0], "missing")

    def test_fresh_ignores_averforge_files(self):
        changed = "src/a.py\n" + "".join(f".averforge/evidence/T{i}/summary.md\n" for i in range(30))
        state, why = self.state(self.MAP, {("diff",): changed, ("ls-files",): "src/new.py\n"})
        self.assertEqual(state, "fresh", why)
        self.assertIn("2 files changed", why)

    def test_stale_after_many_changes(self):
        changed = "".join(f"src/m{i}.py\n" for i in range(21))
        state, why = self.state(self.MAP, {("diff",): changed})
        self.assertEqual(state, "stale")
        self.assertIn("21 files changed", why)

    def test_stale_without_commit_format_or_known_commit(self):
        self.assertIn("Commit", self.state(self.MAP.replace("Commit: abc1234def\n", ""), {})[1])
        self.assertIn("Format", self.state(self.MAP.replace("Format", "Formt"), {})[1])
        self.assertIn("not in this repository", self.state(self.MAP, {("cat-file",): None})[1])
        self.assertIn("8,000 bytes", self.state(self.MAP + "x" * 8_000, {})[1])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(wc.main, ["codemap-check", tmp])[0], 1)


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.addCleanup(self.p.close)
        self.p.summary("T1")
        (self.p.root / "tests").mkdir()
        (self.p.root / "tests/test_export.py").write_text("def test_export():  # AC-001\n    pass\n", encoding="utf-8")

    def rows(self):
        with mock.patch.object(wc, "git", lambda root, *a: None):  # not a git repository: walk the folder
            return {r[0]: r for r in wc.trace_rows(self.p.root)}

    def test_links_tasks_evidence_and_tests(self):
        rows = self.rows()
        self.assertEqual(sorted(rows), ["AC-001", "AC-002", "NFR-001"])
        _, design, tasks, evidence, tests, gaps = rows["AC-001"]
        self.assertEqual((tasks, evidence, tests, gaps), (["T1"], [("T1", True)], ["tests/test_export.py"], []))
        self.assertEqual(rows["AC-002"][5], ["no passing evidence", "no test names it"])

    def test_design_gap_only_once_there_is_an_hld(self):
        self.assertNotIn("no design", self.rows()["NFR-001"][5])
        (self.p.root / "docs/architecture").mkdir(parents=True)
        (self.p.root / "docs/architecture/hld.md").write_text("| AC-001 | cache | load test |\n", encoding="utf-8")
        rows = self.rows()
        self.assertEqual(rows["AC-001"][1], ["docs/architecture/hld.md"])
        self.assertIn("no design", rows["NFR-001"][5])

    def test_business_rules_are_traced(self):
        (self.p.root / "docs/domain").mkdir(parents=True)
        (self.p.root / "docs/domain/rules.md").write_text("| BR-001 | No overlaps | ops | src/book.py | |\n",
                                                          encoding="utf-8")
        rows = self.rows()
        self.assertIn("BR-001", rows)
        self.assertEqual(rows["BR-001"][5], ["no task", "no passing evidence", "no test names it"])

    def test_failed_evidence_is_not_passing(self):
        self.p.summary("T1", code=1)
        self.assertEqual(self.rows()["AC-001"][5], ["no passing evidence"])

    def test_strict_fails_on_gaps_and_report_lists_them(self):
        with mock.patch.object(wc, "git", lambda root, *a: None):
            self.assertEqual(run(wc.main, ["trace", str(self.p.root)])[0], 0)
            code, out = run(wc.main, ["trace", str(self.p.root), "--strict"])
            self.assertEqual(code, 1)
            self.assertIn("GAP: no passing evidence, no test names it", out)
            self.assertIn("TRACE    AC-002", run(wc.main, ["report", str(self.p.root)])[1])


class DriftTest(unittest.TestCase):
    DOC = ("# As-is\nFormat: averforge-asis/1\n{commit}\n- Orders live in `src/app.py:2` and `src/app.py:50`.\n"
           "- Old: src/gone.py:1. Not paths: api.example.com:443, 10:30, https://x.org/a.py:3\n")

    def notes(self, commit="", answers=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/app.py").write_text("a\nb\nc\n", encoding="utf-8")
            (root / "docs/architecture").mkdir(parents=True)
            (root / "docs/architecture/as-is.md").write_text(self.DOC.format(commit=commit), encoding="utf-8")
            git = fake_git(answers) if answers is not None else (lambda root, *a: None)
            with mock.patch.object(wc, "git", git):
                return wc.drift(root)

    def test_unresolved_citations(self):
        notes = self.notes()
        self.assertEqual(len(notes), 1, notes)
        self.assertIn("1 of 3 citations resolve", notes[0])
        self.assertIn("src/app.py:50 (past the end)", notes[0])
        self.assertIn("src/gone.py (no such file)", notes[0])

    def test_cited_files_changed_since_commit(self):
        notes = self.notes("Commit: abc1234def", {("diff",): "src/app.py\n"})
        self.assertTrue(any("1 cited file(s) changed since its Commit abc1234def" in n for n in notes), notes)
        self.assertFalse(any("changed since" in n for n in self.notes("Commit: abc1234def", {("diff",): ""})))
        notes = self.notes("Commit: abc1234def", {("diff",): None})
        self.assertTrue(any("is not in this repository" in n for n in notes), notes)

    def test_doctor_reports_drift_as_notes_not_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "docs/adr").mkdir(parents=True)
            (Path(tmp) / "docs/adr/0001-x.md").write_text("Status: accepted\nSee `src/missing.py:3`.\n", encoding="utf-8")
            code, out = run(wc.main, ["doctor", tmp])
            self.assertEqual(code, 0)
            self.assertIn("NOTE    docs/adr/0001-x.md: 0 of 1 citations resolve", out)


GATE_STATE = """# State
## Phase
- Default tier: {tier}
## Stack
- API contract: api/openapi.yaml
- Migrations: migrations/
## Check commands
- Tests: python -m unittest -q
- Contract lint: spectral lint api/openapi.yaml
- Breaking-change check: oasdiff breaking origin/main api/openapi.yaml
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
| W-01 | v2 of the export API | product owner | 2027-01-01 |
"""


class GateTest(unittest.TestCase):
    """Gate lines: pass, fail, not-assessed, n/a (reason). Missing evidence never counts as a pass."""

    def project(self, gates, tier="standard", files="api/openapi.yaml", checks=""):
        p = Project(s2="done", t2files=files)
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(GATE_STATE.format(tier=tier), encoding="utf-8")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        f.write_text(f.read_text(encoding="utf-8") + checks + "".join(f"Gate: {g}\n" for g in gates), encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    LINT = "Check: spectral lint api/openapi.yaml -> exit 0\n"
    DIFF = "Check: oasdiff breaking origin/main api/openapi.yaml -> exit 0\n"

    def test_required_gates_missing_fail_at_standard_and_warn_at_lite(self):
        code, out = self.project([])
        self.assertEqual(code, 1, out)
        self.assertIn("no gate contract-lint, required because the task changes api/openapi.yaml", out)
        self.assertIn("no gate breaking-change", out)
        code, out = self.project([], tier="lite")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)

    def test_both_gates_backed_by_checks_pass(self):
        code, out = self.project(["contract-lint -> pass", "breaking-change -> pass"], checks=self.LINT + self.DIFF)
        self.assertEqual(code, 0, out)

    def test_each_state(self):
        base = ["contract-lint -> pass", "breaking-change -> pass"]
        cases = [
            (["contract-lint -> pass", "breaking-change -> fail"], "gate breaking-change failed"),
            (["contract-lint -> not-assessed", "breaking-change -> pass"], "gate contract-lint was not assessed"),
            (base + ["http-semantics -> n/a"], "n/a with no reason"),
            (base + ["contract-lint -> pass ("], "can't read gate"),
        ]
        for gates, want in cases:
            code, out = self.project(gates, checks=self.LINT + self.DIFF)
            self.assertEqual(code, 1, gates)
            self.assertIn(want, out)
        code, out = self.project(base + ["api-security -> n/a (no auth, data or external surface changed)"],
                                 checks=self.LINT + self.DIFF)
        self.assertEqual(code, 0, out)

    def test_a_pass_needs_the_recorded_command_to_have_run(self):
        code, out = self.project(["contract-lint -> pass", "breaking-change -> pass"], checks=self.LINT)
        self.assertEqual(code, 1)
        self.assertIn("gate breaking-change says pass but no 'Check: oasdiff breaking", out)

    def test_breaking_change_needs_a_recorded_waiver(self):
        gates = ["contract-lint -> pass", "breaking-change -> fail (waived: W-01)"]
        code, out = self.project(gates, checks=self.LINT)
        self.assertEqual(code, 0, out)
        self.assertIn("accepted by waiver W-01", out)
        code, out = self.project(["contract-lint -> pass", "breaking-change -> fail (waived: W-09)"], checks=self.LINT)
        self.assertEqual(code, 1)
        self.assertIn("waiver W-09 is not in state.md", out)
        code, out = self.project(["contract-lint -> fail (waived: W-01)", "breaking-change -> pass"], checks=self.DIFF)
        self.assertEqual(code, 1)  # only a breaking change can be waived

    def test_migrations_need_their_gates_and_other_tasks_need_none(self):
        code, out = self.project([], files="migrations/0003_orders.sql")
        self.assertIn("no gate migration-safety", out)
        self.assertIn("no gate schema-drift", out)
        self.assertEqual(code, 1)
        code, out = self.project([], files="src/search.py")
        self.assertEqual(code, 0, out)  # a 1.x summary with no Gate lines, on a task outside both paths

    def test_unknown_gate_is_a_warning_and_report_counts_states(self):
        code, out = self.project(["smoke -> pass"], files="src/search.py")
        self.assertEqual(code, 0, out)
        self.assertIn("unknown gate 'smoke'", out)
        p = Project()
        self.addCleanup(p.close)
        p.summary()
        f = p.root / ".averforge/evidence/T1/summary.md"
        f.write_text(f.read_text(encoding="utf-8") + "Gate: http-semantics -> pass\nGate: api-security -> n/a (x)\n",
                     encoding="utf-8")
        out = run(wc.cmd_report, p.root)[1]
        self.assertRegex(out, r"http-semantics\s+1\s+0\s+0\s+0")
        self.assertRegex(out, r"api-security\s+0\s+0\s+0\s+1")


class TestTotalTest(unittest.TestCase):
    def test_a_drop_in_test_total_warns(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary(task="T1")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        f.write_text(f.read_text(encoding="utf-8").replace("12/12", "10/10"), encoding="utf-8")
        code, out = run(wc.cmd_evidence, p.root)
        self.assertEqual(code, 0, out)  # a warning: tests can be removed on purpose
        self.assertIn("ran 10 tests, fewer than 12 in .averforge/evidence/T1/summary.md", out)
        f.write_text(f.read_text(encoding="utf-8").replace("10/10", "14/14"), encoding="utf-8")
        self.assertNotIn("fewer than", run(wc.cmd_evidence, p.root)[1])


class ConflictMarkerTest(unittest.TestCase):
    def test_doctor_fails_on_conflict_markers_in_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".averforge/plans").mkdir(parents=True)
            (root / ".averforge/state.md").write_text(
                "# State\n## Handoff\n<<<<<<< HEAD\n- Last task: T1\n=======\n- Last task: T4\n>>>>>>> feature\n",
                encoding="utf-8")
            (root / ".averforge/plans/p.md").write_text("A table row\n======= not a marker\n", encoding="utf-8")
            code, out = run(wc.doctor, root)
            self.assertEqual([rel for rel, _, _ in code], [".averforge/state.md"])
            self.assertIn("CONFLICT .averforge/state.md: unresolved merge conflict markers", out)


class VerifyConfirmTest(unittest.TestCase):
    """verify won't run check commands that changed since the last commit unless told to."""
    OK = VerifyTest.OK

    def run_verify(self, committed, now, confirm=False):
        p = Project()
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(f"## Check commands\n- Tests: {now}\n", encoding="utf-8")
        answers = {("show",): None if committed is None else f"## Check commands\n- Tests: {committed}\n"}
        with mock.patch.object(wc, "git", fake_git(answers)):
            return run(wc.cmd_verify, p.root, confirm)

    def test_unchanged_commands_run(self):
        self.assertEqual(self.run_verify(self.OK, self.OK)[0], 0)

    def test_changed_commands_are_refused_until_confirmed(self):
        code, out = self.run_verify("npm test", self.OK)
        self.assertEqual(code, 1)
        self.assertIn("CHANGED  Tests:", out)
        self.assertIn("(last commit: npm test)", out)
        self.assertNotIn("verify passed", out)
        self.assertEqual(self.run_verify("npm test", self.OK, confirm=True)[0], 0)

    def test_uncommitted_state_runs_with_a_note(self):
        code, out = self.run_verify(None, self.OK)
        self.assertEqual(code, 0)
        self.assertIn("no committed version", out)


class SkillCopiesTest(unittest.TestCase):
    """doctor notes averforge skills installed in the project from mixed versions, or an incomplete set."""

    def skill(self, root, where, name, version=None):
        d = root / where / name
        d.mkdir(parents=True)
        meta = f'metadata:\n  version: "{version}"\n' if version else ""
        (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: x\n{meta}---\n\nbody\n", encoding="utf-8")

    def test_mixed_versions_and_missing_siblings_are_noted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.skill(root, ".claude/skills", "averforge", "2.0.0")
            self.skill(root, ".agents/skills", "averforge-plan")  # a 1.x copy: no version
            notes = wc.skill_copies(root)
            text = "\n".join(notes)
            self.assertIn("different versions", text)
            self.assertIn("2.0.0", text)
            self.assertIn("averforge-plan: 1.x", text)
            self.assertIn("without averforge-backend", text)
            out = run(wc.doctor, root)[1]
            self.assertIn("different versions", out)

    def test_a_complete_matching_set_and_no_skills_are_quiet(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(wc.skill_copies(root), [])
            for name in wc.KIT_SKILLS:
                self.skill(root, ".agents/skills", name, "2.0.0")
            self.assertEqual(wc.skill_copies(root), [])


UI_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ui"


class UiLintTest(unittest.TestCase):
    """ui-lint: static UI rules with IDs and severities; only Critical fails; waivers need a reason."""
    # (file, line, rule) for every violation planted in tests/fixtures/ui/slop.
    SLOP = {("styles/app.css", 2, "UI-09"), ("styles/app.css", 3, "UI-06"), ("styles/app.css", 4, "UI-07"),
            ("styles/app.css", 8, "UI-08"), ("styles/app.css", 9, "UI-04"), ("styles/app.css", 10, "UI-06"),
            ("styles/app.css", 13, "UI-09"), ("styles/app.css", 15, "UI-02"), ("styles/app.css", 17, "UI-05"),
            ("styles/app.css", 23, "UI-06"),  # its waiver gives no reason, so it doesn't count
            ("index.html", 5, "UI-01"), ("index.html", 11, "UI-12"), ("index.html", 12, "UI-11"),
            ("index.html", 13, "UI-03"), ("index.html", 15, "UI-10"), ("index.html", 17, "UI-13"),
            ("index.html", 18, "UI-11"), ("index.html", 20, "UI-13"),
            ("index.html", 23, "UI-13"), ("index.html", 24, "UI-13"), ("index.html", 25, "UI-13"),
            ("index.html", 26, "UI-13"),  # rating, award, "#1", "industry-leading"
            ("styles/app.css", 9, "UI-35"), ("styles/app.css", 25, "UI-34"), ("styles/app.css", 25, "UI-35"),
            ("Dashboard.tsx", 6, "UI-34"), ("Dashboard.tsx", 6, "UI-35"),
            ("Dashboard.tsx", 3, "UI-06"), ("Dashboard.tsx", 3, "UI-07"), ("Dashboard.tsx", 4, "UI-02"),
            ("Dashboard.tsx", 4, "UI-06"), ("Dashboard.tsx", 4, "UI-05"), ("Dashboard.tsx", 4, "UI-10"),
            ("Dashboard.tsx", 5, "UI-03")}

    def copy(self, name):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for f in (UI_FIXTURES / name).rglob("*"):
            if f.is_file():
                (root / f.relative_to(UI_FIXTURES / name)).parent.mkdir(parents=True, exist_ok=True)
                (root / f.relative_to(UI_FIXTURES / name)).write_bytes(f.read_bytes())
        return root

    def test_flags_every_planted_violation_and_nothing_else(self):
        findings, notes = wc.ui_lint(self.copy("slop"))
        live = {(f["path"], f["line"], f["rule"]) for f in findings if not f["waived"]}
        self.assertEqual(live, self.SLOP)
        waived = [(f["path"], f["line"], f["rule"], f["waived"]) for f in findings if f["waived"]]
        self.assertEqual(sorted(w[:3] for w in waived), [("index.html", 21, "UI-13"), ("styles/app.css", 21, "UI-06")])
        self.assertTrue(all(w[3] for w in waived))
        self.assertTrue(any("styles/app.css:23" in n and "no reason" in n for n in notes), notes)
        sev = {f["rule"]: f["severity"] for f in findings}
        self.assertEqual({r for r, s in sev.items() if s == "Critical"}, {"UI-01", "UI-02", "UI-03"})

    def test_clean_fixture_passes(self):
        findings, notes = wc.ui_lint(self.copy("clean"))
        self.assertEqual(findings, [], findings)
        self.assertEqual(notes, [])

    def test_cli_exit_codes_and_json(self):
        code, out = run(wc.main, ["ui-lint", str(self.copy("slop"))])
        self.assertEqual(code, 1)  # Critical findings
        self.assertIn("index.html:5 UI-01 Critical", out)
        code, out = run(wc.main, ["ui-lint", str(self.copy("slop")), "--json"])
        data = __import__("json").loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(len([f for f in data["findings"] if not f["waived"]]), len(self.SLOP))
        code, out = run(wc.main, ["ui-lint", str(self.copy("clean"))])
        self.assertEqual(code, 0, out)

    def test_paths_limit_the_scan_and_high_alone_passes(self):
        root = self.copy("slop")
        findings, _ = wc.ui_lint(root, ["styles/app.css"])
        self.assertEqual({f["path"] for f in findings}, {"styles/app.css"})
        (root / "styles/app.css").write_text("a { transition: all 1s; }\n", encoding="utf-8")
        self.assertEqual(run(wc.main, ["ui-lint", str(root), "--paths", "styles/app.css"])[0], 0)

    def test_without_a_tokens_file_drift_rules_are_skipped_with_a_note(self):
        root = self.copy("slop")
        (root / "docs/design/brief.md").unlink()
        findings, notes = wc.ui_lint(root)
        self.assertFalse({"UI-06", "UI-07", "UI-08", "UI-35"} & {f["rule"] for f in findings})
        self.assertTrue(any("tokens file" in n for n in notes), notes)
        self.assertIn("UI-01", {f["rule"] for f in findings})


UI_STATE = (GATE_STATE.replace("- Migrations: migrations/\n", "- Migrations: migrations/\n- UI: web/\n")
            .replace("## Waivers", "- UI lint: python .averforge-guard/averforge_check.py ui-lint .\n## Waivers"))


class UiGateTest(unittest.TestCase):
    """UI tasks need the ui-lint, ui-render and design-review gates; triage asks for the design reviewer."""

    def project(self, gates, files="web/src/Members.tsx", checks="", review=None):
        p = Project(s2="done", t2files=files)
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(UI_STATE.format(tier="standard"), encoding="utf-8")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        text = f.read_text(encoding="utf-8") + checks + "".join(f"Gate: {g}\n" for g in gates)
        if review:
            text = text.replace("Review: code-reviewer pass; security-reviewer n/a", review)
        f.write_text(text, encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    LINT = "Check: python .averforge-guard/averforge_check.py ui-lint . -> exit 0\n"
    ALL = ["ui-lint -> pass", "ui-render -> n/a (no browser in this CI; waived W-01)", "design-review -> pass"]

    def test_ui_task_needs_its_gates(self):
        code, out = self.project([])
        self.assertEqual(code, 1, out)
        for gate in ("ui-lint", "ui-render", "design-review"):
            self.assertIn(f"no gate {gate}, required because the task changes web/src/Members.tsx", out)
        self.assertEqual(self.project(self.ALL, checks=self.LINT)[0], 0)

    def test_ui_lint_pass_needs_its_check_line(self):
        code, out = self.project(self.ALL)
        self.assertEqual(code, 1)
        self.assertIn("gate ui-lint says pass but no 'Check: python .averforge-guard/averforge_check.py ui-lint .", out)

    def test_failed_design_review_fails(self):
        review = "Review: code-reviewer pass; security-reviewer n/a; design-reviewer fail"
        code, out = self.project(self.ALL, checks=self.LINT, review=review)
        self.assertEqual(code, 1)
        self.assertIn("design review failed", out)

    def test_triage_names_the_design_reviewer_for_ui_files(self):
        self.assertEqual(wc.ui_paths(["styles/main.css", "src/api.py", "web/src/App.tsx", "docs/a.md"]),
                         ["styles/main.css", "web/src/App.tsx"])
        p = Project()
        self.addCleanup(p.close)
        code, out = run(wc.cmd_triage, p.root, {"--paths": "styles/main.css"})
        self.assertIn("Tier: lite", out)  # a style-only change stays Lite...
        self.assertIn("Design review: required (UI files: styles/main.css)", out)  # ...but gets the design reviewer
        code, out = run(wc.cmd_triage, p.root, {"--paths": "src/api.py"})
        self.assertNotIn("Design review: required", out)


SURFACE = """# Attack surface
Format: averforge-attack-surface/1
Commit: 3f2a9c1
Engagement: static review only

## Web
| ID | Surface | Where | A01 Access control | A05 Injection | A07 Authentication |
|---|---|---|---|---|---|
| S1 | POST /login | api/auth.py:12 | pass | pass | {s1a07} |
| S2 | GET /orders/:id | api/orders.py:40 | {s2a01} | pass | n/a (behind the session check in S1) |

## API
| ID | Surface | Where | API1 BOLA | API4 Resource consumption |
|---|---|---|---|---|
| S3 | GET /api/v1/orders | api/v1.py:8 | pass | {s3api4} |
"""

FINDINGS = """# Security findings
Format: averforge-findings/1

| ID | Severity | CWE | CVSS | Confidence | Where | Repro test | Fix | Retest | Note |
|---|---|---|---|---|---|---|---|---|---|
| SEC-F1 | high | CWE-639 | CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N | confirmed | api/orders.py:41 | tests/security/test_sec_f1.py::test_other_users_order_is_404 | check the owner in OrderRepo.get | {retest} | |
| SEC-F2 | medium | CWE-89 | - | retracted | api/search.py:12 | - | - | - | the concatenated part is a constant column name; the value is bound |
{extra}"""


class SecurityCheckTest(unittest.TestCase):
    """security-check: every surface x class cell has a verdict and every finding is resolved, or it stays open."""

    def check(self, s1a07="pass", s2a01="SEC-F1", s3api4="n/a (read-only list with a fixed page size)",
              retest="pass 2026-12-04", extra="", surface=True, findings=True, as_json=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / ".averforge").mkdir()
        (root / ".averforge/state.md").write_text(GATE_STATE.format(tier="standard"), encoding="utf-8")
        (root / "docs/security").mkdir(parents=True)
        if surface:
            (root / "docs/security/attack-surface.md").write_text(
                SURFACE.format(s1a07=s1a07, s2a01=s2a01, s3api4=s3api4), encoding="utf-8")
        if findings:
            (root / "docs/security/findings.md").write_text(FINDINGS.format(retest=retest, extra=extra), encoding="utf-8")
        return run(wc.main, ["security-check", str(root)] + (["--json"] if as_json else []))

    def test_complete_coverage_and_retested_findings_close_the_assessment(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("coverage: complete (3 surfaces, 8 verdicts)", out)
        self.assertIn("findings: 1 confirmed (1 retested pass), 0 suspected, 1 retracted", out)
        self.assertIn("assessment closed", out)

    def test_a_missing_verdict_leaves_it_incomplete_never_clean(self):
        for value in ("", "?", "todo", "not-assessed"):
            code, out = self.check(s1a07=value)
            self.assertEqual(code, 1, value)
            self.assertIn("coverage: incomplete", out)
            self.assertIn("S1 A07 Authentication: no verdict", out)
            self.assertIn("assessment open", out)
            self.assertNotIn("assessment closed", out)

    def test_n_a_needs_a_reason_and_unknown_verdicts_are_errors(self):
        code, out = self.check(s3api4="n/a")
        self.assertEqual(code, 1)
        self.assertIn("S3 API4 Resource consumption: n/a needs a reason", out)
        code, out = self.check(s1a07="looks fine")
        self.assertEqual(code, 1)
        self.assertIn("S1 A07 Authentication: 'looks fine' is not a verdict", out)

    def test_cited_findings_must_exist_and_not_be_retracted(self):
        code, out = self.check(s1a07="SEC-F9")
        self.assertEqual(code, 1)
        self.assertIn("S1 A07 Authentication cites SEC-F9, which is not in docs/security/findings.md", out)
        code, out = self.check(s1a07="SEC-F2")
        self.assertEqual(code, 1)
        self.assertIn("S1 A07 Authentication cites SEC-F2, which is retracted", out)

    def test_open_findings_keep_it_open(self):
        code, out = self.check(retest="fail 2026-12-04")
        self.assertEqual(code, 1)
        self.assertIn("SEC-F1 is confirmed and its retest has not passed", out)
        code, out = self.check(retest="-")
        self.assertEqual(code, 1)
        suspected = "| SEC-F3 | low | CWE-209 | - | suspected | api/errors.py:3 | - | - | - | stack trace in a 500? |\n"
        code, out = self.check(extra=suspected)
        self.assertEqual(code, 1)
        self.assertIn("SEC-F3 is suspected: confirm it with a failing test or retract it", out)

    def test_a_retest_waiver_must_be_recorded(self):
        code, out = self.check(retest="waived: W-01")
        self.assertEqual(code, 0, out)
        self.assertIn("SEC-F1 accepted by waiver W-01", out)
        code, out = self.check(retest="waived: W-07")
        self.assertEqual(code, 1)
        self.assertIn("SEC-F1: waiver W-07 is not in state.md", out)

    def test_finding_rows_are_validated(self):
        bad = [
            ("| SEC-F3 | severe | CWE-79 | - | confirmed | web/a.js:1 | t.py | f | pass 2026-12-04 | |\n", "severity 'severe'"),
            ("| SEC-F3 | low | XSS | - | confirmed | web/a.js:1 | t.py | f | pass 2026-12-04 | |\n", "CWE 'XSS'"),
            ("| SEC-F3 | low | CWE-79 | 7.5 | confirmed | web/a.js:1 | t.py | f | pass 2026-12-04 | |\n", "CVSS '7.5'"),
            ("| SEC-F3 | low | CWE-79 | - | likely | web/a.js:1 | t.py | f | pass 2026-12-04 | |\n", "confidence 'likely'"),
            ("| SEC-F3 | low | CWE-79 | - | confirmed | web/a.js:1 | - | f | pass 2026-12-04 | |\n",
             "SEC-F3 is confirmed but names no repro test"),
            ("| SEC-F3 | low | CWE-79 | - | retracted | web/a.js:1 | - | - | - | |\n",
             "SEC-F3 is retracted with no reason in Note"),
            ("| SEC-F3 | low | CWE-79 | - | confirmed | web/a.js:1 | t.py | f | maybe | |\n", "retest 'maybe'"),
            ("| SEC-F1 | low | CWE-79 | - | confirmed | web/a.js:1 | t.py | f | pass 2026-12-04 | |\n", "SEC-F1 appears twice"),
        ]
        for row, want in bad:
            code, out = self.check(extra=row)
            self.assertEqual(code, 1, row)
            self.assertIn(want, out)

    def test_missing_files_and_json(self):
        code, out = self.check(surface=False)
        self.assertEqual(code, 1)
        self.assertIn("no docs/security/attack-surface.md: nothing has been assessed", out)
        self.assertIn("coverage: not assessed", out)
        code, out = self.check(findings=False, s2a01="pass")
        self.assertEqual(code, 0, out)  # no findings file is fine when every cell passed
        code, out = self.check(as_json=True)
        data = json.loads(out)
        self.assertTrue(data["closed"])
        self.assertEqual(data["coverage"]["verdicts"], 8)
        self.assertEqual([f["id"] for f in data["findings"]], ["SEC-F1", "SEC-F2"])


class DebtTest(unittest.TestCase):
    """averforge-debt: <limit>; upgrade when <trigger> comments are the debt ledger; debt lists them by file:line."""

    FILES = {
        "src/cache.py": "LOCK = threading.Lock()  # averforge-debt: one global lock; upgrade when two workers write the same account\n",
        "src/search.ts": "const x = 1;\n\n// averforge-debt: O(n^2) scan over results\nexport const y = 2;\n",
        "web/app.css": "/* averforge-debt: one breakpoint; Upgrade when tablet traffic passes 10% */\n",
        "web/index.html": "<!-- averforge-debt: inline styles; upgrade when a second page needs them -->\n",
        "db/report.sql": "-- averforge-debt: full scan; upgrade when orders pass 1M rows\n",
        "docs/notes.md": "Mark shortcuts with `averforge-debt: <limit>; upgrade when <trigger>`.\n",
        "src/strings.py": 'PATTERN = "averforge-debt: is only a comment when a comment marker comes first"\n',
        "node_modules/lib/index.js": "// averforge-debt: not ours\n",
    }

    def project(self, files=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, text in (files or self.FILES).items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        return root

    def test_lists_annotations_and_flags_the_one_without_a_trigger(self):
        root = self.project()
        code, out = run(wc.main, ["debt", str(root)])
        self.assertEqual(code, 1, out)
        self.assertIn("src/cache.py:1  one global lock; upgrade when two workers write the same account", out)
        self.assertIn("db/report.sql:1  full scan; upgrade when orders pass 1M rows", out)
        self.assertIn("web/app.css:1  one breakpoint; upgrade when tablet traffic passes 10%", out)
        self.assertIn("web/index.html:1  inline styles; upgrade when a second page needs them", out)
        self.assertIn("src/search.ts:3  O(n^2) scan over results; NO TRIGGER", out)
        self.assertIn("debt: 5 annotations, 1 without a limit or trigger", out)
        for skipped in ("docs/notes.md", "src/strings.py", "node_modules"):
            self.assertNotIn(skipped, out)

    def test_all_triggered_passes_and_json(self):
        root = self.project({"src/cache.py": self.FILES["src/cache.py"], "src/a.ts": "// averforge-debt: ; upgrade when x\n"})
        code, out = run(wc.main, ["debt", str(root), "--json"])
        data = json.loads(out)
        self.assertEqual(code, 1)  # an empty limit counts as missing
        self.assertEqual([d["path"] for d in data], ["src/a.ts", "src/cache.py"])
        self.assertEqual(data[0]["problem"], "no limit")
        self.assertEqual(data[1], {"path": "src/cache.py", "line": 1, "limit": "one global lock",
                                   "trigger": "two workers write the same account", "problem": None})
        root = self.project({"src/cache.py": self.FILES["src/cache.py"]})
        code, out = run(wc.main, ["debt", str(root)])
        self.assertEqual(code, 0, out)
        code, out = run(wc.main, ["debt", str(self.project({"src/a.py": "x = 1\n"}))])
        self.assertEqual(code, 0)
        self.assertIn("debt: 0 annotations", out)

    def test_report_counts_debt(self):
        p = Project()
        self.addCleanup(p.close)
        p.summary()
        (p.root / "src").mkdir()
        (p.root / "src/a.py").write_text("# averforge-debt: naive retry\n# averforge-debt: no cache; upgrade when p95 > 300 ms\n",
                                         encoding="utf-8")
        out = run(wc.cmd_report, p.root)[1]
        self.assertIn("Debt: 2 annotations (1 without a limit or trigger; run debt)", out)


class EventLogTest(unittest.TestCase):
    """event appends one JSON line to .averforge/events.jsonl; plan-check validates the file; report reads it."""
    PLAN_REL = ".averforge/plans/p.md"

    def setUp(self):
        self.p = Project(s1="running")
        self.addCleanup(self.p.close)
        self.log = self.p.root / ".averforge/events.jsonl"

    def event(self, *args):
        return run(wc.main, ["event", *args[:1], str(self.p.root), "--plan", self.PLAN_REL, *args[1:]])

    def test_append_records_the_clock_time(self):
        before = datetime.now(timezone.utc).replace(microsecond=0)
        code, out = self.event("started", "--task", "T1", "--model", "sonnet", "--note", "first try")
        self.assertEqual(code, 0, out)
        e = json.loads(self.log.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual({k: e[k] for k in ("type", "plan", "task", "model", "note")},
                         {"type": "started", "plan": self.PLAN_REL, "task": "T1", "model": "sonnet", "note": "first try"})
        self.assertGreaterEqual(datetime.fromisoformat(e["time"]), before)

    def test_bad_type_or_unknown_task_writes_nothing(self):
        self.assertEqual(self.event("finished", "--task", "T1")[0], 2)
        self.assertEqual(self.event("done", "--task", "T9")[0], 2)
        self.assertFalse(self.log.exists())

    def test_plan_check_validates_the_log(self):
        good = lambda t, kind="started", task="T1": json.dumps(
            {"time": t, "type": kind, "plan": self.PLAN_REL, "task": task})
        self.log.write_text("\n".join([good("2026-12-05T10:00:00+00:00"), "not json",
                                       good("2026-12-05T11:00:00+00:00", kind="finished"),
                                       good("2026-12-05T12:00:00+00:00", task="T9"),
                                       good("2026-12-05T09:00:00+00:00", kind="done")]) + "\n", encoding="utf-8")
        code, out = run(wc.cmd_plan_check, self.p.root)
        self.assertEqual(code, 1, out)
        for msg in ("events.jsonl:2: not a JSON object", "events.jsonl:3: unknown event type 'finished'",
                    "events.jsonl:4: task T9 is not in .averforge/plans/p.md",
                    "events.jsonl:5: time 2026-12-05T09:00:00+00:00 is before the line above"):
            self.assertIn(msg, out)

    def test_malformed_times_and_plans_are_reported_not_crashed(self):  # audit finding
        line = lambda t, plan=self.PLAN_REL: json.dumps({"time": t, "type": "started", "plan": plan, "task": "T1"})
        self.log.write_text("\n".join([line("2026-12-05T10:00:00+00:00"), line("2026-12-05T11:00:00"),
                                       line("2026-12-05T12:00:00+00:00", plan=[])]) + "\n", encoding="utf-8")
        code, out = run(wc.cmd_plan_check, self.p.root)
        self.assertEqual(code, 1, out)
        self.assertIn("events.jsonl:2: time 2026-12-05T11:00:00 has no time zone", out)
        self.assertIn("events.jsonl:3: plan [] does not exist", out)
        self.assertEqual(run(wc.main, ["status", str(self.p.root), "--timeline"])[0], 0)

    def test_marker_without_a_time_zone_is_not_fresh(self):
        (self.p.root / ".averforge/active-tasks").mkdir()
        (self.p.root / ".averforge/active-tasks/T1").write_text(
            f"Plan: {self.PLAN_REL}\nTask: T1\nExpires: 2999-01-01T00:00:00\nWorktree: ../wt\n", encoding="utf-8")
        self.assertIn("is running but", run(wc.cmd_plan_check, self.p.root)[1])

    def test_running_task_without_a_fresh_marker_warns(self):
        code, out = run(wc.cmd_plan_check, self.p.root)
        self.assertIn("WARN  .averforge/plans/p.md: task T1 is running but no fresh task marker names it", out)
        self.assertEqual(code, 0, out)
        expires = (datetime.now(timezone.utc) + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.p.root / ".averforge/active-tasks").mkdir()
        (self.p.root / ".averforge/active-tasks/T1").write_text(
            f"Plan: {self.PLAN_REL}\nTask: T1\nExpires: {expires}\nWorktree: ../wt\n", encoding="utf-8")
        self.assertNotIn("is running but", run(wc.cmd_plan_check, self.p.root)[1])

    def test_usage_totals_per_plan_and_same_model_warning(self):
        usage = "Usage: input 1000, output 200, cache read 5000, cache write 100, 3 min (host-reported)\n"
        for task in ("T1", "T2"):
            self.p.summary(task)
            f = self.p.root / f".averforge/evidence/{task}/summary.md"
            f.write_text(f.read_text(encoding="utf-8").replace("code-reviewer pass", "code-reviewer pass (opus)")
                         + usage, encoding="utf-8")
        self.p.summary("T3")
        (self.p.root / ".averforge/evidence/T3/summary.md").write_text(
            (self.p.root / ".averforge/evidence/T3/summary.md").read_text(encoding="utf-8") + "Usage: n/a\n",
            encoding="utf-8")
        self.event("started", "--task", "T1", "--model", "opus")
        self.event("started", "--task", "T2", "--model", "sonnet")
        out = run(wc.cmd_report, self.p.root)[1]
        self.assertIn("Usage .averforge/plans/p.md: 2 of 3 tasks reported: input 2000, output 400, cache read 10000, "
                      "cache write 200, 6 min (host-reported)", out)
        self.assertIn("WARN     T1: the builder and code-reviewer both ran on opus", out)
        self.assertNotIn("T2: the builder", out)

    def test_unreadable_usage_line_warns(self):
        self.p.summary("T1")
        f = self.p.root / ".averforge/evidence/T1/summary.md"
        f.write_text(f.read_text(encoding="utf-8") + "Usage: lots\n", encoding="utf-8")
        _, out = run(wc.cmd_evidence, self.p.root)
        self.assertIn("can't read Usage line 'lots'", out)


class DebtRegisterTest(unittest.TestCase):
    """docs/debt.md rows and the averforge-debt annotations that name them ([D-001]) are checked against each other."""
    REGISTER = ("# Debt register\n\n| ID | Quadrant | What | Cost of delay | Owner | Trigger | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                "| D-001 | prudent-deliberate | One global lock | slow writes | sre-engineer | two writers | open |\n"
                "| D-002 | reckless-inadvertent | No index on orders | slow report | - | orders pass 1M | open |\n"
                "| D-003 | prudent-deliberate | Monolith deploy | release coupling | architect | 3 teams | open |\n")

    def project(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        return root

    def test_register_and_annotations_are_cross_checked(self):
        root = self.project({
            "docs/debt.md": self.REGISTER,
            "src/cache.py": "LOCK = 1  # averforge-debt: [D-001] one global lock; upgrade when two writers\n",
            "src/report.py": "q = 1  # averforge-debt: [D-009] full scan; upgrade when orders pass 1M\n",
            "src/misc.py": "x = 1  # averforge-debt: naive retry; upgrade when errors pass 1%\n",
        })
        code, out = run(wc.main, ["debt", str(root)])
        self.assertEqual(code, 1, out)
        self.assertIn("src/cache.py:1  [D-001] one global lock; upgrade when two writers", out)
        self.assertIn("src/report.py:1: names D-009, which is not in docs/debt.md", out)
        self.assertIn("docs/debt.md: D-002 has no owner", out)
        self.assertIn("src/misc.py:1: no row in docs/debt.md (add one and name it: [D-nnn])", out)
        self.assertIn("docs/debt.md: D-003 is open and no annotation names it", out)
        self.assertNotIn("D-001 is open", out)

    def test_clean_register_passes(self):
        root = self.project({"docs/debt.md": self.REGISTER.replace("| - | orders", "| backend-engineer | orders"),
                             "src/cache.py": "L = 1  # averforge-debt: [D-001] one lock; upgrade when two writers\n"})
        code, out = run(wc.main, ["debt", str(root)])
        self.assertEqual(code, 0, out)  # an unannotated open row is a note, not a failure


class DepsTest(unittest.TestCase):
    """deps: the import graph from the standard library alone; cycles fail, other languages are listed."""

    def project(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        return root

    def deps(self, root, *flags):
        with mock.patch.object(wc, "git", lambda r, *a: None):  # walk the folder, no churn
            return run(wc.main, ["deps", str(root), *flags])

    def test_python_cycle_found(self):
        root = self.project({"shop/__init__.py": "", "shop/orders.py": "from shop import stock\nimport os\n",
                             "shop/stock.py": "from . import orders\n", "shop/util.py": "import shop.orders\n"})
        code, out = self.deps(root)
        self.assertEqual(code, 1, out)
        self.assertIn("cycle: shop/orders.py -> shop/stock.py -> shop/orders.py", out)
        data = json.loads(self.deps(root, "--json")[1])
        self.assertEqual(data["modules"]["shop/orders.py"], {"in": 2, "out": 1, "imports": ["shop/stock.py"]})
        self.assertEqual(data["cycles"], [["shop/orders.py", "shop/stock.py"]])

    def test_cycle_with_a_dead_end_branch(self):  # audit: the greedy walk hit b -> c -> b and crashed
        root = self.project({"a.py": "import b\n", "b.py": "import c\nimport d\n", "c.py": "import b\n",
                             "d.py": "import a\n"})
        code, out = self.deps(root)
        self.assertEqual(code, 1, out)
        self.assertIn("cycle: a.py -> b.py -> d.py -> a.py", out)

    def test_type_only_imports_are_not_cycles(self):
        root = self.project({"m1.py": "import m2\n",
                             "m2.py": "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import m1\n",
                             "web/a.ts": "import { b } from './b';\n",
                             "web/b.ts": "import type { A } from './a';\nexport type { A } from './a';\n"})
        code, out = self.deps(root)
        self.assertEqual(code, 0, out)

    def test_type_exports_do_not_hide_real_imports(self):  # audit round 2
        for src in ("export type Props = {\n a: number\n}\nimport { h } from './b'\n",
                    "export type Id = string\nconst h = require('./b')\n",
                    "export type { Foo }\nimport h from './b'\n", "import type, { y } from './b'\n"):
            root = self.project({"a.ts": src, "b.ts": "import { a } from './a';\n"})
            code, out = self.deps(root)
            self.assertEqual(code, 1, src)
        root = self.project({"m.py": "import n\nif not TYPE_CHECKING:\n    pass\n", "n.py": "import typing\n"
                             "if not typing.TYPE_CHECKING:\n    import m\n"})
        self.assertEqual(self.deps(root)[0], 1)  # `if not TYPE_CHECKING:` runs

    def test_typescript_cycle_found(self):
        root = self.project({"web/cart.ts": "import { price } from './price';\nimport React from 'react';\n",
                             "web/price.tsx": "export * from './tax';\n",
                             "web/tax/index.ts": "const c = require('../cart');\n",
                             "web/ok.js": "import('./price.tsx');\n"})
        code, out = self.deps(root)
        self.assertEqual(code, 1, out)
        self.assertIn("cycle: web/cart.ts -> web/price.tsx -> web/tax/index.ts -> web/cart.ts", out)

    def test_acyclic_tree_is_clean_and_other_languages_listed(self):
        root = self.project({"app/main.py": "from app import db\n", "app/__init__.py": "", "app/db.py": "import sqlite3\n",
                             "svc/main.go": "package main\n", "README.md": "# x\n", "bad.py": "def (:\n"})
        code, out = self.deps(root)
        self.assertEqual(code, 0, out)
        self.assertIn("deps: 3 modules (3 Python, 0 JS/TS), 0 cycles", out)
        self.assertIn("not analysed: bad.py (syntax error), svc/main.go", out)
        self.assertNotIn("README", out)

    def test_churn_ranks_by_changes_times_lines(self):
        root = self.project({"a.py": "import b\n" * 1, "b.py": "x = 1\n" * 50})
        if wc.git(root, "init", "-q") is None:
            self.skipTest("git is not available")
        commit = lambda: wc.git(root, "-c", "user.email=t@example.com", "-c", "user.name=t", "-c",
                                "commit.gpgsign=false", "commit", "-qam", "x")
        wc.git(root, "add", "-A")
        commit()
        for i in range(3):
            (root / "a.py").write_text("import b\n" + f"y = {i}\n", encoding="utf-8")
            commit()
        code, out = run(wc.main, ["deps", str(root), "--churn"])
        lines = [l for l in out.splitlines() if l.startswith(("a.py", "b.py"))]
        self.assertEqual([l.split()[0] for l in lines], ["b.py", "a.py"], out)  # 1 x 50 lines beats 4 x 2
        data = json.loads(run(wc.main, ["deps", str(root), "--churn", "--json"])[1])
        self.assertEqual(data["churn"][0], {"path": "b.py", "changes": 1, "lines": 50, "score": 50})

    def test_churn_and_files_in_a_project_below_the_git_root(self):  # audit finding
        base = self.project({"app/a.py": "x = 1\n", "app/b.py": "y = 2\n", "app/café.py": "import a\n"})
        if wc.git(base, "init", "-q") is None:
            self.skipTest("git is not available")
        commit = lambda: wc.git(base, "-c", "user.email=t@example.com", "-c", "user.name=t", "-c",
                                "commit.gpgsign=false", "commit", "-qam", "x")
        wc.git(base, "add", "-A")
        commit()
        (base / "app/a.py").write_text("x = 2\n", encoding="utf-8")
        commit()
        data = json.loads(run(wc.main, ["deps", str(base / "app"), "--churn", "--json"])[1])
        self.assertEqual([r["path"] for r in data["churn"]][:1], ["a.py"], data)
        self.assertIn("café.py", data["modules"])


class SecurityFormatsDocTest(unittest.TestCase):
    def test_the_documented_example_is_a_closed_assessment(self):
        doc = (Path(__file__).resolve().parent.parent / "skills/averforge/references/assess-security.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```\n(# (?:Attack surface|Security findings)\n.*?)```", doc, re.S)
        self.assertEqual(len(blocks), 2)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "docs/security").mkdir(parents=True)
            for block in blocks:
                name = "attack-surface.md" if block.startswith("# Attack") else "findings.md"
                (Path(tmp) / "docs/security" / name).write_text(block, encoding="utf-8")
            code, out = run(wc.main, ["security-check", tmp])
        self.assertEqual(code, 0, out)
        self.assertIn("assessment closed", out)


class SecurityFindingsGateTest(unittest.TestCase):
    """A task that fixes SEC-F<n> needs Gate: security-findings, and its pass is checked against findings.md."""

    def project(self, gates, retest="pass 2026-12-04"):
        p = Project(s2="done", t2files="api/orders.py")
        self.addCleanup(p.close)
        (p.root / ".averforge/state.md").write_text(GATE_STATE.format(tier="standard"), encoding="utf-8")
        (p.root / "docs/security").mkdir(parents=True)
        (p.root / "docs/security/findings.md").write_text(FINDINGS.format(retest=retest, extra=""), encoding="utf-8")
        plan = p.root / ".averforge/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8").replace("| AC-002 | A | done |", "| AC-002, SEC-F1 | A | done |"),
                        encoding="utf-8")
        p.summary(task="T2")
        f = p.root / ".averforge/evidence/T2/summary.md"
        f.write_text(f.read_text(encoding="utf-8") + "".join(f"Gate: {g}\n" for g in gates), encoding="utf-8")
        return run(wc.cmd_evidence, p.root)

    def test_fix_task_needs_the_gate(self):
        code, out = self.project([])
        self.assertEqual(code, 1, out)
        self.assertIn("no gate security-findings, required because the task fixes SEC-F1", out)

    def test_pass_is_checked_against_the_retest(self):
        code, out = self.project(["security-findings -> pass"])
        self.assertEqual(code, 0, out)
        code, out = self.project(["security-findings -> pass"], retest="fail 2026-12-04")
        self.assertEqual(code, 1)
        self.assertIn("gate security-findings says pass but SEC-F1's retest is 'fail 2026-12-04'", out)

    def test_waived_finding(self):
        code, out = self.project(["security-findings -> fail (waived: W-01)"], retest="waived: W-01")
        self.assertEqual(code, 0, out)
        self.assertIn("security-findings failed, accepted by waiver W-01", out)


if __name__ == "__main__":
    unittest.main()
