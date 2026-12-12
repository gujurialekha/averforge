"""Tests for scripts/kit.py: the repository check passes, guard installs without overwriting, installed hooks work."""
import datetime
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

    def test_advisory_guard_adds_rules_not_the_hook(self):
        """Hookless agents get the checker, AGENTS.md rules marked advisory and (Kilo) its agents, never a hook."""
        with tempfile.TemporaryDirectory() as tmp:
            r = kit("guard", "kilo", tmp)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("advisory, not enforced", (Path(tmp) / "AGENTS.md").read_text(encoding="utf-8").lower())
            self.assertFalse((Path(tmp) / ".averforge-guard/risk_gate.py").exists())
            self.assertTrue((Path(tmp) / ".averforge-guard/averforge_check.py").exists())
            reviewer = (Path(tmp) / ".kilo/agents/code-reviewer.md").read_text(encoding="utf-8")
            self.assertIn("edit: deny", reviewer)
            self.assertIn("bash: deny", reviewer)

    def test_reviewers_are_read_only_in_every_rendered_agent(self):
        """Each tool's generated reviewer gets only that tool's read tools."""
        a = ROOT / "adapters"
        text = lambda rel: (a / rel).read_text(encoding="utf-8")
        for name in ("code-reviewer", "security-reviewer", "design-reviewer"):
            self.assertIn('tools: ["read", "search"]', text(f"copilot/.github/agents/{name}.agent.md"))
            self.assertIn("tools: read-only", text(f"factory/.factory/droids/{name}.md"))
            self.assertIn("tools: Read, Grep, Glob, Skill\n", text(f"trae/.trae/agents/{name}.md"))
            self.assertEqual(json.loads(text(f"kiro/.kiro/agents/{name}.json"))["tools"], ["read"])
            for rel in (f"gemini/.gemini/agents/{name}.md", f"devin/.devin/agents/{name}.md"):
                listed = text(rel).split("\n---\n", 1)[0].split("tools:\n", 1)[1]
                self.assertNotRegex(listed, r"write|replace|edit|shell|exec", rel)

    @unittest.skipUnless(shutil.which("sh"), "needs a POSIX sh (Git Bash on Windows)")
    def test_installed_hook_commands_run_as_written(self):
        """Each tool's installed hook command, run as the tool runs it, asks or denies a risky call."""
        risky = json.dumps({"tool_name": "Bash", "tool_input": {"command": "terraform destroy"}})
        safe = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}})
        for tool in ("claude", "codex", "copilot", "cursor", "gemini", "antigravity", "factory", "trae", "devin", "kiro"):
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
                    if tool in ("codex", "cursor", "gemini", "devin", "kiro"):
                        self.assertEqual(r.returncode, 2, f"{tool}: {cmd}\n{r.stdout}{r.stderr}")
                    else:
                        self.assertEqual(r.returncode, 0, f"{tool}: {cmd}\n{r.stderr}")
                        self.assertRegex(r.stdout, r'"(permissionDecision|decision)": "(ask|force_ask)"', f"{tool}: {cmd}")
                    r = run(safe)
                    quiet = '{"decision": "allow"}\n' if tool == "antigravity" else ""
                    self.assertEqual((r.returncode, r.stdout), (0, quiet), f"{tool} safe call: {cmd}\n{r.stderr}")

    @unittest.skipUnless(shutil.which("sh"), "needs a POSIX sh (Git Bash on Windows)")
    def test_plugin_hook_commands_run_as_written(self):
        """Each plugin's own hook, run the way its tool runs it (Antigravity: from the plugin root), guards the project."""
        hooks = {"hooks/claude.json": "claude", "hooks/codex.json": "codex", "hooks/cursor.json": "cursor",
                 "com.github.copilot/hooks/hooks.json": "copilot", "hooks.json": "antigravity"}
        env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(ROOT), "PLUGIN_ROOT": str(ROOT), "CURSOR_PLUGIN_ROOT": str(ROOT)}
        for rel, tool in hooks.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            commands = [json.loads(f'"{c}"') for c in re.findall(r'"(?:command|bash)":\s*"((?:[^"\\]|\\.)*)"', text)]
            handoff = [c for c in commands if "handoff.py" in c]
            commands = [c for c in commands if "risk_gate.py" in c]
            self.assertEqual(len(commands), 1, rel)
            for c in handoff:  # SessionStart: the Handoff notes reach the agent
                with tempfile.TemporaryDirectory() as tmp:
                    (Path(tmp) / ".averforge").mkdir()
                    (Path(tmp) / ".averforge/state.md").write_text("## Handoff\n- Next step: run T4\n", encoding="utf-8")
                    r = subprocess.run([shutil.which("sh"), "-c", c], input=json.dumps({"cwd": tmp}), cwd=ROOT,
                                       text=True, capture_output=True, env=env)
                self.assertEqual(r.returncode, 0, f"{rel}\n{r.stderr}")
                self.assertIn("Next step: run T4", r.stdout, rel)
            self.assertEqual(len(handoff), 1 if tool in ("claude", "codex", "antigravity") else 0, rel)
            with tempfile.TemporaryDirectory() as tmp:
                risky = json.dumps({"tool_name": "Bash", "tool_input": {"command": "terraform destroy"}, "cwd": tmp})
                r = subprocess.run([shutil.which("sh"), "-c", commands[0]], input=risky, cwd=ROOT, text=True,
                                   capture_output=True, env=env)
            if tool in ("codex", "cursor"):
                self.assertEqual(r.returncode, 2, f"{rel}\n{r.stdout}{r.stderr}")
            else:
                self.assertEqual(r.returncode, 0, f"{rel}\n{r.stderr}")
                self.assertRegex(r.stdout, r'"(permissionDecision|decision)": "(ask|force_ask)"', rel)

    def test_claude_plugin_hook_commands_meet_the_directory_rules(self):
        """The Claude plugin directory blocks a hook command with a variable other than ${CLAUDE_PLUGIN_ROOT}, a
        command substitution, a wildcard or an inline program; every path must start at ${CLAUDE_PLUGIN_ROOT}."""
        text = (ROOT / "hooks/claude.json").read_text(encoding="utf-8")
        commands = [json.loads(f'"{c}"') for c in re.findall(r'"command":\s*"((?:[^"\\]|\\.)*)"', text)]
        self.assertEqual(len(commands), 2)
        for c in commands:
            self.assertEqual(re.findall(r"\$\{?(\w+)", c), ["CLAUDE_PLUGIN_ROOT"] * c.count("$"), c)
            self.assertNotRegex(c, r"`|\$\(|[*?]| -c\b|;|\|\|", c)
            self.assertRegex(c, r'^sh "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/run\.sh" "\$\{CLAUDE_PLUGIN_ROOT\}/hooks/\w+\.py"', c)

    @unittest.skipUnless(shutil.which("sh"), "needs a POSIX sh (Git Bash on Windows)")
    def test_hook_commands_block_without_python(self):
        """With neither python3 nor python on PATH, every risk-gate hook blocks instead of letting the call through."""
        hooks = {"hooks/claude.json": "claude", "hooks/codex.json": "codex", "hooks/cursor.json": "cursor",
                 "com.github.copilot/hooks/hooks.json": "copilot", "hooks.json": "antigravity",
                 "adapters/claude/.claude/settings.json": "claude", "adapters/codex/.codex/hooks.json": "codex",
                 "adapters/cursor/.cursor/hooks.json": "cursor", "adapters/gemini/.gemini/settings.json": "gemini",
                 "adapters/antigravity/.agents/hooks.json": "antigravity",
                 "adapters/copilot/.github/hooks/averforge-guard.json": "copilot",
                 "adapters/factory/.factory/hooks.json": "factory", "adapters/trae/.trae/hooks.json": "trae",
                 "adapters/devin/.devin/hooks.v1.json": "devin", "adapters/kiro/.kiro/hooks/averforge-guard.json": "kiro"}
        with tempfile.TemporaryDirectory() as empty:
            env = {"PATH": empty, "CLAUDE_PLUGIN_ROOT": str(ROOT), "PLUGIN_ROOT": str(ROOT)}
            for rel, tool in hooks.items():
                text = (ROOT / rel).read_text(encoding="utf-8")
                commands = [json.loads(f'"{c}"') for c in re.findall(r'"(?:command|bash)":\s*"((?:[^"\\]|\\.)*)"', text)]
                commands = [c for c in commands if "risk_gate.py" in c]
                self.assertEqual(len(commands), 1, rel)
                # A command that starts `sh ...` needs sh itself, which every tool's hook shell has; name it in full.
                command = re.sub(r"^sh ", f'"{Path(shutil.which("sh")).as_posix()}" ', commands[0])
                r = subprocess.run([shutil.which("sh"), "-c", command], input="{}", cwd=ROOT, text=True,
                                   capture_output=True, env=env)
                if tool in ("claude", "codex", "cursor", "gemini", "factory", "trae", "devin", "kiro"):
                    self.assertEqual(r.returncode, 2, f"{rel}\n{r.stdout}{r.stderr}")
                    self.assertIn("python3 or python not found", r.stderr, rel)
                else:
                    self.assertEqual(r.returncode, 0, f"{rel}\n{r.stderr}")
                    self.assertRegex(r.stdout, r'"(permissionDecision|decision)": "deny"', rel)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_installed_opencode_plugin(self):
        """The installed OpenCode plugin, given a stand-in ctx, asks on a risky permission check, leaves a safe one
        alone, and denies when no Python is found."""
        script = """
const [plugin, dir, risky] = process.argv.slice(2)
const { default: p } = await import(new URL("file:///" + plugin.replace(/\\\\/g, "/")))
let hook
await p.setup({ location: { directory: dir }, permission: { hook: async (name, cb) => { if (name === "evaluate") hook = cb } } })
const ev = { action: "shell", resources: [risky === "1" ? "terraform destroy" : "git status"], agent: "build", effect: "allow" }
await hook(ev)
console.log(JSON.stringify({ effect: ev.effect, message: ev.message ?? "" }))
"""
        with tempfile.TemporaryDirectory() as tmp:
            kit("guard", "opencode", tmp)
            plugin = Path(tmp) / ".opencode/plugins/averforge-guard.js"
            self.assertTrue((Path(tmp) / ".opencode/agents/code-reviewer.md").exists())
            mjs = plugin.with_suffix(".mjs")  # Node needs .mjs for ESM outside a "type": "module" package
            shutil.copyfile(plugin, mjs)
            (Path(tmp) / "run.mjs").write_text(script, encoding="utf-8")
            node = shutil.which("node")

            def run(risky, env=None):
                r = subprocess.run([node, str(Path(tmp) / "run.mjs"), str(mjs), tmp, risky], capture_output=True,
                                   text=True, cwd=tmp, env=env or os.environ)
                self.assertEqual(r.returncode, 0, r.stderr)
                return json.loads(r.stdout)
            self.assertEqual(run("1")["effect"], "ask")
            self.assertEqual(run("0"), {"effect": "allow", "message": ""})
            with tempfile.TemporaryDirectory() as empty:  # no python on PATH: the call is denied
                out = run("1", {**os.environ, "PATH": empty})
            self.assertEqual(out["effect"], "deny")
            self.assertIn("python3 or python not found", out["message"])

    def test_generated_agents(self):
        """Codex agent TOML and Antigravity agent files: required fields, and reviewers stay read-only."""
        codex = sorted((ROOT / "adapters/codex/.codex/agents").glob("*.toml"))
        antigravity = sorted((ROOT / "adapters/antigravity/.agents/agents").glob("*.md"))
        roles = sorted(p.stem for p in (ROOT / "adapters/roles").glob("*.md"))
        self.assertEqual([p.stem for p in codex], [r.replace("-", "_") for r in roles])
        self.assertEqual([p.stem for p in antigravity], roles)
        try:
            import tomllib
        except ImportError:  # Python < 3.11: check the shape only
            tomllib = None
        for f in codex:
            text = f.read_text(encoding="utf-8")
            if tomllib:
                doc = tomllib.loads(text)
                self.assertEqual(doc["name"], f.stem)
                self.assertTrue(doc["description"] and doc["developer_instructions"].startswith("# Role:"), f.name)
                self.assertIn(doc["model_reasoning_effort"], {"low", "medium", "high"}, f.name)
            else:
                self.assertRegex(text, rf'(?m)^name = "{f.stem}"$')
                self.assertRegex(text, r"(?m)^developer_instructions = '''$")
                self.assertTrue(text.rstrip().endswith("'''"), f.name)
        for f in antigravity:
            head = f.read_text(encoding="utf-8").split("\n---\n", 1)[0]
            self.assertIn(f"name: {f.stem}\n", head)
            self.assertIn("subagent: true\n", head)
            if f.stem.endswith("-reviewer"):
                self.assertNotRegex(head, r"(edit_file|write_file|run_command)", f.name)
        opencode = sorted((ROOT / "adapters/opencode/.opencode/agents").glob("*.md"))
        self.assertEqual([p.stem for p in opencode], roles)
        for f in opencode:
            head = f.read_text(encoding="utf-8").split("\n---\n", 1)[0]
            self.assertIn("mode: subagent\n", head)
            if f.stem.endswith("-reviewer"):  # read-only: edit and shell denied
                for action in ("edit", "shell"):
                    self.assertIn(f'  - action: {action}\n    resource: "*"\n    effect: deny\n', head, f.name)

    def test_installed_checker_runs_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit("guard", "ci-gitlab", tmp)
            r = subprocess.run([sys.executable, "-I", str(Path(tmp) / ".averforge-guard/averforge_check.py"),
                                "evidence", tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)


sys.path.insert(0, str(ROOT / "scripts"))
import kit as kitmod  # noqa: E402


class ClaudePluginsTest(unittest.TestCase):
    """Claude Code single-skill plugins: marketplace entries that point at skills/<skill>/ (no copies), beside the
    full `averforge` plugin; the hook once, in plugins/averforge-guard."""
    PLUGINS = ROOT / "plugins"
    GUARD = "averforge-guard"
    COMPONENT_DIRS = {"agents", "commands", "hooks", "skills", "bin", "output-styles", "themes", "monitors"}

    def manifest(self, path):
        return json.loads(path.read_text(encoding="utf-8"))

    def files(self, folder):
        return {p.relative_to(folder).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
                for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}

    def knowledge_skills(self):
        return sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir() and p.name != "averforge")

    def entries(self):
        return {p["name"]: p for p in self.manifest(ROOT / ".claude-plugin/marketplace.json")["plugins"]}

    def test_each_knowledge_skill_is_a_plugin_that_needs_the_guard(self):
        version = self.manifest(ROOT / ".claude-plugin/plugin.json")["version"]
        entries = self.entries()
        for skill in self.knowledge_skills():
            e, folder = entries[skill], ROOT / "skills" / skill
            self.assertEqual(e["source"], f"./skills/{skill}", skill)
            self.assertEqual(e["description"], kitmod.frontmatter(folder / "SKILL.md")[0]["description"], skill)
            # The range lives in plugin.json: Claude Code enforces it at load only there (an entry-only range is not).
            self.assertNotIn("dependencies", e, skill)
            self.assertNotIn("version", e, skill)
            m = self.manifest(folder / ".claude-plugin/plugin.json")
            self.assertEqual((m["name"], m["version"], m["description"]), (skill, version, e["description"]), skill)
            self.assertEqual(m["dependencies"], [{"name": self.GUARD, "version": f"^{version}"}], skill)
            # No component folders: a plugin folder with SKILL.md at its root loads as one skill.
            self.assertFalse(self.COMPONENT_DIRS & {d.name for d in folder.iterdir() if d.is_dir()}, skill)
        self.assertEqual(sorted(p.name for p in self.PLUGINS.iterdir()), [self.GUARD], "no skill copies in plugins/")

    def test_guard_plugin_carries_the_hook_once(self):
        g = self.PLUGINS / self.GUARD
        m = self.manifest(g / ".claude-plugin/plugin.json")
        self.assertEqual(m["name"], self.GUARD)
        self.assertNotIn("dependencies", m)
        self.assertFalse((g / "skills").exists())
        self.assertEqual(self.manifest(g / "hooks/hooks.json"), self.manifest(ROOT / "hooks/claude.json"))
        for name in ("run.sh", "risk_gate.py", "handoff.py"):
            self.assertEqual(self.files(g / "hooks")[name], self.files(ROOT / "hooks")[name], name)
        self.assertEqual(self.manifest(ROOT / ".claude-plugin/plugin.json")["hooks"], "./hooks/claude.json",
                         "the full plugin keeps its own hook")

    @unittest.skipUnless(shutil.which("sh"), "needs a POSIX sh (Git Bash on Windows)")
    def test_guard_plugin_hook_runs_from_its_own_folder(self):
        g = self.PLUGINS / self.GUARD
        env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(g)}
        text = (g / "hooks/hooks.json").read_text(encoding="utf-8")
        command = [json.loads(f'"{c}"') for c in re.findall(r'"command":\s*"((?:[^"\\]|\\.)*)"', text)
                   if "risk_gate.py" in c][0]
        with tempfile.TemporaryDirectory() as tmp:
            risky = json.dumps({"tool_name": "Bash", "tool_input": {"command": "terraform destroy"}, "cwd": tmp})
            r = subprocess.run([shutil.which("sh"), "-c", command], input=risky, cwd=tmp, text=True,
                               capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r'"permissionDecision": "ask"')

    def test_each_plugin_folder_has_a_directory_readme(self):
        """The plugin directory blocks a plugin folder without a README of 40+ words outside code blocks. An installed
        plugin gets only its own folder, so links must be absolute."""
        for folder in [ROOT / "skills" / s for s in self.knowledge_skills()] + [self.PLUGINS / self.GUARD]:
            text = (folder / "README.md").read_text(encoding="utf-8")
            prose = re.sub(r"```.*?```", "", text, flags=re.S)
            self.assertGreaterEqual(len(prose.split()), 40, folder.name)
            self.assertTrue(text.startswith(f"# {folder.name}\n"), folder.name)
            for link in re.findall(r"\]\(([^)]+)\)", text):
                self.assertTrue(link.startswith("https://"), f"{folder.name}: {link}")

    def test_marketplace_lists_every_plugin(self):
        entries = {name: e.get("source") for name, e in self.entries().items()}
        self.assertEqual(entries.pop("averforge"), "./")
        expected = {name: f"./skills/{name}" for name in self.knowledge_skills()}
        expected[self.GUARD] = f"./plugins/{self.GUARD}"
        self.assertEqual(entries, expected)


