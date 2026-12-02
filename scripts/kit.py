"""Build and check the averforge skills from the blueprint, and install the guardrails.

    python scripts/kit.py build                    # regenerate skill references, role files and templates
    python scripts/kit.py check                    # validate skills, agents, hook and guardrails; non-zero exit on failure
    python scripts/kit.py guard <tool> <project>   # copy the risk gate and <tool>'s guardrail files into a project
    python scripts/kit.py doctor <project>         # find stale paths and other problems in a project's agent instruction files
    python scripts/kit.py evidence|verify|plan-check|status|report|triage <project>   # project checks; see scripts/averforge_check.py

Standard library only. Run from anywhere; paths are resolved from this file.
"""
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
CLAUDE = ROOT / "claude"           # Claude Code-only parts, kept out of the folders other tools auto-load
AGENTS = CLAUDE / "agents"
HOOKS = ROOT / "hooks"
# One manifest per tool. All must share the name and version in .claude-plugin/plugin.json.
MANIFESTS = [".claude-plugin/plugin.json", "plugin.json", ".antigravity-plugin/plugin.json",
             ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json", ".devin-plugin/plugin.json",
             "gemini-extension.json"]
EVAL_GRADERS = {"regex", "file_exists", "tool_used", "tool_order", "llm", "baseline"}
MARKETPLACES = [".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json", ".agents/plugins/marketplace.json"]
PLUGIN_HOOKS = {"claude/hooks.json": "claude", "hooks/codex.json": "codex", "hooks/cursor.json": "cursor",
                "com.github.copilot/hooks/hooks.json": "copilot"}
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
EVALS = ROOT / "evals"
FIXTURE = EVALS / "_fixtures" / "shopkit" / "generate.py"
GUARDRAILS = ROOT / "guardrails"
GUARD_SCRIPT = ".averforge-guard/risk_gate.py"
CHECK_SCRIPT = ".averforge-guard/averforge_check.py"
# Size caps (about 4 characters per token), so the skills can't bloat the context agents load.
# Caps in bytes, not characters: Antigravity truncates a preloaded SKILL.md body at 24,000 bytes, and non-ASCII
# characters (dashes, arrows) take 2-3 bytes each.
SKILL_BYTE_CAP = 24_000       # each SKILL.md, loaded whenever the skill runs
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
REVIEWERS = {"security-reviewer", "code-reviewer"}
# Agent Skills spec fields, plus three that several tools honour and the rest ignore.
SKILL_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools",
                "user-invocable", "disable-model-invocation", "argument-hint"}
GUARD_TARGETS = ["claude", "codex", "copilot", "cursor", "antigravity", "gemini"]
CI_TARGETS = ["ci-github", "ci-gitlab"]   # evidence gate in the project's CI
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
        r = GENERATED_NOTE.replace("averforge-blueprint.md", f"claude/agents/{f.name}")
        r += f"# Role: {f.stem}\n\n{meta.get('description', '')}\n\n"
        r += f"- **Tools you may use:** {', '.join(tools)}. {limits}\n"
        r += f"- **Read these skills first:** {', '.join(as_list(meta.get('skills', [])))}.\n\n"
        out[SKILLS / BUILD / "references" / "roles" / f.name] = r + body.strip() + "\n"
        if f.stem in REVIEWERS:  # Cursor enforces read-only per subagent; Codex can't (sandbox is per session)
            out[GUARDRAILS / "cursor" / ".cursor" / "agents" / f.name] = (
                f"---\nname: {f.stem}\ndescription: {meta.get('description', '')}\nmodel: inherit\nreadonly: true\n---\n\n"
                + GENERATED_NOTE.replace("averforge-blueprint.md", f"claude/agents/{f.name}") + body.strip() + "\n")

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
    return out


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

def build():
    for path, content in expected_files().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"generated {len(expected_files())} files")


