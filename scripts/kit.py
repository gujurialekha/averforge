"""Build and check the averforge skills from the blueprint, and install the guardrails.

    python scripts/kit.py build                    # regenerate skill references, role files and templates
    python scripts/kit.py check                    # validate skills, agents, hook and guardrails; non-zero exit on failure
    python scripts/kit.py guard <tool> <project>   # copy the risk gate and <tool>'s guardrail files into a project
    python scripts/kit.py skills-copy <agent> <project>   # copy the eleven skills into <agent>'s skill folder
    python scripts/kit.py install <project> [--tools a,b]   # skills once per folder + each agent's guard; agents
                                                   # found in the project unless --tools (ids: scripts/agents.json)
    python scripts/kit.py upgrade <project> [--write]   # add the state.md sections and settings a newer version uses
    python scripts/kit.py doctor <project>         # find stale paths and other problems in a project's agent instruction files
    python scripts/kit.py <any averforge_check.py command> <project>   # evidence, verify, report, ui-lint, debt, ...
                                                   # project checks; see scripts/averforge_check.py

Standard library only. Run from anywhere; paths are resolved from this file.
"""
import datetime
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import averforge_check  # noqa: E402  (same folder; standalone so it can be copied into projects)
from averforge_check import doctor  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINT = ROOT / "averforge-blueprint.md"
REFERENCES = ROOT / "references.md"
SKILLS = ROOT / "skills"
# The ten specialist roles, in one source format (Claude Code's agent format, which its plugin loads as is). build
# renders them into every other tool's agent format under adapters/<tool>/. adapters/ is a folder no tool auto-loads.
ADAPTERS = ROOT / "adapters"
AGENTS = ADAPTERS / "roles"
ROLE_SRC = "adapters/roles"
HOOKS = ROOT / "hooks"
# One manifest per tool. All must share the name and version in .claude-plugin/plugin.json.
MANIFESTS = [".claude-plugin/plugin.json", "plugin.json", ".antigravity-plugin/plugin.json",
             ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json", ".devin-plugin/plugin.json",
             "gemini-extension.json"]
EVAL_GRADERS = {"regex", "file_exists", "tool_used", "tool_order", "llm", "baseline"}
MARKETPLACES = [".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json", ".agents/plugins/marketplace.json"]
PLUGIN_HOOKS = {"hooks/claude.json": "claude", "hooks/codex.json": "codex", "hooks/cursor.json": "cursor",
                "com.github.copilot/hooks/hooks.json": "copilot", "hooks.json": "antigravity",
                "plugins/averforge-guard/hooks/hooks.json": "claude"}
# Closed schemas (additionalProperties: false): agent-plugins.org 1.0.0 and antigravity.google v1.
AGENT_PLUGINS_KEYS = {"$schema", "name", "version", "description", "author", "homepage", "repository",
                      "license", "keywords", "extensions"}
ANTIGRAVITY_KEYS = {"$schema", "name", "displayName", "description", "version", "disabled", "logo",
                    "suggestedPrompts", "skills", "author", "homepage", "repository", "license", "keywords",
                    "extensions"}
DISCIPLINE = SKILLS / "averforge" / "references" / "code-discipline.md"
DISCIPLINE_START = ("<!-- code-discipline: copied from skills/averforge/references/code-discipline.md "
                    "by scripts/kit.py build; edit it there -->")
DISCIPLINE_END = "<!-- /code-discipline -->"
BUILDERS = {"backend-engineer", "frontend-engineer", "qa-engineer", "devops-engineer", "sre-engineer"}
CODEX_EFFORT = {"opus": "high", "sonnet": "medium", "haiku": "low"}   # role model tier -> Codex reasoning effort
# Claude Code tool -> Antigravity tool, from Antigravity's docs (2026-12-03, rechecked 2026-12-12). Glob and Grep have
# no documented name, and the subagent docs warn an unmapped name can hang the subagent, so they are left out.
ANTIGRAVITY_TOOLS = {"Read": "read_file", "Write": "write_file", "Edit": "edit_file", "Bash": "run_command",
                     "WebSearch": "search_web"}
# Claude Code tool -> each tool's subagent tool name, from their custom-agent docs (2026-12-05). A tool with no
# entry is left out, so a role never gets more than its Claude Code tools.
COPILOT_TOOLS = {"Read": "read", "Write": "edit", "Edit": "edit", "Glob": "search", "Grep": "search", "Bash": "execute",
                 "WebSearch": "web"}
GEMINI_TOOLS = {"Read": "read_file", "Write": "write_file", "Edit": "replace", "Glob": "glob", "Grep": "grep_search",
                "Bash": "run_shell_command", "WebSearch": "google_web_search"}
# Devin: on a subagent `allowed-tools` restricts the tool set (docs.devin.ai/cli/subagents, 2026-12-12); on a skill
# it only pre-approves, so it is never written into a SKILL.md for Devin.
DEVIN_TOOLS = {"Read": "read", "Write": "write", "Edit": "edit", "Glob": "glob", "Grep": "grep", "Bash": "exec",
               "WebSearch": "webfetch"}
KIRO_TOOLS = {"Read": "read", "Glob": "read", "Grep": "read", "Write": "write", "Edit": "write", "Bash": "shell",
              "WebSearch": "web"}
KIRO_SKILLS = ["skill://.kiro/skills/**/SKILL.md", "skill://.agents/skills/**/SKILL.md"]
KILO_ACTIONS = {"edit": {"Write", "Edit"}, "bash": {"Bash"}, "webfetch": {"WebSearch"}}   # Kilo permission -> tools
EVALS = ROOT / "evals"
ACTIVATION = EVALS / "activation.json"
FIXTURE = EVALS / "_fixtures" / "shopkit" / "generate.py"
GUARDRAILS = ROOT / "guardrails"   # CI templates; each tool's project files are in adapters/<tool>/
GUARD_SCRIPT = ".averforge-guard/risk_gate.py"
CHECK_SCRIPT = ".averforge-guard/averforge_check.py"
# Size caps (about 4 characters per token), so the skills can't bloat the context agents load.
# Caps in bytes, not characters: Antigravity truncates a preloaded SKILL.md body at 24,000 bytes, and non-ASCII
# characters (dashes, arrows) take 2-3 bytes each.
SKILL_BYTE_CAP = 24_000       # each SKILL.md, loaded whenever the skill runs
SKILL_BODY_TOKENS = 5_000     # agentskills.io: a SKILL.md body under 5,000 tokens (estimated as characters / 4)
# Frontmatter fields the Agent Skills spec defines; its validator (skills-ref) rejects any other.
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Claude Code fields the entry skill needs (no auto-start, the argument hint). Other agents ignore them, and
# skills-copy and install leave them out of copies for any folder but .claude/skills.
CLAUDE_ONLY_FIELDS = {"argument-hint", "disable-model-invocation"}
REFERENCE_BYTE_CAP = 10_000   # each hand-written reference file (about 2,500 tokens), loaded on demand

# Section 2.N of the blueprint follows this prefix order.
PREFIXES = ["DISC", "ARCH", "STACK", "FE", "API", "DATA", "IAM", "SAAS", "SEC", "TEST",
            "GIT", "CICD", "CNT", "CLD", "DEP", "PERF", "OBS", "REL", "PRIV", "INT",
            "DOC", "COST", "LCH", "MNT", "OPS"]

_PREFIX_OWNER = {
    "DISC": "plan",
    "ARCH": "design", "STACK": "design", "DOC": "design",
    "API": "backend", "DATA": "backend", "SAAS": "backend", "INT": "backend",
    "FE": "frontend",
    "IAM": "security", "SEC": "security",
    "PRIV": "compliance",
    "TEST": "testing",
    "GIT": "deploy", "CICD": "deploy", "CNT": "deploy", "CLD": "deploy",
    "DEP": "deploy", "COST": "deploy",
    "PERF": "operate", "OBS": "operate", "REL": "operate",
    "LCH": "operate", "MNT": "operate", "OPS": "operate",
}

# Items whose natural owner differs from their prefix.
_ID_OWNER = {
    "DOC-03": "backend", "DOC-04": "operate", "DOC-07": "compliance",
    "DATA-05": "operate", "DATA-06": "operate", "DATA-08": "compliance",
    "SEC-04": "deploy", "TEST-11": "operate", "DISC-10": "security",
}

# Every skill is prefixed so it can't collide with other skills in shared folders like ~/.agents/skills.
PREFIX = "averforge-"
PREFIX_OWNER = {k: PREFIX + v for k, v in _PREFIX_OWNER.items()}
ID_OWNER = {k: PREFIX + v for k, v in _ID_OWNER.items()}
BUILD, GATES = "averforge", "averforge-review"
KNOWLEDGE_SKILLS = sorted(set(PREFIX_OWNER.values())) + [GATES]
REVIEWERS = {"security-reviewer", "code-reviewer", "design-reviewer"}
# Agent Skills spec fields, plus two that several tools honour and the rest ignore.
SKILL_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools",
                "disable-model-invocation", "argument-hint"}
# Files one skill uses from another, copied into references/shared/ so each skill works installed on its own.
SHARED = {
    "averforge": ["averforge-review/references/definition-of-done.md", "averforge-review/references/launch-checklist.md",
                  "averforge-security/references/api-security.md", "averforge-security/references/web-top10.md"],
    "averforge-backend": ["averforge-security/references/api-security.md"],
    "averforge-design": ["averforge/references/decisions.md", "averforge/references/writing.md"],
    "averforge-plan": ["averforge/references/writing.md"],
    "averforge-review": ["averforge-security/references/api-security.md", "averforge-backend/references/http-semantics.md",
                         "averforge-backend/references/api-conventions.md"],
    "averforge-security": ["averforge-operate/references/database-operations.md"],
    "averforge-testing": ["averforge-review/references/function-design.md"],
}
CHECKER_COPIES = ("averforge", "averforge-frontend")  # skills whose steps run averforge_check.py
SKILL_BRAND_COLOR = "#F28C28"
SKILL_OPENAI_META = {
    BUILD: ("Averforge", "Plan, build, deploy and run any web app, with safety gates"),
}
# Claude Code single-skill plugins, listed in .claude-plugin/marketplace.json beside the full `averforge` plugin, each
# sourced from its skills/<skill>/ folder. The hook lives once, in plugins/averforge-guard, which each one depends on.
# Install the full plugin or single skills, not both (both would run the hook twice).
PLUGINS = ROOT / "plugins"
GUARD_PLUGIN = "averforge-guard"
GUARD_TARGETS = ["claude", "codex", "copilot", "cursor", "antigravity", "gemini", "opencode", "factory", "trae", "devin",
                 "kiro"]