class VersionTest(unittest.TestCase):
    def test_skills_carry_the_plugin_version(self):
        """A release bumps the manifests; every skill's metadata.version must move with them."""
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        self.assertEqual(version, "2.1.0")
        self.assertEqual(kitmod.version_problems(version), [])
        self.assertTrue(kitmod.version_problems("9.9.9"))
        self.assertEqual(kitmod.averforge_check.skill_version('---\nname: x\nmetadata:\n  version: "2.1.0"\n---\n'), "2.1.0")
        self.assertIsNone(kitmod.averforge_check.skill_version("---\nname: x\n---\n"))


class SkillWritingTest(unittest.TestCase):
    def test_reference_links_say_when_to_read_them(self):
        """A bare link gives the model no reason to open one reference over another."""
        sample = "- [references/A.md](references/A.md)\n- [references/B.md](references/B.md): what B answers\n"
        self.assertEqual(kitmod.bare_reference_links(sample), ["references/A.md"])
        for f in sorted((ROOT / "skills").glob("*/SKILL.md")):
            self.assertEqual(kitmod.bare_reference_links(f.read_text(encoding="utf-8")), [], f.parent.name)

    def test_every_checker_command_runs_through_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            for cmd in ("debt", "security-check", "tokens-check"):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "kit.py"), cmd, tmp], capture_output=True, text=True)
                self.assertNotIn("Build and check the averforge skills", r.stdout, cmd)  # not kit's usage text
        self.assertTrue(set(kitmod.averforge_check.COMMANDS) >= {"debt", "security-check", "tokens-check", "ui-lint"})