def check():
    errors = []
    err = errors.append

    # Generated files are in sync with the blueprint.
    for path, content in expected_files().items():
        if not path.exists() or read(path) != content:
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
    for s in KNOWLEDGE_SKILLS + [BUILD]:
        if s not in skill_meta:
            err(f"missing skill: {s}")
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
        if "hooks/risk_gate.py" not in text or f"--target {target}" not in text or "python3" not in text:
            err(f"{rel}: must run hooks/risk_gate.py --target {target} with python3")
    # Other tools auto-load these paths, so Claude-format files must not live there.
    for shared in ("agents", "hooks/hooks.json", "hooks.json"):
        if (ROOT / shared).exists():
            err(f"{shared} is auto-loaded by other tools; keep Claude Code files under claude/")
    if gate.exists():
        import subprocess
        r = subprocess.run([sys.executable, "-I", str(gate), "--self-test"], capture_output=True, text=True)
        if r.returncode != 0:
            err("risk_gate.py self-test failed: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    else:
        err("missing hooks/risk_gate.py")

    # Every tool's guardrails parse and call the shared risk gate with its own --target.
    for tool in GUARD_TARGETS:
        files = [f for f in (GUARDRAILS / tool).rglob("*") if f.is_file()]
        if not files:
            err(f"guardrails/{tool}: no files")
            continue
        wired = False
        for f in files:
            if f.suffix == ".json":
                try:
                    json.loads(read(f))
                except ValueError as e:
                    err(f"{f.relative_to(ROOT)}: invalid JSON ({e})")
                    continue
                text = read(f)
                if GUARD_SCRIPT in text:
                    wired = wired or f"--target {tool}" in text
        if not wired:
            err(f"guardrails/{tool}: no hook runs {GUARD_SCRIPT} --target {tool}")
    for tool in CI_TARGETS:
        text = "".join(read(f) for f in (GUARDRAILS / tool).rglob("*") if f.is_file())
        if not all(f"{CHECK_SCRIPT} {c}" in text for c in ("evidence", "plan-check", "doctor")):
            err(f"guardrails/{tool}: CI must run {CHECK_SCRIPT} evidence, plan-check and doctor")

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
            if k in {"icon", "logo", "composerIcon", "skills", "hooks", "agents"}:
                paths += v if isinstance(v, list) else [v] if isinstance(v, str) else []
        for p in paths:
            if not (ROOT / p).exists():
                err(f"{rel}: path {p} does not exist")
        if rel == ".claude-plugin/plugin.json":
            listed = {Path(p).name for p in m.get("agents", [])}
            on_disk = {p.name for p in AGENTS.glob("*.md")}
            if listed != on_disk:
                err(f"{rel}: agents list doesn't match claude/agents/ (missing {sorted(on_disk - listed)}, "
                    f"extra {sorted(listed - on_disk)})")
    for rel in MARKETPLACES:
        try:
            m = json.loads(read(ROOT / rel))
            if base.get("name") not in [p.get("name") for p in m.get("plugins", [])]:
                err(f"{rel}: does not list plugin '{base.get('name')}'")
        except (OSError, ValueError) as e:
            err(f"{rel}: unreadable ({e})")

    # Eval cases are well formed: a prompt, at least one typed grader, and any scaffold script present.
    evals = [d for d in sorted((ROOT / "evals").glob("*"))
             if d.is_dir() and d.name != "results" and not d.name.startswith(("_", "."))]  # skip __pycache__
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
            err(f"claude/agents/{name}.md: no code-discipline markers (copy them from another builder role)")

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
    for f in (p for top in (SKILLS, CLAUDE, HOOKS, GUARDRAILS, ROOT / "com.github.copilot") for p in top.rglob("*")):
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

    if errors:
        print("\n".join("FAIL " + e for e in errors))
        print(f"\n{len(errors)} problem(s)")
        sys.exit(1)
    print(f"ok: {len(skill_meta)} skills, {len(list(AGENTS.glob('*.md')))} agents, "
          f"{len(rows)} checklist items owned, {len(MANIFESTS)} tool manifests in sync, "
          f"guardrails for {len(GUARD_TARGETS)} tools and {len(CI_TARGETS)} CI systems, {len(evals)} eval cases")


def guard(tool, project):
    """Copy the risk gate, the project checker and one tool's guardrail files into a project. Never overwrites."""
    if tool not in GUARD_TARGETS + CI_TARGETS:
        print(f"unknown tool '{tool}'. Choose one of: {', '.join(GUARD_TARGETS + CI_TARGETS)}")
        sys.exit(2)
    dest = Path(project).resolve()
    if not dest.is_dir():
        print(f"not a folder: {dest}")
        sys.exit(2)
    src = GUARDRAILS / tool
    pairs = [(HOOKS / "risk_gate.py", dest / GUARD_SCRIPT),
             (ROOT / "scripts" / "averforge_check.py", dest / CHECK_SCRIPT)]
    pairs += [(f, dest / f.relative_to(src)) for f in sorted(src.rglob("*")) if f.is_file()]
    merge = []
    for a, b in pairs:
        rel = b.relative_to(dest).as_posix()
        if b.exists():
            if b.read_bytes() == a.read_bytes():
                print(f"same     {rel}")
            else:
                merge.append((rel, a.relative_to(ROOT).as_posix()))
            continue
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(a, b)
        print(f"added    {rel}")
    for rel, a in merge:
        print(f"skipped  {rel} (already exists; merge {a} into it by hand)")
    print(f"\nReview the files above before committing them. The hook needs python3 or python on PATH.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "check":
        check()
    elif cmd == "guard" and len(sys.argv) == 4:
        guard(sys.argv[2], sys.argv[3])
    elif cmd in {"doctor", "evidence", "verify", "plan-check", "status", "report", "triage"}:
        sys.exit(averforge_check.main(sys.argv[1:]))
    else:
        print(__doc__)
        sys.exit(2)
