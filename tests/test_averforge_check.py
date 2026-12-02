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


if __name__ == "__main__":
    unittest.main()