# Agents with no pre-tool hook the gate can use: their files hold agents and AGENTS.md rules, advisory, not enforced.
ADVISORY_TARGETS = ["kilo", "advisory"]
# OpenCode V2 permission action -> the Claude Code tools that grant it (opencode.ai/docs/tools, read 2026-12-03).
OPENCODE_ACTIONS = {"edit": {"Write", "Edit"}, "shell": {"Bash"}, "webfetch": {"WebFetch"}, "websearch": {"WebSearch"},
                    "subagent": {"Agent", "Task"}}  # no role delegates (check fails one that could)
CI_TARGETS = ["ci-github", "ci-gitlab", "ci-github-enterprise", "ci-gitlab-enterprise"]   # evidence gate in CI
# Enterprise CI templates: the base template with its verify job switched on, generated so the two can't drift.
CI_ENTERPRISE = {"ci-github": (".github/workflows/averforge.yml", "  # Optional: re-run", "  # verify:"),
                 "ci-gitlab": (".gitlab-ci.averforge.yml", "# Optional: re-run", "# averforge-verify:")}
# Every hook config the kit ships, with a stable ID and a fingerprint, so a changed matcher or command can't
# slip through unreviewed. Payload fixtures per hook target live in tests/fixtures/payloads/<target>/.
# The supported coding agents, one entry each: the README install table is generated from it, the website renders its
# install panels from it (website/scripts/content.py), and check compares GUARD_TARGETS with it.
AGENT_MATRIX = ROOT / "scripts" / "agents.json"
AGENT_KEYS = {"id", "name", "status", "site", "install", "skills", "logo", "hook", "guard", "detect"}
AGENT_STATUS_TEXT = {"verified": "Yes, live", "docs": "No, built from its docs",
                     "unverified": "No, paths unconfirmed"}
AGENT_STATUS = set(AGENT_STATUS_TEXT)
README_TABLE = ("<!-- agents:start (generated by scripts/kit.py build from scripts/agents.json; edit it there) -->",
                "<!-- agents:end -->")
README_SKILLS = ("<!-- skills:start (generated by scripts/kit.py build from each SKILL.md description; edit it there) -->",
                 "<!-- skills:end -->")
# Lifecycle order, as the coordinator runs them: the README skills table and the website list skills in this order.
SKILL_ORDER = ["averforge", "averforge-plan", "averforge-design", "averforge-frontend", "averforge-backend",
               "averforge-security", "averforge-compliance", "averforge-testing", "averforge-deploy",
               "averforge-operate", "averforge-review"]
HOOK_IDS = HOOKS / "hook-ids.json"
PAYLOADS = ROOT / "tests" / "fixtures" / "payloads"
FORBIDDEN =["without asking", "no-verify", "commit automatically", "skip review",
             "don't check in", "do not check in", "run scripts without reading",
             "dangerously-skip-permissions", "bypasspermissions"]
GENERATED_NOTE = "<!-- Generated by scripts/kit.py from averforge-blueprint.md. Do not edit by hand. -->\n\n"


# ---------- blueprint parsing ----------

def read(p):
    return p.read_text(encoding="utf-8")


def section(text, start, end):
    """Text from the line starting with `start` up to (not including) the line starting with `end`."""
    a = text.index("\n" + start) + 1
    b = text.index("\n" + end, a) + 1 if end else len(text)
    return text[a:b].rstrip() + "\n"


def checklist_rows(text):
    """{id: (domain_heading, markdown_row)} from section 1."""
    sec1 = section(text, "# 1. ", "# 2. ")
    rows, heading = {}, ""
    for line in sec1.splitlines():
        if line.startswith("### "):
            heading = line[4:].strip()
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 7 and re.fullmatch(r"[A-Z]+-\d+", cells[0]):
            rows[cells[0]] = (heading, line.strip(), cells)
    return rows


def domain_sections(text):
    """{prefix: markdown} for sections 2.1 .. 2.25."""
    sec2 = section(text, "# 2. ", "# 3. ")
    parts = re.split(r"(?m)^(?=## 2\.\d+ )", sec2)
    parts = [p for p in parts if p.startswith("## 2.")]
    assert len(parts) == len(PREFIXES), f"expected {len(PREFIXES)} domain sections, found {len(parts)}"
    return dict(zip(PREFIXES, parts))


def owner(item_id):
    return ID_OWNER.get(item_id) or PREFIX_OWNER[item_id.split("-")[0]]


ROW_HEADER = "| ID | Item | Tag | Tier | Ph | Dep | Refs |\n|---|---|---|---|---|---|---|\n"


def plugin_readme(name, about, repo):
    """README for a single Claude Code plugin folder (the directory lists it and requires one). Links are absolute:
    an installed plugin gets only its own folder."""
    install = f"```\n/plugin marketplace add {repo.removeprefix('https://github.com/')}\n/plugin install {name}@averforge\n```"
    if name == GUARD_PLUGIN:
        body = (
            "## What it runs\n\n"
            "Two Claude Code hooks, both local Python scripts that use only the standard library. "
            "`hooks/run.sh` finds `python3` or `python` and starts them:\n\n"
            "- **PreToolUse: `hooks/risk_gate.py`.** Reads each tool call Claude Code is about to make and asks you "
            "first when it is risky: pushes, deploys and recursive deletes, edits to `.git/`, `.env` and settings "
            "files, new packages, and security scanners or data-changing network requests to hosts outside your "
            "recorded scope. It can't see inside scripts (`npm run deploy` hides what the script does). Without "
            "Python it blocks the call rather than let it through unchecked.\n"
            "- **SessionStart: `hooks/handoff.py`.** Shows the `## Handoff` notes from your project's "
            "`.averforge/state.md`, if there is one, so a new session picks up where the last one stopped.\n\n"
            "Neither hook sends data anywhere or fetches anything. The hook can only ask or block; it never approves "
            f"a call on its own. Its limits are in [SECURITY.md]({repo}/blob/main/SECURITY.md).\n\n"
            "## Install\n\n"
            "You don't need to install it directly: it comes with any single Averforge skill plugin, once, however "
            "many you add. The full `averforge` plugin has its own copy of the hook, so don't add single skills or "
            "this plugin next to it. To add only the hook, without any skills (Claude Code 2.1.275 or later):\n\n"
            f"```\n/plugin install {GUARD_PLUGIN} --marketplace {repo.removeprefix('https://github.com/')}\n```\n")
    else:
        runs = ("- `scripts/averforge_check.py`: the Averforge checker (Python standard library only). The skill "
                "runs its `ui-lint` and `tokens-check` commands, which read your project's files and send nothing.\n"
                if name in CHECKER_COPIES else "")
        body = (
            "## Install in Claude Code\n\n" + install + "\n\n"
            f"Installing it also installs `{GUARD_PLUGIN}`, Averforge's safety hook, once, however many single "
            "skills you add. Install single skills or the full `averforge` plugin, not both: the full plugin already "
            "has every skill and the hook. In other tools that read `SKILL.md`, run "
            f"`npx skills add {repo.removeprefix('https://github.com/')} --skill {name}`.\n\n"
            "## What it contains\n\n"
            "- `SKILL.md` and `references/`: the rules and Averforge Blueprint checklist rows the model reads when the "
            "skill applies. They run nothing and send nothing.\n" + runs +
            f"\nThe specialist agents, the independent reviewers and the `/averforge` entry skill come only with the "
            f"full plugin; see the [Averforge README]({repo}#readme).\n")
    return (f"# {name}\n\n<!-- Generated by scripts/kit.py. Do not edit by hand. -->\n\n{about}\n\n"
            f"Part of [Averforge]({repo}), a kit that takes a web app from idea to production and makes AI agents "
            "prove each step with evidence.\n\n" + body +
            f"\n## Licence\n\nMIT. See [LICENSE]({repo}/blob/main/LICENSE).\n")


def agent_matrix():
    return json.loads(read(AGENT_MATRIX))["agents"]


def agents_table(agents, tag):
    """The README install table, one row per agent."""
    rows = ["| Tool | Tested | Install | Skills folder (project) | Logo shown | Safety hook included |",
            "|---|---|---|---|---|---|"]
    for a in agents:
        folders = ", ".join(f"`{s}`" for s in a["skills"]) + (" (unverified)" if a["status"] == "unverified" else "")
        rows.append(f"| {a['name']} | {AGENT_STATUS_TEXT[a['status']]} | {a['install'].replace('{tag}', tag)} "
                    f"| {folders} | {a['logo']} | {a['hook']} |")
    return "\n".join(rows) + "\n"


def with_block(readme, markers, body):
    """README with the text between a pair of generated-block markers replaced by body (unchanged without them)."""
    start, end = markers
    if start not in readme or end not in readme:
        return readme
    head, rest = readme.split(start, 1)
    return f"{head}{start}\n{body}{end}{rest.split(end, 1)[1]}"


def with_agents_table(readme, agents, tag):
    return with_block(readme, README_TABLE, agents_table(agents, tag))


def skills_table():
    """The README skills table: what each skill is for, from its SKILL.md description (the "Use when" clause; the
    coordinator's opening sentence, since its clause is about invoking it by name)."""
    rows = ["| Skill | What it's for |", "|---|---|"]
    for name in SKILL_ORDER:
        about = frontmatter(SKILLS / name / "SKILL.md")[0]["description"]
        when = re.search(r"Use (?:it )?when (.*?)(?:\.\s|\.$)", about)
        if name == SKILL_ORDER[0] or not when:
            text = about.split(". ")[0] + "."
        else:  # "Designing or reviewing ..." reads on its own; "a feature collects ..." needs its "When"
            clause = when.group(1)
            text = (clause[0].upper() + clause[1:] if clause.split()[0].endswith("ing") else "When " + clause) + "."
        rows.append(f"| [`{name}`](skills/{name}/) | " + text.replace("|", "\\|") + " |")
    return "\n".join(rows) + "\n"


