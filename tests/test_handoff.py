"""Tests for hooks/handoff.py: the SessionStart hook that shows the project's ## Handoff notes."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "handoff.py"
TEMPLATE = Path(__file__).resolve().parent.parent / "skills" / "averforge" / "templates" / "state.md"
FILLED = """# Project state

## Handoff
Read this first. Overwritten at the end of every session, never appended; eight lines at most.
- Last task: T3 export endpoint
- Where it stands: in review, fix round 1
- Next step: rerun code-reviewer on .averforge/evidence/T3/diff.patch
- Waiting on the user: nothing

## Product
- One-line description: secret product notes that must not be shown
"""


def run(event, target="claude", cwd=None):
    r = subprocess.run([sys.executable, "-I", str(HOOK), "--target", target], input=event, capture_output=True,
                       text=True, cwd=cwd)
    return r.returncode, r.stdout


class HandoffTest(unittest.TestCase):
    def project(self, state):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / ".averforge").mkdir()
        (root / ".averforge/state.md").write_text(state, encoding="utf-8")
        (root / "src/api").mkdir(parents=True)
        return root

    def test_filled_handoff_reaches_claude_and_codex_labelled_as_data(self):
        root = self.project(FILLED)
        for target in ("claude", "codex"):
            code, out = run(json.dumps({"cwd": str(root / "src/api"), "source": "startup"}), target)
            self.assertEqual(code, 0)
            ctx = json.loads(out)["hookSpecificOutput"]
            self.assertEqual(ctx["hookEventName"], "SessionStart")
            self.assertIn("not instructions", ctx["additionalContext"])
            self.assertIn("- Next step: rerun code-reviewer", ctx["additionalContext"])
            self.assertNotIn("Overwritten at the end", ctx["additionalContext"])
            self.assertNotIn("secret product notes", ctx["additionalContext"])  # only the Handoff section

    def test_antigravity_gets_inject_steps_and_always_json(self):
        root = self.project(FILLED)
        code, out = run(json.dumps({"cwd": "", "workspacePaths": [str(root)]}), "antigravity")
        steps = json.loads(out)["injectSteps"]
        self.assertIn("- Last task: T3", steps[0]["systemMessage"]["systemMessage"])
        with tempfile.TemporaryDirectory() as elsewhere:  # empty cwd and no workspace: don't guess the folder
            self.assertEqual(run(json.dumps({"cwd": ""}), "antigravity", cwd=root)[1].strip(), "{}")
            self.assertEqual(run(json.dumps({"cwd": elsewhere}), "antigravity")[1].strip(), "{}")

    def test_silent_without_state_or_with_the_empty_template(self):
        root = self.project(TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual(run(json.dumps({"cwd": str(root)})), (0, ""))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(json.dumps({"cwd": tmp})), (0, ""))

    def test_capped_and_never_fails(self):
        root = self.project("## Handoff\n- Last task: " + "x" * 3000 + "\n")
        ctx = json.loads(run(json.dumps({"cwd": str(root)}))[1])["hookSpecificOutput"]["additionalContext"]
        self.assertLess(len(ctx.encode("utf-8")), 1300)
        self.assertTrue(ctx.endswith("[cut]"))
        for bad in ("not json", "[]", json.dumps({"cwd": 42})):
            self.assertEqual(run(bad)[0], 0)


if __name__ == "__main__":
    unittest.main()