class ReadmeCountsTest(unittest.TestCase):
    COUNTS = {"skills": 11, "knowledge": 10, "agents": 10, "builders": 7, "reviewers": 3, "evals": 59}

    def test_readme_counts_match_the_disk(self):
        self.assertEqual(kitmod.readme_count_problems((ROOT / "README.md").read_text(encoding="utf-8")), [])

    def test_wrong_counts_are_named_with_their_line(self):
        text = ("Eleven Agent Skills here.\nThe nine specialist agents, and the nine roles as subagents.\n"
                "Two read-only reviewers; at most four agents in parallel.\nTwelve eval cases. Seven builder roles.\n")
        problems = kitmod.readme_count_problems(text, self.COUNTS)
        self.assertEqual(len(problems), 4, problems)  # nine agents, nine roles, two reviewers, twelve eval cases
        self.assertTrue(any(p.startswith("README.md:2:") and "nine" in p and "10" in p for p in problems), problems)
        self.assertTrue(any(p.startswith("README.md:4:") and "Twelve eval cases" in p for p in problems), problems)
        self.assertFalse(any("four agents" in p for p in problems))


class StalenessTest(unittest.TestCase):
    SCHEDULE = ("# Review schedule\n\nValues are as of November 2026.\n\n## Regulation (check every quarter)\n\n"
                "## Standards and specifications (check every six months)\n\n## After any major cloud outage\n")

    def warn(self, today, text=None, refs=()):
        return kitmod.staleness_warnings(datetime.date.fromisoformat(today), text or self.SCHEDULE, refs)

    def test_schedule_sections_fall_due_after_their_cadence(self):
        self.assertEqual(self.warn("2027-02-28"), [])
        due = self.warn("2027-03-01")
        self.assertEqual(len(due), 1, due)
        self.assertIn("Regulation", due[0])
        self.assertEqual(len(self.warn("2027-06-01")), 2)

    def test_dated_reference_falls_due(self):
        ref = ("skills/x/references/web-top10.md", "# Title\n\nCurrent as of December 2026; check every six months.\n")
        self.assertFalse([w for w in self.warn("2027-06-30", refs=[ref]) if "web-top10.md" in w])
        self.assertTrue(any("web-top10.md" in w for w in self.warn("2027-07-01", refs=[ref])))

    def test_security_references_carry_a_date(self):
        for name in ("web-top10.md", "api-security.md"):
            text = (ROOT / "skills/averforge-security/references" / name).read_text(encoding="utf-8")
            self.assertRegex(text, kitmod.AS_OF_LINE.pattern, name)