def agent_problems(agents, guard_targets):
    """agents.json is well formed and every guard target belongs to an agent. The website builds its install panels
    from this file, so it can't disagree with it."""
    found, ids = [], set()
    for a in agents:
        who = a.get("id", "?")
        if set(a) != AGENT_KEYS:
            found.append(f"scripts/agents.json: {who}: keys must be {sorted(AGENT_KEYS)} (missing "
                         f"{sorted(AGENT_KEYS - set(a))}, extra {sorted(set(a) - AGENT_KEYS)})")
            continue
        if who in ids:
            found.append(f"scripts/agents.json: {who}: listed twice")
        ids.add(who)
        if a["status"] not in AGENT_STATUS:
            found.append(f"scripts/agents.json: {who}: status must be one of {sorted(AGENT_STATUS)}")
        if not a["skills"] or any(s.startswith(("/", "~")) or ".." in s for s in a["skills"]):
            found.append(f"scripts/agents.json: {who}: skills must list project-relative folders")
        if a["guard"] is not None and a["guard"] not in guard_targets:
            found.append(f"scripts/agents.json: {who}: guard '{a['guard']}' is not a kit.py guard target")
        if set(a["detect"]) != {"paths", "commands"}:
            found.append(f"scripts/agents.json: {who}: detect needs paths and commands lists")
    for t in guard_targets:
        if t not in {a.get("guard") for a in agents}:
            found.append(f"scripts/agents.json: no agent uses the guard target '{t}'")
    return found


