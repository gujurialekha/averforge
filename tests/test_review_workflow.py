"""Behaviour tests for adapters/workflows/review.js: argument checks, which reviewers each tier runs, and how
their verdicts combine. The workflow runtime (agent, parallel, phase, log) is stubbed in Node; skipped without node."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REVIEW_JS = ROOT / "adapters" / "workflows" / "review.js"
NODE = shutil.which("node")

# Runs the workflow body as an async function with stubbed globals. Each stubbed agent call is recorded, and
# answers with the verdict given for its reviewer name (null = the reviewer returned nothing).
HARNESS = r"""
const fs = require('fs')
const [file, input] = process.argv.slice(1)  // node -e: argv[0] is node, then the arguments
const { args, verdicts } = JSON.parse(input)
const body = fs.readFileSync(file, 'utf8').replace(/^export const meta/m, 'const meta')
const calls = [], logs = []
const stubs = {
  args,
  phase: () => {},
  log: m => logs.push(m),
  parallel: fns => Promise.all(fns.map(f => f())),
  agent: async (brief, opts) => {
    calls.push({ brief, ...opts, schema: undefined })
    const name = opts.agentType.replace('averforge:', '')
    const v = verdicts[name]
    return v === null ? null : { verdict: v || 'pass', blocking: [], notes: [], finding_tags: [], checklist_satisfied: [] }
  },
}
const run = new (Object.getPrototypeOf(async function () {}).constructor)(...Object.keys(stubs), body)
run(...Object.values(stubs))
  .then(result => console.log(JSON.stringify({ result, calls, logs })))
  .catch(e => console.log(JSON.stringify({ error: e.message })))
"""

BASE = {"task": "T3", "goal": "Add the notes endpoint", "criteria": ["AC-001 notes are saved"]}


@unittest.skipUnless(NODE, "node is not installed")
class ReviewWorkflow(unittest.TestCase):
    def run_review(self, args, verdicts=None):
        out = subprocess.run([NODE, "-e", HARNESS, str(REVIEW_JS), json.dumps({"args": args, "verdicts": verdicts or {}})],
                             capture_output=True, text=True, timeout=30, check=True)
        return json.loads(out.stdout)

    def reviewers(self, out):
        return [c["agentType"].replace("averforge:", "") for c in out["calls"]]

    def test_rejects_bad_args(self):
        for bad in ({**BASE, "tier": "max"}, {**BASE, "tier": "lite", "task": "../x"},
                    {**BASE, "tier": "lite", "criteria": []}, {**BASE, "tier": "lite", "ui": []}, "not json"):
            with self.subTest(args=bad):
                self.assertIn("error", self.run_review(bad))

    def test_tiers_pick_reviewers(self):
        self.assertEqual(self.reviewers(self.run_review({**BASE, "tier": "lite"})), ["code-reviewer"])
        self.assertEqual(self.reviewers(self.run_review({**BASE, "tier": "standard"})), ["code-reviewer"])
        self.assertEqual(self.reviewers(self.run_review({**BASE, "tier": "enterprise"})),
                         ["code-reviewer", "security-reviewer"])
        out = self.run_review({**BASE, "tier": "lite", "ui": ["notes list: empty, loaded"]})
        self.assertEqual(self.reviewers(out), ["code-reviewer", "design-reviewer"])

    def test_briefs_are_blind_and_carry_criteria(self):
        out = self.run_review(json.dumps({**BASE, "tier": "enterprise", "ui": ["notes list: empty"]}))
        for call in out["calls"]:
            self.assertIn("Do not read .averforge/plans/", call["brief"])
            self.assertIn("AC-001 notes are saved", call["brief"])
            self.assertIn(".averforge/evidence/T3/diff.patch", call["brief"])

    def test_models(self):
        lite = self.run_review({**BASE, "tier": "lite"})
        self.assertEqual(lite["calls"][0]["model"], "sonnet")
        override = self.run_review({**BASE, "tier": "standard", "models": {"code-reviewer": "opus"}})
        self.assertEqual(override["calls"][0]["model"], "opus")
        self.assertEqual(override["result"]["reviews"][0]["model"], "opus")

    def test_verdicts_combine(self):
        cases = [({}, "pass"),
                 ({"security-reviewer": "pass with notes"}, "pass with notes"),
                 ({"code-reviewer": "re-triage"}, "re-triage"),
                 ({"code-reviewer": "re-triage", "security-reviewer": "fail"}, "fail"),
                 ({"security-reviewer": None, "code-reviewer": "fail"}, "incomplete")]
        for verdicts, expected in cases:
            with self.subTest(verdicts=verdicts):
                out = self.run_review({**BASE, "tier": "enterprise"}, verdicts)
                self.assertEqual(out["result"]["verdict"], expected)
        self.assertTrue(out["logs"], "an incomplete review must log which reviewers to run again")


if __name__ == "__main__":
    unittest.main()