class StandaloneSkillTest(unittest.TestCase):
    """Each skill installs on its own (npx skills add ... --skill <name>) with no link leaving its folder."""
    SKILL_NAMES = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())

    def test_each_skill_copied_alone_has_no_outside_links(self):
        for name in self.SKILL_NAMES:
            with tempfile.TemporaryDirectory() as tmp:
                alone = Path(tmp) / name
                shutil.copytree(ROOT / "skills" / name, alone)
                self.assertEqual(kitmod.standalone_problems(alone), [], name)

    def test_outside_links_and_repo_paths_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "averforge-x"
            (d / "references").mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: averforge-x\ndescription: A test skill.\n---\n"
                                        "[ok](references/a.md) [gone](references/b.md) [out](../averforge-y/SKILL.md)\n"
                                        "See `skills/averforge-y/references/c.md` and [web](https://example.com).\n"
                                        "Run `python scripts/kit.py guard ci-github .` and read the security "
                                        "skill's `references/api-security.md`.\n",
                                        encoding="utf-8")
            (d / "references/a.md").write_text("[back](../SKILL.md) [anchor](#top)\n", encoding="utf-8")
            found = [p.split(": ", 1)[1] for p in kitmod.standalone_problems(d)]
            self.assertEqual(sorted(found), ["links outside the skill: ../averforge-y/SKILL.md",
                                             "links to missing references/b.md",
                                             "names a repository path: skills/averforge-y/references/c.md",
                                             "points into another skill's folder: references/api-security.md",
                                             "runs scripts/kit.py, which a skill installed alone doesn't have: "
                                             "python scripts/kit.py guard ci-github ."])

    def test_frontmatter_outside_the_spec_and_plugin_paths_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "averforge-x"
            (d / "scripts").mkdir(parents=True)
            (d / "SKILL.md").write_text(f"---\nname: Averforge_X\ndescription: \ncompatibility: {'x' * 501}\n"
                                        f"user-invocable: true\n---\n" + "word " * 4100, encoding="utf-8")
            (d / "scripts/run.sh").write_text('python "${CLAUDE_PLUGIN_ROOT}/hooks/x.py"\n', encoding="utf-8")
            found = " | ".join(kitmod.standalone_problems(d))
            for expected in ("must be the folder name", "description must be 1-1,024", "compatibility over 500",
                             "scripts/run.sh: uses ${CLAUDE_PLUGIN_ROOT}",
                             "fields outside the Agent Skills spec: user-invocable", "the spec recommends under 5000"):
                self.assertIn(expected, found)
            (d / "SKILL.md").unlink()
            self.assertIn("SKILL.md: missing", " | ".join(kitmod.standalone_problems(d)))

    def test_skill_governance_metadata(self):
        text = '---\nname: x\nmetadata:\n  version: "2.1.0"\n  owner: "me"\n  risk-tier: high\n---\nbody\n'
        self.assertEqual(kitmod.skill_metadata(text), {"version": "2.1.0", "owner": "me", "risk-tier": "high"})
        self.assertEqual(kitmod.skill_metadata("---\nname: x\n---\n"), {})
        errors, warnings = kitmod.governance_problems(datetime.date(2026, 12, 12))
        self.assertEqual((errors, warnings), ([], []))  # every shipped skill has all three, none overdue
        _, late = kitmod.governance_problems(datetime.date(2099, 1, 1))
        self.assertEqual(len(late), len(self.SKILL_NAMES))  # an overdue review warns, never fails

    def test_version_like_skill_names_are_rejected(self):
        for name in ("latest", "v2", "v2.1.0", "2.1.0", "next"):
            self.assertTrue(kitmod.version_like(name), name)
        for name in ("averforge", "averforge-plan", "averforge-v2-notes"):
            self.assertFalse(kitmod.version_like(name), name)

    def test_skills_are_versioned_triggerable_and_say_how_they_work_alone(self):
        versions = set()
        for name in self.SKILL_NAMES:
            head, body = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")[4:].split("\n---\n", 1)
            self.assertNotIn("user-invocable", head, name)
            m = re.search(r'(?m)^metadata:\n\s+version:\s*"([^"]+)"', head)
            self.assertTrue(m, f"{name}: metadata.version")
            versions.add(m.group(1))
            if name != "averforge":
                self.assertNotIn("not for direct use", head, name)
                self.assertRegex(head, r"Use when", name)
                self.assertIn("## Used on its own", body, name)
        self.assertEqual(versions, {"2.1.0"})

    def test_entry_skill_checks_for_every_sibling(self):
        text = (ROOT / "skills/averforge/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("[references/bootstrap.md](references/bootstrap.md)",
                      text.split("## Step 0", 1)[1].split("\n2. ", 1)[0])  # Step 0 sends the agent there
        step0 = (ROOT / "skills/averforge/references/bootstrap.md").read_text(encoding="utf-8").split("\n2. ", 1)[0]
        for name in self.SKILL_NAMES:
            if name != "averforge":
                self.assertRegex(step0, rf"\b{name}\b", name)
        self.assertIn("npx skills add gujurialekha/averforge --skill '*'", step0)
        self.assertIn("never delete a skill folder yourself", step0)

    def test_skill_copies_of_the_checker_run_on_their_own(self):
        source = (ROOT / "scripts/averforge_check.py").read_text(encoding="utf-8")
        for skill in ("averforge", "averforge-frontend"):
            copy = ROOT / "skills" / skill / "scripts/averforge_check.py"
            self.assertEqual(copy.read_text(encoding="utf-8"), source, skill)
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copytree(ROOT / "tests/fixtures/ui/clean", Path(tmp) / "p")
                alone = Path(tmp) / skill
                shutil.copytree(ROOT / "skills" / skill, alone)
                r = subprocess.run([sys.executable, "-I", str(alone / "scripts/averforge_check.py"), "ui-lint",
                                    str(Path(tmp) / "p")], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class UpgradeTest(unittest.TestCase):
    """A 1.0 project's state.md, filled in, upgraded to this version: everything added, nothing changed."""
    FIXTURE = ROOT / "tests" / "fixtures" / "state-1.0.md"

    def project(self, crlf=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = Path(tmp.name) / ".averforge" / "state.md"
        state.parent.mkdir()
        text = self.FIXTURE.read_text(encoding="utf-8")
        state.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
        return Path(tmp.name), state

    def test_dry_run_lists_and_changes_nothing(self):
        root, state = self.project()
        before = state.read_bytes()
        r = kit("upgrade", str(root))
        self.assertEqual(r.returncode, 0, r.stderr)
        for want in ("add section ## Handoff", "add section ## Setup", "add section ## Run",
                     "add to ## Check commands: - Architecture check:", "add to ## Phase: - Default tier:"):
            self.assertIn(want, r.stdout)
        self.assertEqual(state.read_bytes(), before)

    def test_write_keeps_every_line_and_satisfies_doctor(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import averforge_check as wc
        old = self.FIXTURE.read_text(encoding="utf-8").splitlines()
        for crlf in (False, True):
            root, state = self.project(crlf)
            self.assertEqual(kit("upgrade", str(root), "--write").returncode, 0)
            raw = state.read_bytes().decode("utf-8")
            self.assertEqual("\r\n" in raw, crlf)  # line endings kept
            new = raw.splitlines()
            it = iter(new)
            self.assertTrue(all(line in it for line in old), "an existing line was changed, moved or lost")
            self.assertEqual([line[3:] for line in new if line.startswith("## ")], list(wc.STATE_SECTIONS))
            for kept in ("- Tests: pytest -q", "| W-01 | No E2E until the checkout exists", "- [x] card payments",
                         "- Current phase: P2 Build"):
                self.assertEqual(sum(line.startswith(kept) for line in new), 1, kept)
            self.assertNotIn("- Tests:", [line.strip() for line in new])  # a filled value isn't added again, empty
            self.assertNotIn("\n\n\n", raw.replace("\r\n", "\n"))
            r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "averforge_check.py"), "doctor",
                                str(root)], capture_output=True, text=True)
            self.assertNotIn("section(s)", r.stdout)
            self.assertIn("nothing to add", kit("upgrade", str(root), "--write").stdout)  # a second run is a no-op

    def test_run_section_gains_the_engagement_lines(self):
        root, state = self.project()
        kit("upgrade", str(root), "--write")
        text = state.read_text(encoding="utf-8")
        text = text.replace("- Assessment scope:\n- Authorised by:\n- Expires:\n- Intrusive: no\n", "")  # a 2.0-beta project
        state.write_text(text, encoding="utf-8")
        r = kit("upgrade", str(root))
        for want in ("Assessment scope:", "Authorised by:", "Expires:", "Intrusive: no"):
            self.assertIn(f"add to ## Run: - {want}", r.stdout)

    def test_ui_gate_settings_are_added(self):
        root, state = self.project()
        kit("upgrade", str(root), "--write")
        text = state.read_text(encoding="utf-8")
        state.write_text(text.replace("- UI:\n", "").replace("- UI lint:\n- UI render check:\n", ""), encoding="utf-8")
        r = kit("upgrade", str(root))
        self.assertIn("add to ## Stack: - UI:", r.stdout)
        self.assertIn("add to ## Check commands: - UI lint:", r.stdout)
        self.assertIn("add to ## Check commands: - UI render check:", r.stdout)