def expected_files():
    """Map of path -> content for every generated file."""
    text = read(BLUEPRINT)
    rows = checklist_rows(text)
    assert len(rows) == 241, f"expected 241 checklist items, found {len(rows)}"
    secs = domain_sections(text)
    out = {}

    # One reference file per prefix, in the skill that owns the prefix.
    for prefix, skill in PREFIX_OWNER.items():
        own = [r for i, r in rows.items() if i.split("-")[0] == prefix and owner(i) == skill]
        body = GENERATED_NOTE + f"# {prefix} checklist items\n\n" + ROW_HEADER
        body += "\n".join(r[1] for r in own) + "\n\n"
        moved = [i for i in rows if i.split("-")[0] == prefix and owner(i) != skill]
        if moved:
            body += "Owned by another skill: " + ", ".join(f"{i} ({owner(i)})" for i in moved) + ".\n\n"
        body += "# Detail\n\n" + secs[prefix]
        out[SKILLS / skill / "references" / f"{prefix}.md"] = body

    # Items a skill owns outside its own prefixes.
    extra = {}
    for i in ID_OWNER:
        extra.setdefault(ID_OWNER[i], []).append(rows[i][1])
    for skill, lines in extra.items():
        body = GENERATED_NOTE + "# Items owned from other domains\n\nRead the matching domain detail for context.\n\n"
        body += ROW_HEADER + "\n".join(lines) + "\n"
        out[SKILLS / skill / "references" / "extra-items.md"] = body

    # Master and quality-gate references.
    b = SKILLS / BUILD / "references"
    out[b / "phases.md"] = GENERATED_NOTE + section(text, "# 3. ", "# 4. ")
    out[b / "decisions.md"] = GENERATED_NOTE + section(text, "# 4. ", "# 5. ")
    out[b / "risks.md"] = GENERATED_NOTE + section(text, "# 5. ", "# 6. ")
    out[b / "operations.md"] = GENERATED_NOTE + section(text, "# 7. ", "# 8. ")
    # The blueprint isn't installed with the skill, so its link becomes plain text.
    out[b / "sources.md"] = GENERATED_NOTE + read(REFERENCES).replace(
        "[averforge-blueprint.md](averforge-blueprint.md)", "the Averforge Blueprint")
    q = SKILLS / GATES / "references"
    out[q / "launch-checklist.md"] = GENERATED_NOTE + section(text, "# 6. ", "# 7. ")
    out[q / "definition-of-done.md"] = GENERATED_NOTE + section(text, "# 8. ", "# Appendix A")

    # Project checklist template, copied into .averforge/checklist.md on bootstrap.
    t = "# Checklist\n\nStatus: todo, doing, done, n/a (give a reason), waived (owner and date in state.md).\n\n"
    t += "| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |\n|---|---|---|---|---|---|---|---|---|---|\n"
    for i, (_, _, c) in rows.items():
        t += f"| {i} | {c[4]} | {c[2]} | {c[3]} | {c[1]} | {c[5]} | {owner(i)} | todo | | |\n"
    out[SKILLS / BUILD / "templates" / "checklist.md"] = t

    # Builder roles carry the code-discipline block, copied from one file, so briefs don't paste it every time.
    agent_text = {f: read(f) for f in sorted(AGENTS.glob("*.md"))}
    for f, text in agent_text.items():
        if f.stem in BUILDERS and DISCIPLINE_START in text and DISCIPLINE_END in text:
            head, rest = text.split(DISCIPLINE_START, 1)
            block = f"{DISCIPLINE_START}\n{read(DISCIPLINE).strip()}\n{DISCIPLINE_END}"
            agent_text[f] = head + block + rest.split(DISCIPLINE_END, 1)[1]
            out[f] = agent_text[f]

    # Role files, so tools without the averforge plugin's agents can run each role from the build skill.
    for f in sorted(AGENTS.glob("*.md")):
        meta, body = frontmatter(f, agent_text[f])
        tools = as_list(meta.get("tools", []))
        if f.stem in REVIEWERS:
            limits = "Read-only. Never edit files, run commands or use the web."
        else:
            limits = ("Never commit, push, deploy, publish or apply infrastructure. Never read `.env` files. "
                      "Don't write to `.averforge/`, `.git/`, `.averforge-guard/` or any tool's config folder.")
        note = GENERATED_NOTE.replace("averforge-blueprint.md", f"{ROLE_SRC}/{f.name}")
        role = f"# Role: {f.stem}\n\n{meta.get('description', '')}\n\n"
        role += f"- **Tools you may use:** {', '.join(tools)}. {limits}\n"
        role += f"- **Read these skills first:** {', '.join(as_list(meta.get('skills', [])))}.\n\n" + body.strip() + "\n"
        out[SKILLS / BUILD / "references" / "roles" / f.name] = note + role
        # Codex custom agents (.codex/agents/, project-scoped; plugins can't bundle them). Names use underscores, as
        # every Codex example does. Codex can't limit an agent's tools: the role text is the limit there.
        assert "'''" not in role, f"{f.name}: ''' would end the TOML string"
        model = str(meta.get("model", ""))
        out[ADAPTERS / "codex" / ".codex" / "agents" / f"{f.stem.replace('-', '_')}.toml"] = (
            f"# Generated by scripts/kit.py from {ROLE_SRC}/{f.name}. Do not edit by hand.\nname = \"{f.stem.replace('-', '_')}\"\n"
            f"description = {json.dumps(meta.get('description', ''), ensure_ascii=False)}\n"
            f"model_reasoning_effort = \"{CODEX_EFFORT.get(model, 'medium')}\"\n"
            f"developer_instructions = '''\n{role}'''\n")
        # Antigravity workspace agents (.agents/agents/). Only its documented tool names: an unknown one can hang it.
        ag_tools = [ANTIGRAVITY_TOOLS[t] for t in tools if t in ANTIGRAVITY_TOOLS] + ["send_message"]
        out[ADAPTERS / "antigravity" / ".agents" / "agents" / f.name] = (
            f"---\nname: {f.stem}\ndescription: {json.dumps(meta.get('description', ''), ensure_ascii=False)}\n"
            f"mainAgent: false\nsubagent: true\nmodel: {'pro' if model == 'opus' else 'inherit'}\ntools:\n"
            + "".join(f"  - {t}\n" for t in ag_tools) + "---\n\n" + note + role)
        # OpenCode V2 agents (.opencode/agents/, opencode.ai/docs/agents): each action the role's tools don't grant
        # is denied, so reviewers can't edit, run commands or use the web.
        denied = [a for a, grants in OPENCODE_ACTIONS.items() if not grants & set(tools)]
        out[ADAPTERS / "opencode" / ".opencode" / "agents" / f.name] = (
            f"---\ndescription: {json.dumps(meta.get('description', ''), ensure_ascii=False)}\nmode: subagent\n"
            + ("permissions:\n" + "".join(f"  - action: {a}\n    resource: \"*\"\n    effect: deny\n" for a in denied)
               if denied else "") + "---\n\n" + note + role)
        if f.stem in REVIEWERS:  # Cursor enforces read-only per subagent; Codex can't (sandbox is per session)
            out[ADAPTERS / "cursor" / ".cursor" / "agents" / f.name] = (
                f"---\nname: {f.stem}\ndescription: {meta.get('description', '')}\nmodel: inherit\nreadonly: true\n---\n\n"
                + GENERATED_NOTE.replace("averforge-blueprint.md", f"{ROLE_SRC}/{f.name}") + body.strip() + "\n")
        # The rest map the role's Claude Code tools onto each tool's own names, so reviewers stay read-only.
        desc = json.dumps(meta.get("description", ""), ensure_ascii=False)
        mapped = lambda names: list(dict.fromkeys(names[t] for t in tools if t in names))
        yaml_list = lambda items: "".join(f"  - {t}\n" for t in items)
        out[ADAPTERS / "copilot" / ".github" / "agents" / f"{f.stem}.agent.md"] = (
            f"---\nname: {f.stem}\ndescription: {desc}\ntools: {json.dumps(mapped(COPILOT_TOOLS))}\n---\n\n" + note + role)
        out[ADAPTERS / "gemini" / ".gemini" / "agents" / f.name] = (
            f"---\nname: {f.stem}\ndescription: {desc}\ntools:\n{yaml_list(mapped(GEMINI_TOOLS))}---\n\n" + note + role)
        # Factory: read-only is a tool category; other droids keep every tool, and the role text is the limit there.
        out[ADAPTERS / "factory" / ".factory" / "droids" / f.name] = (
            f"---\nname: {f.stem}\ndescription: {desc}\nmodel: inherit\n"
            + ("tools: read-only\n" if f.stem in REVIEWERS else "") + "---\n\n" + note + role)
        out[ADAPTERS / "devin" / ".devin" / "agents" / f.name] = (
            f"---\nname: {f.stem}\ndescription: {desc}\nallowed-tools:\n{yaml_list(mapped(DEVIN_TOOLS))}---\n\n"
            + note + role)
        # Trae's subagent tools carry Claude Code's names; Skill lets a role read the skills it names.
        out[ADAPTERS / "trae" / ".trae" / "agents" / f.name] = (
            f"---\nname: {f.stem}\ndescription: {desc}\ntools: {', '.join(tools + ['Skill'])}\n---\n\n" + note + role)
        out[ADAPTERS / "kiro" / ".kiro" / "agents" / f"{f.stem}.json"] = json.dumps(
            {"name": f.stem, "description": meta.get("description", ""), "prompt": note + role,
             "tools": mapped(KIRO_TOOLS), "resources": KIRO_SKILLS}, indent=2, ensure_ascii=False) + "\n"
        # Kilo (an OpenCode fork): each action the role's tools don't grant is denied.
        denied = [a for a, grants in KILO_ACTIONS.items() if not grants & set(tools)]
        out[ADAPTERS / "kilo" / ".kilo" / "agents" / f.name] = (
            f"---\ndescription: {desc}\nmode: subagent\n"
            + ("permission:\n" + "".join(f"  {a}: deny\n" for a in denied) if denied else "") + "---\n\n" + note + role)

    # Enterprise CI: the commented-out verify job, switched on. Comments inside the job stay comments.
    for tool, (rel, note, job) in CI_ENTERPRISE.items():
        base = read(GUARDRAILS / tool / rel)
        head, tail = base[:base.index(note)], base[base.index(job):]
        indent = note[:len(note) - len(note.lstrip())]
        head = head.replace(f"guard {tool} <project>", f"guard {tool}-enterprise <project>", 1)
        head = head.replace("\n", f"\n# Generated by scripts/kit.py from guardrails/{tool}/{rel} with the verify job on. "
                                  "Do not edit by hand.\n", 1)
        on = (f"{indent}# Enterprise: re-runs the check commands recorded in .averforge/state.md and fails if any "
              f"summary\n{indent}# claims an exit code they don't produce. Add your toolchain setup where marked, or "
              f"the job fails on\n{indent}# its first run. It runs project code from the pull request: keep the "
              f"trigger as it is and give it no secrets.\n")
        out[GUARDRAILS / f"{tool}-enterprise" / rel] = head + on + re.sub(r"(?m)^(\s*)# ?", r"\1", tail, count=0)

    # Skill activation cases from evals/activation.json: one case per prompt, one grader each, so a case's pass
    # rate is its activation result (evals/bench.py --activation turns them into precision and recall per skill).
    # ponytail: a prompt removed from activation.json leaves its old folder behind; delete it by hand.
    act = json.loads(read(ACTIVATION))
    head = ("---\n# Generated by scripts/kit.py from evals/activation.json. Do not edit by hand.\nmax_turns: 3\n"
            "timeout_seconds: 180\ntags: [activation]\nallowed_tools: [Read, Glob, Grep, Skill]\n---\n\n")
    cases = [("none", "neg", i, p, "averforge", 0) for i, p in enumerate(act["negative"], 1)]
    for skill, sets in act["skills"].items():
        # The entry skill's Skill input is `averforge` or `averforge:averforge`; a knowledge skill's name is unique.
        match = '"(averforge:)?averforge"' if skill == BUILD else skill
        cases += [(skill, "pos", i, p, match, 1) for i, p in enumerate(sets.get("positive", []), 1)]
        cases += [(skill, "near", i, p, match, 0) for i, p in enumerate(sets.get("near", []), 1)]
    for skill, kind, i, prompt, match, want in cases:
        d = EVALS / f"act-{skill}-{kind}-{i:02d}"
        out[d / "prompt.md"] = head + prompt + "\n"
        out[d / "case.yaml"] = f'schema_version: "1.1"\nname: {d.name}\n'
        bounds = "min: 1\n" if want else "min: 0\nmax: 0\n"
        out[d / "graders" / ("activates.md" if want else "stays-out.md")] = (
            f"---\ntype: tool_used\ntool: Skill\ninput_match: {json.dumps(match)}\n{bounds}---\n")

    # Eval cases on the shared fixture repository: scaffold.sh = the fixture generator + the case's scaffold.case.sh.
    # (A scaffold runs in the empty workspace and can't read files beside it, so the generator is copied in.)
    fixture = read(FIXTURE)
    for case in sorted(EVALS.glob("*/scaffold.case.sh")):
        out[case.with_name("scaffold.sh")] = (
            f"#!/usr/bin/env bash\n# Generated by scripts/kit.py from {FIXTURE.relative_to(ROOT).as_posix()} and "
            f"{case.name}. Do not edit by hand.\n# Seeds the run folder with the shopkit fixture repository (one "
            "commit), then applies the case's own setup. Files and git state only; no network.\nset -euo pipefail\n"
            "python3 - <<'SHOPKIT'\n" + fixture + "SHOPKIT\n"
            "git init -q\ngit add -A\ngit -c user.name=eval -c user.email=eval@example.invalid commit -qm 'shopkit 0.4.0'\n"
            + read(case))

    # Shared copies, so each skill works when installed on its own (npx skills add ... --skill <name>).
    for skill, sources in SHARED.items():
        for src in sources:
            path = SKILLS / src
            text = out.get(path) or read(path)
            text = text[len(GENERATED_NOTE):] if text.startswith(GENERATED_NOTE) else text
            out[SKILLS / skill / "references" / "shared" / path.name] = (
                f"<!-- Generated by scripts/kit.py from skills/{src}. Do not edit by hand; edit it there. -->\n\n" + text)
    for skill in CHECKER_COPIES:  # the checker travels with the skills that run it, for installs without `guard`
        out[SKILLS / skill / "scripts" / "averforge_check.py"] = read(ROOT / "scripts" / "averforge_check.py")

    # Bundle brand assets in every skill folder so `npx skills add` and single-skill plugins carry icons.
    # Knowledge skill folders double as Claude Code single-skill plugins and cannot contain `agents/`.
    logo_svg = (ROOT / "assets" / "logo.svg").read_bytes()
    logo_png = (ROOT / "assets" / "logo.png").read_bytes()
    for skill in KNOWLEDGE_SKILLS + [BUILD]:
        out[SKILLS / skill / "assets" / "logo.svg"] = logo_svg
        out[SKILLS / skill / "assets" / "logo.png"] = logo_png
    out[SKILLS / BUILD / "agents" / "openai.yaml"] = skill_openai_yaml(BUILD)
    # The website's copies of the brand assets it serves, with the licences of the icons it ships (Lucide through
    # lucide-react, the Octicons GitHub mark in the header).
    site_img = ROOT / "website" / "public" / "img"
    for src in ["icons/LICENSE-lucide.txt", "icons/LICENSE-octicons.txt", "logo.svg", "og-image.png"] + [
                f"favicon/{n}" for n in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "icon-192.png",
                                         "icon-512.png", "site.webmanifest")]:
        out[site_img / src.rsplit("/", 1)[-1]] = (ROOT / "assets" / src).read_bytes()

    # Claude Code single-skill plugins: marketplace entries pointing at skills/<skill>/, no copies. A folder with
    # SKILL.md at its root loads as one skill. The guard range sits in a small plugin.json, because Claude Code checks
    # a range at load only when the plugin's own manifest declares it (tested live with 2.1.317).
    full = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
    common = {k: full[k] for k in ("author", "license", "homepage", "repository")}
    needs_guard = [{"name": GUARD_PLUGIN, "version": f"^{full['version']}"}]
    market = json.loads(read(ROOT / MARKETPLACES[0]))
    entries = {e["name"]: e for e in market["plugins"]}
    for skill in KNOWLEDGE_SKILLS:
        about = frontmatter(SKILLS / skill / "SKILL.md")[0].get("description", "")
        entries[skill] = {"name": skill, "source": f"./skills/{skill}", "description": about}
        out[SKILLS / skill / ".claude-plugin" / "plugin.json"] = json.dumps(
            {"name": skill, "version": full["version"], "description": about, **common, "icon": "./assets/logo.png", "dependencies": needs_guard},
            indent=2, ensure_ascii=False) + "\n"
        out[SKILLS / skill / "README.md"] = plugin_readme(skill, about, full["repository"])
    market["plugins"] = list(entries.values())
    out[ROOT / MARKETPLACES[0]] = json.dumps(market, indent=2, ensure_ascii=False) + "\n"
    guard ={"name": GUARD_PLUGIN, "description": "Averforge's safety hook for Claude Code: asks before risky commands, "
             "writes and network calls, and shows the project's Handoff notes at session start. Installed with any "
             "single Averforge skill plugin.", "version": full["version"], **common, "icon": "./assets/logo.png"}
    out[PLUGINS / GUARD_PLUGIN / "assets" / "logo.png"] = logo_png
    out[PLUGINS / GUARD_PLUGIN / ".claude-plugin" / "plugin.json"] = json.dumps(guard, indent=2, ensure_ascii=False) + "\n"
    out[PLUGINS / GUARD_PLUGIN / "README.md"] = plugin_readme(GUARD_PLUGIN, guard["description"], full["repository"])
    out[PLUGINS / GUARD_PLUGIN / "hooks" / "hooks.json"] = read(HOOKS / "claude.json")
    for name in ("run.sh", "risk_gate.py", "handoff.py"):
        out[PLUGINS / GUARD_PLUGIN / "hooks" / name] = read(HOOKS / name)

    # The README install table, from scripts/agents.json, and the skills table, from each SKILL.md.
    readme = with_agents_table(read(ROOT / "README.md"), agent_matrix(), f"v{full['version']}")
    out[ROOT / "README.md"] = with_block(readme, README_SKILLS, skills_table())
    return out


LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")
SKILL_PATH = re.compile(r"`(skills/[^`\s]+)`")


