"""Tests for scripts/kit.py: the repository check passes, guard installs without overwriting, installed hooks work."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "scripts" / "kit.py"


def kit(*args):
    return subprocess.run([sys.executable, "-I", str(KIT), *args], capture_output=True, text=True)


class KitTest(unittest.TestCase):
    def test_check_passes(self):
        r = kit("check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_guard_installs_tools_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = kit("guard", "ci-github", tmp)
            self.assertEqual(first.returncode, 0, first.stdout)
            for rel in (".averforge-guard/risk_gate.py", ".averforge-guard/averforge_check.py",
                        ".github/workflows/averforge.yml"):
                self.assertTrue((Path(tmp) / rel).exists(), rel)
            wf = Path(tmp) / ".github/workflows/averforge.yml"
            wf.write_text("# my own workflow\n", encoding="utf-8")
            second = kit("guard", "ci-github", tmp)
            self.assertIn("skipped  .github/workflows/averforge.yml", second.stdout)
            self.assertEqual(wf.read_text(encoding="utf-8"), "# my own workflow\n")

    def test_unknown_guard_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(kit("guard", "nope", tmp).returncode, 2)

    @unittest.skipUnless(shutil.which("sh"), "needs a POSIX sh (Git Bash on Windows)")
    def test_installed_hook_commands_run_as_written(self):
        """Each tool's installed hook command, run as the tool runs it, asks or denies a risky call."""
        risky = json.dumps({"tool_name": "Bash", "tool_input": {"command": "terraform destroy"}})
        safe = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}})
        for tool in ("claude", "codex", "copilot", "cursor", "gemini", "antigravity"):
            with tempfile.TemporaryDirectory() as tmp:
                kit("guard", tool, tmp)
                text = "".join(f.read_text(encoding="utf-8") for f in Path(tmp).rglob("*.json"))
                # sh commands only; Copilot's separate "powershell" variant isn't run here
                commands = [json.loads(f'"{c}"') for c in re.findall(r'"(?:command|bash)":\s*"((?:[^"\\]|\\.)*)"', text)
                            if "risk_gate.py" in c]
                self.assertTrue(commands, tool)
                if tool == "cursor":  # reviewers come with Cursor's per-agent read-only switch
                    for name in ("code-reviewer", "security-reviewer"):
                        self.assertIn("readonly: true", (Path(tmp) / f".cursor/agents/{name}.md").read_text(encoding="utf-8"))
                for cmd in commands:
                    run = lambda payload: subprocess.run([shutil.which("sh"), "-c", cmd], input=payload, cwd=tmp, text=True,
                                                         capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": tmp})
                    r = run(risky)
                    if tool in ("codex", "cursor", "gemini"):
                        self.assertEqual(r.returncode, 2, f"{tool}: {cmd}\n{r.stdout}{r.stderr}")
                    else:
                        self.assertEqual(r.returncode, 0, f"{tool}: {cmd}\n{r.stderr}")
                        self.assertRegex(r.stdout, r'"(permissionDecision|decision)": "(ask|force_ask)"', f"{tool}: {cmd}")
                    r = run(safe)
                    self.assertEqual((r.returncode, r.stdout), (0, ""), f"{tool} safe call: {cmd}\n{r.stderr}")

    def test_installed_checker_runs_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit("guard", "ci-gitlab", tmp)
            r = subprocess.run([sys.executable, "-I", str(Path(tmp) / ".averforge-guard/averforge_check.py"),
                                "evidence", tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