class AgentMatrixTest(unittest.TestCase):
    """scripts/agents.json is the one list of supported agents: the README table comes from it, the website and the
    guard targets are checked against it."""
    SITE = ('<section class="install-panel" id="panel-a"><h3>Alpha</h3><dl><dt>Safety hook included:</dt>'
            '<dd>Yes, <code>asks</code> first.</dd></dl></section>'
            '<section class="install-panel" id="panel-b"><h3>Beta and Gamma</h3></section>')

    def agent(self, **kw):
        a = {"id": "alpha", "name": "Alpha", "status": "docs", "site": "panel-a", "install": "`x@{tag}`",
             "skills": [".agents/skills"], "logo": "No", "hook": "Yes, `asks` first", "guard": "claude",
             "detect": {"paths": [], "commands": []}}
        a.update(kw)
        return a

    def test_real_matrix_has_no_problems_and_every_guard_target(self):
        agents = kitmod.agent_matrix()
        self.assertEqual(kitmod.agent_problems(agents, kitmod.read(kitmod.SITE),
                                                  kitmod.GUARD_TARGETS + kitmod.ADVISORY_TARGETS), [])
        self.assertEqual(len({a["id"] for a in agents}), len(agents))

    def test_readme_table_is_generated_with_the_tag(self):
        readme = "intro\n" + kitmod.README_TABLE[0] + "\nold row\n" + kitmod.README_TABLE[1] + "\nafter\n"
        out = kitmod.with_agents_table(readme, [self.agent(status="unverified")], "v9.9.9")
        self.assertIn("| Alpha | No, paths unconfirmed | `x@v9.9.9` | `.agents/skills` (unverified) | No "
                      "| Yes, `asks` first |", out)
        self.assertNotIn("old row", out)
        self.assertTrue(out.startswith("intro\n") and out.endswith("after\n"))

    def test_drift_is_found(self):
        cases = [
            ([self.agent(hook="Not available")], "safety hook says"),
            ([self.agent(name="Delta")], "doesn't name Delta"),
            ([self.agent(site="panel-z")], "no install panel #panel-z"),
            ([self.agent(guard="nope")], "is not a kit.py guard target"),
            ([self.agent(status="maybe")], "status must be one of"),
            ([self.agent(skills=["~/.x/skills"])], "project-relative"),
            ([self.agent(), self.agent()], "listed twice"),
            ([{k: v for k, v in self.agent().items() if k != "logo"}], "keys must be"),
        ]
        for agents, expected in cases:
            found = kitmod.agent_problems(agents, self.SITE, ["claude"])
            self.assertTrue(any(expected in p for p in found), (expected, found))
        found = kitmod.agent_problems([self.agent(guard=None)], self.SITE, ["claude"])
        self.assertTrue(any("no agent uses the guard target 'claude'" in p for p in found), found)

    def test_skills_copy_puts_every_skill_in_the_agents_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = kit("skills-copy", "kiro", tmp)
            self.assertEqual(r.returncode, 0, r.stdout)
            skills = sorted(p.name for p in (Path(tmp) / ".kiro/skills").iterdir())
            self.assertEqual(skills, sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir()))
            self.assertFalse(list(Path(tmp).rglob(".claude-plugin")), "plugin manifests are not skill files")
            self.assertEqual(kit("skills-copy", "nope", tmp).returncode, 2)

    def test_skills_bundle_codex_icons_and_openai_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = kit("skills-copy", "codex", tmp)
            self.assertEqual(r.returncode, 0, r.stdout)
            skill_dir = Path(tmp) / ".agents/skills/averforge"
            yaml_path = skill_dir / "agents/openai.yaml"
            self.assertTrue(yaml_path.exists())
            text = yaml_path.read_text(encoding="utf-8")
            self.assertIn('icon_small: "./assets/logo.svg"', text)
            self.assertIn('icon_large: "./assets/logo.png"', text)
            self.assertIn('brand_color: "#F28C28"', text)
            self.assertIn("allow_implicit_invocation: false", text)
            self.assertTrue((skill_dir / "assets/logo.svg").exists())
            self.assertTrue((skill_dir / "assets/logo.png").exists())

    def test_install_detects_agents_shares_one_folder_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            for d in (".claude", ".roo", ".kilo"):
                (Path(tmp) / d).mkdir()
            r = kit("install", tmp)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("agents: Claude Code, Roo Code, Kilo Code", r.stdout)
            self.assertTrue((Path(tmp) / ".claude/skills/averforge/SKILL.md").exists())
            self.assertTrue((Path(tmp) / ".agents/skills/averforge/SKILL.md").exists())  # Roo and Kilo share it
            # Claude Code's copy keeps its two fields; the shared copy holds only spec fields
            self.assertIn("disable-model-invocation: true",
                          (Path(tmp) / ".claude/skills/averforge/SKILL.md").read_text(encoding="utf-8"))
            meta = kitmod.frontmatter(Path(tmp) / ".agents/skills/averforge/SKILL.md")[0]
            self.assertLessEqual(set(meta), kitmod.SPEC_FIELDS)
            self.assertEqual(meta["name"], "averforge")
            self.assertNotIn("allowed-tools", meta)  # Claude Code tool names
            self.assertIn("explicitly asks for Averforge", meta["description"])  # never starts on its own
            self.assertFalse((Path(tmp) / ".roo/skills").exists() or (Path(tmp) / ".kilo/skills").exists())
            self.assertTrue((Path(tmp) / ".averforge-guard/risk_gate.py").exists())  # Claude's guard
            mine = Path(tmp) / ".agents/skills/averforge/SKILL.md"
            mine.write_text("my edit\n", encoding="utf-8")
            again = kit("install", tmp)
            self.assertIn("skipped  .agents/skills/averforge/SKILL.md", again.stdout)
            self.assertEqual(mine.read_text(encoding="utf-8"), "my edit\n")

    def test_install_with_no_agent_found_uses_the_shared_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = kit("install", tmp)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertTrue((Path(tmp) / ".agents/skills/averforge-plan/SKILL.md").exists())
            self.assertFalse((Path(tmp) / ".averforge-guard").exists())
            chosen = kit("install", tmp, "--tools", "gemini")
            self.assertTrue((Path(tmp) / ".gemini/settings.json").exists(), chosen.stdout)

    def test_shared_panel_names_each_agent_without_comparing_hooks(self):
        agents = [self.agent(id="b", name="Beta", site="panel-b", hook="One"),
                  self.agent(id="g", name="Gamma", site="panel-b", hook="Two"), self.agent()]
        self.assertEqual(kitmod.agent_problems(agents, self.SITE, ["claude"]), [])


if __name__ == "__main__":
    unittest.main()