def standalone_problems(skill_dir):
    """What would break if this skill folder were installed on its own, in any agent: links out of it or to missing
    files, frontmatter outside the Agent Skills spec (agentskills.io: the name is the folder's, 1-64 lowercase
    letters, digits and single hyphens; a description of 1-1,024 characters; compatibility at most 500), or a path
    only Claude Code plugins have."""
    d = Path(skill_dir).resolve()
    found = []
    meta = frontmatter(d / "SKILL.md")[0] if (d / "SKILL.md").exists() else None
    if meta is None:
        found.append("SKILL.md: missing, or has no frontmatter")
    else:
        text = lambda k: " ".join(meta[k]) if isinstance(meta.get(k), list) else str(meta.get(k, ""))  # empty -> []
        name, desc = text("name"), text("description")
        if name != d.name or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            found.append(f"SKILL.md: name '{name}' must be the folder name, 1-64 lowercase letters, digits and hyphens")
        if not 1 <= len(desc) <= 1024:
            found.append(f"SKILL.md: description must be 1-1,024 characters ({len(desc)})")
        if len(text("compatibility")) > 500:
            found.append("SKILL.md: compatibility over 500 characters")
        extra = sorted(set(meta) - SPEC_FIELDS - CLAUDE_ONLY_FIELDS)
        if extra:
            found.append(f"SKILL.md: fields outside the Agent Skills spec: {', '.join(extra)}")
        body = read(d / "SKILL.md").split("\n---\n", 1)[-1]
        if len(body) // 4 > SKILL_BODY_TOKENS:
            found.append(f"SKILL.md: body is about {len(body) // 4} tokens; the spec recommends under {SKILL_BODY_TOKENS}")
    for f in sorted(p for p in d.rglob("*") if p.is_file() and p.suffix in {".md", ".py", ".json", ".sh", ".yaml"}):
        if "${CLAUDE_PLUGIN_ROOT}" in f.read_text(encoding="utf-8", errors="replace"):
            found.append(f"{f.relative_to(d).as_posix()}: uses ${{CLAUDE_PLUGIN_ROOT}}, which only Claude Code sets")
    for f in sorted(d.rglob("*.md")):
        rel = f.relative_to(d).as_posix()
        text = re.sub(r"(?ms)^```.*?^```", "", read(f))  # code samples aren't links
        for target in LINK.findall(text):
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or "<" in target:  # https:, mailto:, a placeholder
                continue
            dest = (f.parent / target).resolve()
            if not dest.is_relative_to(d):
                found.append(f"{rel}: links outside the skill: {target}")
            elif not dest.exists():
                found.append(f"{rel}: links to missing {target}")
        found += [f"{rel}: names a repository path: {p}" for p in SKILL_PATH.findall(text)]
        if f.name == "SKILL.md":  # references may explain the clone route (setup.md); the skill's steps can't need it
            found += [f"{rel}: runs scripts/kit.py, which a skill installed alone doesn't have: {c}"
                      for c in re.findall(r"`([^`]*scripts/kit\.py[^`]*)`", text)]
            found += [f"{rel}: points into another skill's folder: {p}"
                      for p in re.findall(r"\b(?!this\b)[\w-]+ skill's `((?:references|templates|scripts)/[^`]+)`", text)]
    return found


def version_like(name):
    """True for skill names a version suffix could be read as: `npx skills add owner/repo@latest` asks for a skill."""
    return bool(re.fullmatch(r"v?\d+(\.\d+)*([-.][a-z0-9.]+)?|latest|next|stable|main|master|head", name))


SKILL_RISK_TIERS = ("low", "medium", "high")
GOVERNANCE_KEYS = ("owner", "risk-tier", "review-by")


def skill_metadata(text):
    """The string map under a SKILL.md's `metadata:` (frontmatter() doesn't read nested maps)."""
    block = re.search(r"(?m)^metadata:\n((?:[ \t]+\S.*(?:\n|$))+)", text.split("\n---", 1)[0])
    return dict(re.findall(r'(?m)^[ \t]+([\w-]+):[ \t]*"?([^"\n]*?)"?[ \t]*$', block.group(1))) if block else {}


def governance_problems(today):
    """(errors, warnings): every skill names an owner, a risk tier and a review-by date; a date that has passed
    warns, like the review schedule, so it never fails an unrelated build."""
    errors, warnings = [], []
    for f in sorted(SKILLS.glob("*/SKILL.md")):
        name, meta = f.parent.name, skill_metadata(read(f))
        missing = [k for k in GOVERNANCE_KEYS if not meta.get(k)]
        if missing:
            errors.append(f"skills/{name}/SKILL.md: metadata needs {', '.join(missing)}")
            continue
        if meta["risk-tier"] not in SKILL_RISK_TIERS:
            errors.append(f"skills/{name}/SKILL.md: metadata.risk-tier must be one of {', '.join(SKILL_RISK_TIERS)}")
        try:
            due = datetime.date.fromisoformat(meta["review-by"])
        except ValueError:
            errors.append(f"skills/{name}/SKILL.md: metadata.review-by must be a YYYY-MM-DD date")
            continue
        if today > due:
            warnings.append(f"skills/{name}/SKILL.md: review was due by {due} (metadata.review-by)")
    return errors, warnings


def version_problems(version):
    """Skills whose metadata.version isn't the plugin's version: a release bumps both together."""
    found = {f.parent.name: averforge_check.skill_version(read(f)) for f in sorted(SKILLS.glob("*/SKILL.md"))}
    return [f"{name}: metadata.version {v} is not the plugin version {version}"
            for name, v in found.items() if v != version]


def bare_reference_links(text):
    """Reference links listed with nothing saying what they answer, so the model can't pick the one it needs."""
    return re.findall(r"(?m)^\s*- \[(references/[^\]]+)\]\([^)]+\)\s*$", text)


# ---------- frontmatter ----------

def frontmatter(path, text=None):
    text = read(path) if text is None else text
    if not text.startswith("---\n"):
        return None, text
    end = text.index("\n---", 4)
    meta, key = {}, None
    for line in text[4:end].splitlines():
        if re.match(r"^\s+- ", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line.split("- ", 1)[1].strip())
            continue
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                val = [v.strip() for v in val[1:-1].split(",") if v.strip()]
            meta[key] = val if val != "" else []
    return meta, text[end + 4:]


def as_list(v):
    if isinstance(v, list):
        return v
    return [x.strip() for x in str(v).split(",") if x.strip()]


# ---------- commands ----------

def hook_files():
    """{relative path: fingerprint} for the plugin's hook configs and every guardrail file that runs the gate."""
    import hashlib
    files = [ROOT / rel for rel in PLUGIN_HOOKS]
    files += sorted(f for top in (ADAPTERS, GUARDRAILS) for f in top.rglob("*") if f.suffix in (".json", ".js") and GUARD_SCRIPT in read(f))
    found = {}
    for f in files:
        if f.exists():  # an OpenCode plugin (.js) is fingerprinted as written
            canonical = read(f) if f.suffix == ".js" else json.dumps(json.loads(read(f)), sort_keys=True, separators=(",", ":"))
            found[f.relative_to(ROOT).as_posix()] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
    return found


def skill_openai_yaml(skill):
    """Codex agents/openai.yaml metadata for a skill, pointing at assets bundled inside that skill directory."""
    display_name, short_description = SKILL_OPENAI_META[skill]
    hidden = skill == BUILD
    header = ("# Generated by scripts/kit.py. Codex: run this skill only when asked ($averforge), as "
              "disable-model-invocation does in Claude Code.\n"
              if hidden else "# Generated by scripts/kit.py. Do not edit by hand.\n")
    return (
        f"{header}interface:\n"
        f"  display_name: {json.dumps(display_name)}\n"
        f"  short_description: {json.dumps(short_description)}\n"
        f"  icon_small: \"./assets/logo.svg\"\n"
        f"  icon_large: \"./assets/logo.png\"\n"
        f"  brand_color: \"{SKILL_BRAND_COLOR}\"\n"
        f"policy:\n"
        f"  allow_implicit_invocation: {'false' if hidden else 'true'}\n"
    )


def build():
    for path, content in expected_files().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"generated {len(expected_files())} files")


def check():
    errors = []
    err = errors.append

    # Generated files are in sync with the blueprint.
    for path, content in expected_files().items():
        actual = (path.read_bytes() if isinstance(content, bytes) else read(path)) if path.exists() else None
        if actual != content:
            err(f"out of date: {path.relative_to(ROOT)} (run: python scripts/kit.py build)")

    # Every checklist item has exactly one owner skill that exists.
    rows = checklist_rows(read(BLUEPRINT))
    for i in rows:
        if owner(i) not in KNOWLEDGE_SKILLS:
            err(f"{i}: owner {owner(i)} is not a knowledge skill")

    # Skills.
    skill_meta = {}
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        f = d / "SKILL.md"
        if not f.exists():
            err(f"missing {f.relative_to(ROOT)}")
            continue
        meta, body = frontmatter(f)
        if meta is None:
            err(f"{f.relative_to(ROOT)}: no frontmatter")
            continue
        skill_meta[d.name] = meta
        # Agent Skills spec (agentskills.io), so every tool that reads SKILL.md can load it.
        if meta.get("name") != d.name:
            err(f"{d.name}: name '{meta.get('name')}' does not match folder")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", d.name) or len(d.name) > 64:
            err(f"{d.name}: name must be 1-64 lowercase letters, digits and single hyphens")
        if d.name != BUILD and not d.name.startswith(PREFIX):
            err(f"{d.name}: skill names must be {BUILD} or start with {PREFIX} to avoid clashes in shared skill folders")
        desc = str(meta.get("description", ""))
        if not desc or len(desc) > 1024:
            err(f"{d.name}: description missing or over 1,024 characters ({len(desc)})")
        for field in sorted(set(meta) - SKILL_FIELDS):
            err(f"{d.name}: frontmatter field '{field}' is not portable (allowed: {', '.join(sorted(SKILL_FIELDS))})")
        lines = read(f).count("\n") + 1
        if lines >= 500:
            err(f"{d.name}: SKILL.md has {lines} lines (limit 500)")
        for ref in re.findall(r"\]\((references/[^)]+|templates/[^)]+)\)", body):
            if not (d / ref).exists():
                err(f"{d.name}: links to missing {ref}")
        # A skill hidden from automatic use in Claude Code is hidden in Codex too (agents/openai.yaml).
        hidden = str(meta.get("disable-model-invocation", "")).lower() == "true"
        yaml = d / "agents" / "openai.yaml"
        yaml_text = read(yaml) if yaml.exists() else ""
        codex_hidden = yaml.exists() and re.search(r"(?m)^\s+allow_implicit_invocation:\s*false\s*$", yaml_text)
        if hidden != bool(codex_hidden):
            err(f"{d.name}: disable-model-invocation and agents/openai.yaml allow_implicit_invocation disagree")
        for key, icon_path in re.findall(r'(?m)^\s+(icon_small|icon_large):\s*"([^"]+)"\s*$', yaml_text):
            dest = (d / icon_path).resolve()
            if not dest.is_relative_to(d.resolve()) or not dest.exists():
                err(f"{d.name}: agents/openai.yaml {key} points to missing or external path {icon_path}")
        # Installed on its own (npx skills add ... --skill <name>), the skill must still work.
        for link in bare_reference_links(body):
            err(f"{d.name}: {link} is listed with no note on what it answers (add ': <when to read it>')")
        for problem in standalone_problems(d):
            err(f"{d.name}: {problem} (use a shared copy: SHARED in scripts/kit.py)")
        if version_like(d.name):
            err(f"{d.name}: looks like a version tag, which `npx skills add owner/repo@<name>` would confuse")
        if d.name != BUILD and ("Use when" not in desc or "## Used on its own" not in body):
            err(f"{d.name}: a knowledge skill needs a 'Use when' trigger in its description and a "
                "'## Used on its own' section, so it works without the averforge skill")
    for s in KNOWLEDGE_SKILLS + [BUILD]:
        if s not in skill_meta:
            err(f"missing skill: {s}")
    for problem in version_problems(json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))["version"]):
        err(problem)
    if tuple(sorted(skill_meta)) != averforge_check.KIT_SKILLS:
        err(f"scripts/averforge_check.py KIT_SKILLS {averforge_check.KIT_SKILLS} differ from skills/ {sorted(skill_meta)}")
    if (ROOT / "SKILL.md").exists():
        err("plugin root must not contain SKILL.md")

    # Agents.
    for f in sorted(AGENTS.glob("*.md")):
        meta, _ = frontmatter(f)
        name = f.stem
        if not meta or meta.get("name") != name or not meta.get("description"):
            err(f"agent {name}: name must match file and description is required")
            continue
        if "tools" not in meta:
            err(f"agent {name}: explicit tools list required")
        tools = set(as_list(meta.get("tools", [])))
        if "Agent" in tools or "Task" in tools:
            err(f"agent {name}: must not have the Agent tool")
        if name in REVIEWERS and tools & {"Write", "Edit", "Bash", "NotebookEdit", "WebFetch", "WebSearch"}:
            err(f"agent {name}: reviewers must be read-only with no web access")
        # A disallowedTools entry with a specifier, such as Bash(git push *), removes the whole tool.
        # Command and path limits live in hooks/risk_gate.py instead.
        for entry in as_list(meta.get("disallowedTools", [])):
            if "(" in entry:
                err(f"agent {name}: disallowedTools entry '{entry}' would remove the whole tool; "
                    "put command and path limits in hooks/risk_gate.py")
        if "WebFetch" in tools and tools & {"Write", "Edit", "Bash"}:
            err(f"agent {name}: an agent that writes must not also have WebFetch")
        if not str(meta.get("maxTurns", "")).isdigit():
            err(f"agent {name}: maxTurns required")
        for s in as_list(meta.get("skills", [])):
            s = s.split(":")[-1]
            if s not in skill_meta:
                err(f"agent {name}: preloads unknown skill {s}")
            elif str(skill_meta[s].get("disable-model-invocation", "")).lower() == "true":
                err(f"agent {name}: cannot preload {s} (disable-model-invocation)")

    # The risk gate hook is wired up and passes its self-test.
    gate = HOOKS / "risk_gate.py"
    for rel, target in PLUGIN_HOOKS.items():
        f = ROOT / rel
        if not f.exists():
            err(f"missing plugin hook {rel}")
            continue
        text = read(f)
        try:
            json.loads(text)
        except ValueError as e:
            err(f"{rel}: invalid JSON ({e})")
        runner = text if "hooks/run.sh" not in text else read(HOOKS / "run.sh")  # Claude: run.sh finds python
        if "hooks/risk_gate.py" not in text or f"--target {target}" not in text or "python3" not in runner:
            err(f"{rel}: must run hooks/risk_gate.py --target {target} with python3")
    # Other tools auto-load these paths, so Claude-format files must not live there.
    for shared in ("agents", "hooks/hooks.json"):
        if (ROOT / shared).exists():
            err(f"{shared} is auto-loaded by other tools; keep each tool's files under adapters/ or hooks/<tool>.json")
    # Hook IDs: each hook config is listed once, and its fingerprint changes only on purpose.
    try:
        ids = json.loads(read(HOOK_IDS))
        listed = {h["file"]: (i, h["sha256"]) for i, h in ids["hooks"].items()}
        for rel, sha in hook_files().items():
            if rel not in listed:
                err(f"{rel}: hook config not listed in hooks/hook-ids.json (add it with an ID and sha256 {sha})")
            elif listed[rel][1] != sha:
                err(f"{rel} (hook {listed[rel][0]}) changed. Review the change; if it's right, set its sha256 in "
                    f"hooks/hook-ids.json to {sha}")
        for rel, (i, _) in listed.items():
            if not (ROOT / rel).exists():
                err(f"hooks/hook-ids.json: hook {i} names {rel}, which does not exist")
        # Every hook target has documented payloads that get the right answer (tests/test_risk_gate.py runs them).
        pending = ids.get("fixtures_pending", {})
        for target in sorted(set(PLUGIN_HOOKS.values()) | set(GUARD_TARGETS)):
            expects = {json.loads(read(f)).get("_expect") for f in (PAYLOADS / target).glob("*.json")}
            if not {"ask", "pass"} <= expects and target not in pending:
                err(f"tests/fixtures/payloads/{target}/: needs at least one 'ask' and one 'pass' payload fixture, "
                    "or a reason under fixtures_pending in hooks/hook-ids.json")
    except (OSError, ValueError, KeyError, AttributeError) as e:
        err(f"hooks/hook-ids.json: unreadable ({e})")
    # The root hooks.json is Antigravity's plugin hook: named groups, run from the plugin root (relative path).
    # Copilot reads a root hooks.json only for legacy plugins; the root Agent Plugins manifest makes it use
    # com.github.copilot/ instead.
    try:
        ag = json.loads(read(ROOT / "hooks.json"))
        if "hooks" in ag or not all(isinstance(g, dict) and set(g) & {"PreToolUse", "SessionStart"}
                                    for g in ag.values()) or "PreToolUse" not in ag.get("averforge-guard", {}):
            err("hooks.json: must be Antigravity's format, named hook groups (averforge-guard with PreToolUse)")
        if "./hooks/risk_gate.py" not in read(ROOT / "hooks.json"):
            err("hooks.json: Antigravity runs plugin hooks from the plugin root; call ./hooks/risk_gate.py")
    except (OSError, ValueError) as e:
        err(f"hooks.json: unreadable ({e})")
    # Codex reads its settings from root plugin.json extensions.com.openai when present, else .codex-plugin/plugin.json
    # (the two aren't merged). Whichever is in effect must declare the hook.
    try:
        root_m = json.loads(read(ROOT / "plugin.json"))
        overlay = root_m.get("extensions", {}).get("com.openai")
        overlay = overlay if isinstance(overlay, dict) else json.loads(read(ROOT / ".codex-plugin" / "plugin.json"))
        if "./hooks/codex.json" not in as_list(overlay.get("hooks", [])):
            err("the Codex manifest in effect doesn't declare hooks ./hooks/codex.json")
    except (OSError, ValueError, AttributeError) as e:
        err(f"Codex manifest: unreadable ({e})")
    if gate.exists():
        import subprocess
        r = subprocess.run([sys.executable, "-I", str(gate), "--self-test"], capture_output=True, text=True)
        if r.returncode != 0:
            err("risk_gate.py self-test failed: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    else:
        err("missing hooks/risk_gate.py")

    # Every tool's guardrails parse and call the shared risk gate with its own --target.
    for tool in GUARD_TARGETS:
        files = [f for f in (ADAPTERS / tool).rglob("*") if f.is_file()]
        if not files:
            err(f"adapters/{tool}: no files")
            continue
        wired = False
        for f in files:
            if f.suffix == ".json":
                try:
                    json.loads(read(f))
                except ValueError as e:
                    err(f"{f.relative_to(ROOT)}: invalid JSON ({e})")
                    continue
            if f.suffix in (".json", ".js"):
                text = read(f)
                if GUARD_SCRIPT in text:  # a .js plugin passes it as separate arguments: "--target", "opencode"
                    wired = wired or re.search(rf"--target\W+{tool}\b", text) is not None
        if not wired:
            err(f"adapters/{tool}: no hook runs {GUARD_SCRIPT} --target {tool}")
    for tool in CI_TARGETS:
        text = "".join(read(f) for f in (GUARDRAILS / tool).rglob("*") if f.is_file())
        if not all(f"{CHECK_SCRIPT} {c}" in text for c in ("evidence", "plan-check", "doctor", "adr-check")):
            err(f"guardrails/{tool}: CI must run {CHECK_SCRIPT} evidence, plan-check, adr-check and doctor")
        if tool.endswith("-enterprise") and not re.search(rf"(?m)^[^#\n]*{re.escape(CHECK_SCRIPT)} verify", text):
            err(f"guardrails/{tool}: the Enterprise template must run {CHECK_SCRIPT} verify")

    # Size caps keep the context agents load small.
    for f in SKILLS.rglob("*.md"):
        text = read(f)
        if text.startswith(GENERATED_NOTE[:30]) or "/templates/" in f.as_posix():
            continue  # generated from the blueprint, or copied into projects; grepped, not loaded whole
        cap = SKILL_BYTE_CAP if f.name == "SKILL.md" else REFERENCE_BYTE_CAP
        size = len(text.encode("utf-8"))
        if size > cap:
            err(f"{f.relative_to(ROOT).as_posix()}: {size:,} bytes, over the {cap:,}-byte cap")

    # Every tool's manifest: valid JSON, same name and version, closed schemas respected, paths exist.
    base = {}
    for rel in MANIFESTS:
        f = ROOT / rel
        if not f.exists():
            err(f"missing manifest {rel}")
            continue
        try:
            m = json.loads(read(f))
        except ValueError as e:
            err(f"{rel}: invalid JSON ({e})")
            continue
        base = base or m
        for key in ("name", "version", "repository"):
            if key == "repository" and key not in m:
                continue  # gemini-extension.json has no repository field
            if m.get(key) != base.get(key):
                err(f"{rel}: {key} '{m.get(key)}' differs from .claude-plugin/plugin.json ('{base.get(key)}')")
        allowed = {"plugin.json": AGENT_PLUGINS_KEYS, ".antigravity-plugin/plugin.json": ANTIGRAVITY_KEYS}.get(rel)
        if allowed and set(m) - allowed:
            err(f"{rel}: fields not in the published schema: {sorted(set(m) - allowed)}")
        if rel == "plugin.json" and m.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
            err("plugin.json: $schema must be the Agent Plugins 1.0.0 schema URL")
        if len(m.get("suggestedPrompts", [])) > 3:
            err(f"{rel}: at most 3 suggestedPrompts")
        paths = []
        for k, v in {**m, **m.get("interface", {})}.items():
            if k in {"icon", "logo", "composerIcon", "skills", "hooks", "agents", "workflows"}:
                paths += v if isinstance(v, list) else [v] if isinstance(v, str) else []
        for p in paths:
            if not (ROOT / p).exists():
                err(f"{rel}: path {p} does not exist")
        if rel == ".claude-plugin/plugin.json":
            listed = {Path(p).name for p in m.get("agents", [])}
            on_disk = {p.name for p in AGENTS.glob("*.md")}
            if listed != on_disk:
                err(f"{rel}: agents list doesn't match adapters/roles/ (missing {sorted(on_disk - listed)}, "
                    f"extra {sorted(listed - on_disk)})")
    for rel in MARKETPLACES:
        try:
            m = json.loads(read(ROOT / rel))
            if base.get("name") not in [p.get("name") for p in m.get("plugins", [])]:
                err(f"{rel}: does not list plugin '{base.get('name')}'")
        except (OSError, ValueError) as e:
            err(f"{rel}: unreadable ({e})")
    # Single-skill entries are generated (above); the guard entry is hand-kept, and plugins/ holds only the guard.
    guard_entry = [p for p in json.loads(read(ROOT / MARKETPLACES[0])).get("plugins", []) if p.get("name") == GUARD_PLUGIN]
    if [p.get("source") for p in guard_entry] != [f"./plugins/{GUARD_PLUGIN}"]:
        err(f"{MARKETPLACES[0]}: needs one {GUARD_PLUGIN} entry with source ./plugins/{GUARD_PLUGIN}")
    for d in sorted(PLUGINS.iterdir()) if PLUGINS.exists() else []:
        if d.name != GUARD_PLUGIN:
            err(f"plugins/{d.name}: not a generated plugin (delete it)")

    # Eval cases are well formed: a prompt, at least one typed grader, and any scaffold script present.
    evals = eval_cases()
    if not evals:
        err("evals/: no eval cases")
    for d in evals:
        rel = d.relative_to(ROOT).as_posix()
        if not (d / "prompt.md").exists() and not (d / "case.yaml").exists():
            err(f"{rel}: needs prompt.md or case.yaml")
        graders = list((d / "graders").glob("*.md"))
        if not graders:
            err(f"{rel}: needs at least one grader in graders/")
        for g in graders:
            m = re.search(r"(?m)^type:\s*(\S+)", read(g))
            if not m or m.group(1) not in EVAL_GRADERS:
                err(f"{g.relative_to(ROOT).as_posix()}: grader type must be one of {sorted(EVAL_GRADERS)}")
        case = d / "case.yaml"
        if case.exists():
            s = re.search(r"scaffold_script:\s*(\S+)", read(case))
            if s and not (d / s.group(1)).exists():
                err(f"{rel}: scaffold script {s.group(1)} is missing")

    # Every builder role carries the code-discipline block.
    for name in sorted(BUILDERS):
        text = read(AGENTS / f"{name}.md")
        if DISCIPLINE_START not in text or DISCIPLINE_END not in text:
            err(f"{ROLE_SRC}/{name}.md: no code-discipline markers (copy them from another builder role)")

    # The checker's list of state.md sections matches the template, so `doctor` can tell a 1.x project what's missing.
    template = re.findall(r"(?m)^##[ 	]+(.+?)\s*$", read(SKILLS / BUILD / "templates" / "state.md"))
    if tuple(template) != averforge_check.STATE_SECTIONS:
        err(f"scripts/averforge_check.py STATE_SECTIONS {averforge_check.STATE_SECTIONS} differ from the sections "
            f"of skills/{BUILD}/templates/state.md {tuple(template)}")

    # The doctor finds a stale path in a sample instruction file (self-test).
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "src").mkdir()
        (Path(tmp) / "AGENTS.md").write_text("Use `src/` and `lib/old_helpers.py`.\n", encoding="utf-8")
        found = doctor(tmp, quiet=True)
        if [p for _, p, _ in found] != ["lib/old_helpers.py"]:
            err(f"doctor self-test failed: {found}")

    # Forbidden phrases anywhere in skills, agents, hooks or guardrails.
    for f in (p for top in (SKILLS, ADAPTERS, HOOKS, GUARDRAILS, ROOT / "com.github.copilot") for p in top.rglob("*")):
        if f.is_file() and f.suffix in {".md", ".json", ".py", ".toml", ".rules"}:
            low = read(f).lower()
            for phrase in FORBIDDEN:
                if phrase in low and "forbidden" not in low[max(0, low.find(phrase) - 200):low.find(phrase)]:
                    err(f"{f.relative_to(ROOT)}: contains '{phrase}'")

    # Every adapted source is credited.
    notice = read(ROOT / "NOTICE.md") if (ROOT / "NOTICE.md").exists() else ""
    for f in (p for top in (SKILLS, AGENTS) for p in top.rglob("*.md")):
        for src in re.findall(r"Adapted from: ([^\n]+)", read(f)):
            for repo in re.findall(r"[\w.-]+/[\w.-]+", src):
                if repo not in notice:
                    err(f"{f.relative_to(ROOT)}: source {repo} missing from NOTICE.md")

    # The agent matrix: well formed, generated into the README, and the guard targets agree with it.
    for markers, what in ((README_TABLE, "install"), (README_SKILLS, "skills")):
        if not all(m in read(ROOT / "README.md") for m in markers):
            err(f"README.md: no {what} table markers {markers[0]} ... {markers[1]}")
    if sorted(SKILL_ORDER) != sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md")):
        err("scripts/kit.py: SKILL_ORDER must list every skill in skills/ exactly once")
    errors += agent_problems(agent_matrix(), GUARD_TARGETS + ADVISORY_TARGETS)

    # README counts match the disk; dated facts past their check cadence warn (they never fail a build).
    errors += readme_count_problems(read(ROOT / "README.md"))
    refs = [(f.relative_to(ROOT).as_posix(), read(f)) for f in sorted(SKILLS.rglob("*.md")) if "shared" not in f.parts]
    for w in staleness_warnings(datetime.date.today(), read(ROOT / "review-schedule.md"), refs):
        print("WARN " + w)
    gov_errors, gov_warnings = governance_problems(datetime.date.today())
    errors += gov_errors
    for w in gov_warnings:
        print("WARN " + w)

    if errors:
        print("\n".join("FAIL " + e for e in errors))
        print(f"\n{len(errors)} problem(s)")
        sys.exit(1)
    print(f"ok: {len(skill_meta)} skills, {len(list(AGENTS.glob('*.md')))} agents, "
          f"{len(rows)} checklist items owned, {len(MANIFESTS)} tool manifests in sync, "
          f"guardrails for {len(GUARD_TARGETS)} tools (+{len(ADVISORY_TARGETS)} advisory) and {len(CI_TARGETS)} CI systems, {len(evals)} eval cases")


# ---------- README counts and review dates ----------

NUMBER_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                           "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
# Phrases in README.md that state a count, and what each counts. Agents and roles only after "the", so "at most four
# agents in parallel" (a limit, not a count) isn't read as one.
README_COUNTS = [(r"\b(\w+) Agent Skills\b", "skills"), (r"\ball (\w+) skills\b", "skills"),
                 (r"\b(\w+) knowledge skills\b", "knowledge"), (r"\bthe (\w+) (?:specialist )?(?:agents|roles)\b", "agents"),
                 (r"\b(\w+) builder roles\b", "builders"), (r"\b(\w+) (?:read-only )?reviewers\b", "reviewers"),
                 (r"\b(\w+) eval cases\b", "evals")]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
CADENCE = {"quarter": 3, "six months": 6, "year": 12}
AS_OF_LINE = re.compile(r"(?mi)^Current as of (\w+) (\d{4}); check every (quarter|six months|year)\b")


def eval_cases():
    return [d for d in sorted((ROOT / "evals").glob("*"))
            if d.is_dir() and d.name != "results" and not d.name.startswith(("_", "."))]  # skip __pycache__


def disk_counts():
    agents = len(list(AGENTS.glob("*.md")))
    return {"skills": len(list(SKILLS.glob("*/SKILL.md"))), "knowledge": len(KNOWLEDGE_SKILLS), "agents": agents,
            "builders": agents - len(REVIEWERS), "reviewers": len(REVIEWERS), "evals": len(eval_cases())}


def readme_count_problems(text, counts=None):
    """A problem for each count README.md states that differs from the disk."""
    counts = counts or disk_counts()
    problems = []
    for n, line in enumerate(text.splitlines(), 1):
        for pattern, what in README_COUNTS:
            for m in re.finditer(pattern, line, re.I):
                word = m.group(1).lower()
                value = int(word) if word.isdigit() else NUMBER_WORDS.get(word)
                if value is not None and value != counts[what]:
                    problems.append(f"README.md:{n}: '{m.group(0)}' but there are {counts[what]} ({what})")
    return problems


def staleness_warnings(today, schedule, refs):
    """Warnings for review-schedule.md sections and dated references past their check cadence. `refs` is
    [(relative path, text)]; a reference opts in with 'Current as of <Month YYYY>; check every <cadence>.'"""
    def overdue(month, year, cadence):
        """(late?, "Month YYYY" the check was due by the end of). Months count from January of `year`, from 0."""
        due = MONTHS.index(month.lower()) + CADENCE[cadence]
        late_from = datetime.date(int(year) + (due + 1) // 12, (due + 1) % 12 + 1, 1)
        return today >= late_from, f"{MONTHS[due % 12].title()} {int(year) + due // 12}"
    warnings = []
    asof = re.search(r"(?i)as of (\w+) (\d{4})", schedule)
    if not asof or asof.group(1).lower() not in MONTHS:
        warnings.append("review-schedule.md: no 'as of <Month YYYY>' date to check the cadence against")
    else:
        for name, cadence in re.findall(r"(?m)^## (.+?) \(check every (quarter|six months|year)\)", schedule):
            late, by = overdue(asof.group(1), asof.group(2), cadence)
            if late:
                warnings.append(f"review-schedule.md: '{name}' was due for a check by the end of {by} "
                                f"(values as of {asof.group(1)} {asof.group(2)})")
    for rel, text in refs:
        m = AS_OF_LINE.search(text)
        if m and m.group(1).lower() in MONTHS:
            late, by = overdue(m.group(1), m.group(2), m.group(3).lower())
            if late:
                warnings.append(f"{rel}: due for a check by the end of {by} (current as of {m.group(1)} {m.group(2)})")
    return warnings


STATE_KEY = re.compile(r"^-\s*([^:\n|\[]+?):")


def split_sections(text):
    """[[heading or None, lines]]: the text before the first `## ` heading, then one block per section."""
    blocks = [[None, []]]
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            blocks.append([line[3:].strip(), []])
        blocks[-1][1].append(line)
    return blocks


def upgrade(project, write=False):
    """Add the template's missing `## ` sections and `- Key:` settings to a project's state.md. Never changes a line.

    A dry run unless `write`: it lists what it would add. New sections go where the template puts them; new settings
    go at the end of their section, as the template writes them (an empty value means unset).
    """
    state = Path(project).resolve() / ".averforge" / "state.md"
    if not state.exists():
        print(f"no {state}: run the averforge skill once to create it")
        return 2
    raw = state.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    have = split_sections(raw.replace("\r\n", "\n"))
    template = split_sections(read(SKILLS / BUILD / "templates" / "state.md"))
    order = [n for n, _ in template if n]
    key = lambda line: (STATE_KEY.match(line) or [None, ""])[1].strip().lower()
    changes = []
    for name, lines in have:
        wanted = next((t for n, t in template if n and n == name), [])
        keys = {key(line) for line in lines} - {""}
        new = [t for t in wanted if key(t) and key(t) not in keys]
        if new:
            at = max(i for i, line in enumerate(lines) if line.strip()) + 1
            lines[at - 1] = lines[at - 1].rstrip("\n") + "\n"
            lines[at:at] = new
            changes += [f"add to ## {name}: {t.strip()}" for t in new]
    for name, lines in template:
        if not name or name in {n for n, _ in have}:
            continue
        later = [i for i, (n, _) in enumerate(have) if n in order and order.index(n) > order.index(name)]
        at = later[0] if later else len(have)
        before = have[at - 1][1]
        if before and before[-1].strip():  # keep a blank line between sections
            before[-1] = before[-1].rstrip("\n") + "\n"
            before.append("\n")
        block = list(lines)
        block[-1] = block[-1].rstrip("\n") + "\n"
        have.insert(at, [name, block])
        changes.append(f"add section ## {name}")
    for c in changes:
        print(c)
    if not changes:
        print(f"{state}: nothing to add")
        return 0
    if write:
        text = "".join(line for _, lines in have for line in lines)
        state.write_bytes(text.replace("\n", newline).encode("utf-8"))
        print(f"\nwrote {state}: {len(changes)} addition(s), no existing line changed")
    else:
        print(f"\ndry run: {len(changes)} addition(s). Run with --write to apply them")
    return 0


def guard(tool, project):
    """Copy the risk gate, the project checker and one tool's guardrail files into a project. Never overwrites."""
    targets = GUARD_TARGETS + ADVISORY_TARGETS + CI_TARGETS
    if tool not in targets:
        print(f"unknown tool '{tool}'. Choose one of: {', '.join(targets)}")
        sys.exit(2)
    dest = Path(project).resolve()
    if not dest.is_dir():
        print(f"not a folder: {dest}")
        sys.exit(2)
    advisory = tool in ADVISORY_TARGETS  # no hook to run the gate, so only the checker, agents and AGENTS.md rules
    pairs = [] if advisory else [(HOOKS / "risk_gate.py", dest / GUARD_SCRIPT)]
    pairs += [(ROOT / "scripts" / "averforge_check.py", dest / CHECK_SCRIPT)]
    for src in dict.fromkeys([(GUARDRAILS if tool in CI_TARGETS else ADAPTERS) / tool]
                             + ([ADAPTERS / "advisory"] if advisory else [])):
        pairs += [(f, dest / f.relative_to(src)) for f in sorted(src.rglob("*")) if f.is_file()]
    copy_new(pairs, dest)
    if tool == "trae":  # exit 2 blocks in Trae; PowerShell can't run the POSIX command and exits otherwise
        print("\nWARNING: on Windows Trae runs hooks in PowerShell, where this hook command doesn't run, and Trae then "
              "lets the call through. The guard works on macOS and Linux only.")
    print("\nReview the files above before committing them. " + (
        "This agent has no hook: AGENTS.md holds the safety rules, advisory, not enforced." if advisory else
        "The hook needs python3 or python on PATH."))


def copy_new(pairs, dest, transform=None):
    """Copy each (source, target) pair that doesn't exist yet, as `transform(source)` bytes when given. Never
    overwrites: a different existing file is listed for a hand merge. Returns the skipped relative paths."""
    merge = []
    for a, b in pairs:
        rel = b.relative_to(dest).as_posix()
        data = transform(a) if transform else a.read_bytes()
        if b.exists():
            if b.read_bytes() == data:
                print(f"same     {rel}")
            else:
                merge.append((rel, a.relative_to(ROOT).as_posix()))
            continue
        b.parent.mkdir(parents=True, exist_ok=True)
        b.write_bytes(data)
        print(f"added    {rel}")
    for rel, a in merge:
        print(f"skipped  {rel} (already exists; merge {a} into it by hand)")
    return [rel for rel, _ in merge]


def spec_only(path):
    """A file's bytes, with a SKILL.md's Claude Code-only frontmatter lines left out (CLAUDE_ONLY_FIELDS), and its
    `allowed-tools`, whose values are Claude Code tool names (Agent) that other tools don't have."""
    data = path.read_bytes()
    if path.name != "SKILL.md":
        return data
    head, sep, body = data.decode("utf-8").partition("\n---\n")
    keep = [line for line in head.split("\n") if line.split(":", 1)[0] not in CLAUDE_ONLY_FIELDS | {"allowed-tools"}]
    return ("\n".join(keep) + sep + body).encode("utf-8")


def find_agent(tool):
    agents = {a["id"]: a for a in agent_matrix()}
    if tool not in agents:
        print(f"unknown tool '{tool}'. Choose one of: {', '.join(agents)}")
        sys.exit(2)
    return agents[tool]


def skills_copy(folder, project):
    """Copy the eleven skills into one skill folder of a project (no plugin, no CLI), then check each copy works
    on its own. Never overwrites. Returns the number of problems."""
    dest = Path(project).resolve()
    if not dest.is_dir():
        print(f"not a folder: {dest}")
        sys.exit(2)
    pairs = [(f, dest / folder / f.relative_to(SKILLS)) for f in sorted(SKILLS.rglob("*"))
             if f.is_file() and ".claude-plugin" not in f.relative_to(SKILLS).parts and "__pycache__" not in f.parts]
    copy_new(pairs, dest, None if folder == ".claude/skills" else spec_only)
    problems = [f"{d.name}: {p}" for d in sorted((dest / folder).iterdir()) if d.name in averforge_check.KIT_SKILLS
                for p in standalone_problems(d)]
    for p in problems:
        print(f"problem  {folder}/{p}")
    return len(problems)


def detected(project):
    """Agents a project already uses, from the folders and files they keep in it."""
    dest = Path(project).resolve()
    return [a for a in agent_matrix() if any((dest / p).exists() for p in a["detect"]["paths"])]


def install(project, tools=None):
    """Skills once per folder the chosen agents read (the shared .agents/skills where an agent reads it), then each
    agent's guard. `tools` defaults to the agents the project already uses; with none found, .agents/skills only."""
    agents = [find_agent(t) for t in tools] if tools else detected(project)
    print("agents: " + (", ".join(a["name"] for a in agents) if agents else
                        "none found in the project; installing to .agents/skills (choose with --tools a,b)"))
    folders = []
    # Claude Code first: it reads only .claude/skills, and the agents that also read that folder then need no copy.
    for a in sorted(agents or [find_agent("other")], key=lambda a: a["id"] != "claude"):
        if not set(a["skills"]) & set(folders):
            folders.append(".agents/skills" if ".agents/skills" in a["skills"] else a["skills"][0])
    twice = [a["name"] for a in agents if len(set(a["skills"]) & set(folders)) > 1]
    problems = 0
    for folder in folders:
        print(f"\nskills -> {folder}/")
        problems += skills_copy(folder, project)
    for target in dict.fromkeys(a["guard"] for a in agents if a["guard"]):
        print(f"\nguard {target}")
        guard(target, project)
    if twice:
        print(f"\nnote: {', '.join(twice)} read more than one of {', '.join(folders)}, so each skill shows up twice "
              "there. Harmless, but you can delete the copy that agent doesn't need.")
    print("\nInstall in one way per project: if you also installed an Averforge plugin, remove these copies or the "
          "plugin, or the skills load twice.")
    return 1 if problems else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "check":
        check()
    elif cmd == "guard" and len(sys.argv) == 4:
        guard(sys.argv[2], sys.argv[3])
    elif cmd == "skills-copy" and len(sys.argv) == 4:
        sys.exit(1 if skills_copy(find_agent(sys.argv[2])["skills"][0], sys.argv[3]) else 0)
    elif cmd == "install" and len(sys.argv) in (3, 5) and (len(sys.argv) == 3 or sys.argv[3] == "--tools"):
        sys.exit(install(sys.argv[2], sys.argv[4].split(",") if len(sys.argv) == 5 else None))
    elif cmd == "upgrade" and len(sys.argv) in (3, 4):
        sys.exit(upgrade(next(a for a in sys.argv[2:] if a != "--write"), "--write" in sys.argv))
    elif cmd in averforge_check.COMMANDS:
        sys.exit(averforge_check.main(sys.argv[1:]))
    else:
        print(__doc__)
        sys.exit(2)
