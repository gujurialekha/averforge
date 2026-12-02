"""Project checks for averforge: the evidence gate, plan check, task board, report and instruction-file doctor.

    python averforge_check.py evidence   [project] [--require]   # CI gate: exit 1 if any task's evidence shows a failure
    python averforge_check.py verify     [project]               # re-run state.md check commands; exit 1 if any fails now
    python averforge_check.py plan-check [project]               # parallel tasks don't share files; every criterion has a task
    python averforge_check.py status     [project]               # task board built from the plan files
    python averforge_check.py report     [project]               # results per role, recurring review findings, proposals
    python averforge_check.py doctor     [project]               # stale paths in agent instruction files
    python averforge_check.py triage     [project] [--paths a,b | --task T1 [--plan p] | --base <ref>] [--mode m]
                                                                  # the lowest tier a change may run at, and why

Standard library only. Reads files under the project folder; writes nothing; makes no network calls.
The one exception is `verify`: it runs the check commands recorded in .averforge/state.md, which run project code.
`kit.py guard` copies this file to <project>/.averforge-guard/ so a CI job can run it.

File formats (versioned so the parsers never guess):

Plan, .averforge/plans/*.md: a "Format: averforge-plan/1" line, an optional "Source PRD: <path>" line, and a
"## Tasks" table with the columns  ID | Task | Owner | Files | Satisfies | Parallel | Status, and optionally Tier.
Files and Satisfies are comma-separated; Parallel is a group label or "-"; Status is one of STATUSES; Tier is one of
TIERS, and never below what `triage` gives for the task's files.

Evidence, .averforge/evidence/<task>/summary.md, one "Key: value" per line:
    Format: averforge-evidence/1
    Plan: .averforge/plans/<file>        Task: <task ID from the plan>       Owner: <role>
    Satisfies: AC-001, NFR-001
    Check: <command> -> exit <code>[, <passed>/<total>]      (one line per check)
    Review: code-reviewer <pass|pass with notes|fail>; security-reviewer <pass|pass with notes|fail|n/a>
    Fix rounds: <n>       Finding tags: <rubric check names, or none>       Open: <items, or none>
"""
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

PLAN_FORMAT = "averforge-plan/1"
EVIDENCE_FORMAT = "averforge-evidence/1"
STATUSES = ("todo", "running", "review", "fix-1", "fix-2", "done", "blocked")
TASK_COLUMNS = ("id", "task", "owner", "files", "satisfies", "parallel", "status")
CRITERION = re.compile(r"\b(?:AC|NFR)-\d{3}\b")
CHECKLIST_ID = re.compile(r"\b[A-Z]{2,5}-\d{2}\b")  # API-03; criteria (AC-001) have three digits and don't match
ADR_REF = re.compile(r"(?<![\w./-])docs/adr/[\w./-]+?\.md")  # anchored: apps/x/docs/adr/... is a different file
# A document's own status: its first "Status: x" line, or a "## Status" heading followed by x.
STATUS = re.compile(r"(?mi)^(?:[-*\s]*status:[ \t]*|#{1,6}[ \t]*status[ \t]*\n\s*)[*_]*(\w+)")
CHECK_LINE = re.compile(r"^(.+?)\s*->\s*exit\s+(-?\d+)(?:\s*,\s*(\d+)\s*/\s*(\d+))?\s*$")
RECURRING = 3  # a review finding seen this many times deserves a proposal
VERIFY_TIMEOUT = 1800  # seconds per re-run check command
PLACEHOLDERS = {"-", "none", "n/a"}  # list values that mean "nothing"


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def split_list(value):
    return [v.strip().strip("`") for v in value.split(",") if v.strip() and v.strip() not in PLACEHOLDERS]


# ---------- plans ----------

def parse_plan(path):
    """{path, format, prd, tasks: [{id, task, owner, files, satisfies, parallel, status}]}"""
    text = read(path)
    fmt = re.search(r"(?m)^Format:\s*(\S+)", text)
    prd = re.search(r"(?m)^Source PRD:\s*`?([^`\s]+)`?", text)
    tasks, in_tasks, cols = [], False, None
    for line in text.splitlines():
        if re.match(r"^#{1,6}\s", line):
            in_tasks = line.strip("# ").strip().lower() == "tasks"
            cols = None
            continue
        if not in_tasks or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            names = [c.lower() for c in cells]
            if all(c in names for c in TASK_COLUMNS):
                cols = {c: names.index(c) for c in TASK_COLUMNS + (("tier",) if "tier" in names else ())}
            continue
        if set("".join(cells)) <= set("-: "):
            continue  # the |---| separator row
        row = {c: cells[i] if i < len(cells) else "" for c, i in cols.items()}
        tasks.append({
            "id": row["id"], "task": row["task"], "owner": row["owner"],
            "files": split_list(row["files"]), "satisfies": split_list(row["satisfies"]),
            "parallel": row["parallel"].strip(), "status": row["status"].strip().lower(),
            "tier": row.get("tier", "").strip().lower(),
        })
    return {"path": Path(path), "format": fmt.group(1) if fmt else None, "prd": prd.group(1) if prd else None,
            "tasks": tasks}


def retired(text):
    """True when a document's first status says it no longer stands (later `status:` lines are content)."""
    m = STATUS.search(text)
    return bool(m) and m.group(1).lower() in {"superseded", "rejected", "deprecated"}


def plans(root):
    return [parse_plan(p) for p in sorted((root / ".averforge" / "plans").glob("*.md"))]


def overlaps(a, b):
    a, b = a.rstrip("/"), b.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def plan_problems(root):
    """[(plan, message)] for every plan under the project."""
    problems = []
    for p in plans(root):
        rel = p["path"].relative_to(root).as_posix()
        if p["format"] != PLAN_FORMAT:
            problems.append((rel, f"missing 'Format: {PLAN_FORMAT}' line"))
        if not p["tasks"]:
            problems.append((rel, "no '## Tasks' table with columns " + " | ".join(TASK_COLUMNS)))
        phase, default = project_settings(root)
        for t in p["tasks"]:
            if t["status"] not in STATUSES:
                problems.append((rel, f"task {t['id']}: status '{t['status']}' is not one of {', '.join(STATUSES)}"))
            if t["tier"] in PLACEHOLDERS or not t["tier"]:
                continue
            if t["tier"] not in TIERS:
                problems.append((rel, f"task {t['id']}: tier '{t['tier']}' is not one of {', '.join(TIERS)}"))
                continue
            floor, why = triage(t["files"], phase=phase, tasks=len(p["tasks"]), default=default)
            if TIERS.index(t["tier"]) < TIERS.index(floor):
                problems.append((rel, f"task {t['id']}: tier {t['tier']} is below the {floor} floor ({why[-1]})"))
        groups = defaultdict(list)
        for t in p["tasks"]:
            if t["parallel"] and t["parallel"] != "-":
                groups[t["parallel"]].append(t)
        for g, members in groups.items():
            for i, a in enumerate(members):
                for b in members[i + 1:]:
                    shared = sorted({fa for fa in a["files"] for fb in b["files"] if overlaps(fa, fb)})
                    if shared:
                        problems.append((rel, f"tasks {a['id']} and {b['id']} run in parallel group {g} "
                                              f"but both change {', '.join(shared)}"))
        # Cross-artifact consistency: the ADRs and checklist items a plan cites must exist and still stand.
        text = read(p["path"])
        to_write = {f for t in p["tasks"] for f in t["files"]}  # an ADR a task will write needn't exist yet
        for ref in sorted(set(ADR_REF.findall(text)) - to_write):
            if not (root / ref).exists():
                problems.append((rel, f"cites {ref}, which does not exist"))
            elif retired(read(root / ref)):
                problems.append((rel, f"cites {ref}, which is superseded, rejected or deprecated"))
        listed = re.search(r"(?m)^Checklist:\s*(.+)$", text)
        cited = CHECKLIST_ID.findall(listed.group(1)) if listed else []
        cited += [c for t in p["tasks"] for c in t["satisfies"] if CHECKLIST_ID.fullmatch(c)]
        checklist = root / ".averforge" / "checklist.md"
        known = set(CHECKLIST_ID.findall(read(checklist))) if checklist.exists() else set()
        for c in sorted(set(cited) - known):
            problems.append((rel, f"cites checklist item {c}, which is not in .averforge/checklist.md"))
        if p["prd"]:
            prd = root / p["prd"]
            if not prd.exists():
                problems.append((rel, f"Source PRD {p['prd']} does not exist"))
            elif retired(read(prd)):
                problems.append((rel, f"Source PRD {p['prd']} is superseded, rejected or deprecated"))
            else:
                wanted = set(CRITERION.findall(read(prd)))
                covered = {c for t in p["tasks"] for c in t["satisfies"] if CRITERION.fullmatch(c)}
                for c in sorted(wanted - covered):
                    problems.append((rel, f"{c} in {p['prd']} is not covered by any task"))
                for c in sorted(covered - wanted):
                    problems.append((rel, f"tasks name {c}, which is not in {p['prd']}"))
    return problems


# ---------- evidence ----------

def parse_summary(path):
    text = read(path)
    field = lambda key: (re.search(rf"(?mi)^{key}:\s*(.*?)\s*$", text) or [None, ""])[1]
    checks = []
    for raw in re.findall(r"(?mi)^Check:\s*(.+)$", text):
        m = CHECK_LINE.match(raw.strip())
        checks.append({"raw": raw.strip(), "ok_format": bool(m),
                       "exit": int(m.group(2)) if m else None,
                       "passed": int(m.group(3)) if m and m.group(3) else None,
                       "total": int(m.group(4)) if m and m.group(4) else None})
    review = field("Review")
    code = re.search(r"code-reviewer\s+(pass with notes|pass|fail)", review, re.I)
    sec = re.search(r"security-reviewer\s+(pass with notes|pass|fail|n/a)", review, re.I)
    rounds = field("Fix rounds")
    return {"path": Path(path), "format": field("Format"), "plan": field("Plan").strip("`"), "task": field("Task"),
            "owner": field("Owner"), "satisfies": split_list(field("Satisfies")), "checks": checks,
            "code_review": code.group(1).lower() if code else None,
            "security_review": sec.group(1).lower() if sec else None,
            "fix_rounds": int(rounds) if rounds.isdigit() else None,
            "tags": [t.lower() for t in split_list(field("Finding tags"))],
            "open": split_list(field("Open"))}


def summaries(root):
    return [parse_summary(p) for p in sorted((root / ".averforge" / "evidence").glob("*/summary.md"))]


def evidence_problems(root):
    """(errors, warnings) for every task summary, plus done tasks with no evidence."""
    errors, warnings = [], []
    found = summaries(root)
    for s in found:
        rel = s["path"].relative_to(root).as_posix()
        if s["format"] != EVIDENCE_FORMAT:
            errors.append(f"{rel}: missing 'Format: {EVIDENCE_FORMAT}' line")
        if not s["checks"]:
            errors.append(f"{rel}: no Check lines; nothing proves the task works")
        for c in s["checks"]:
            if not c["ok_format"]:
                errors.append(f"{rel}: can't read check '{c['raw']}' (expected '<command> -> exit <code>[, <passed>/<total>]')")
            elif c["exit"] != 0:
                errors.append(f"{rel}: check failed (exit {c['exit']}): {c['raw']}")
            elif c["passed"] is not None and c["passed"] < c["total"]:
                errors.append(f"{rel}: only {c['passed']} of {c['total']} passed: {c['raw']}")
        if s["code_review"] is None:
            errors.append(f"{rel}: no code-reviewer verdict on the Review line")
        elif s["code_review"] == "fail":
            errors.append(f"{rel}: code review failed")
        if s["security_review"] == "fail":
            errors.append(f"{rel}: security review failed")
        if s["open"]:
            warnings.append(f"{rel}: open items for the user: {', '.join(s['open'])}")
    tiers = {(p["path"].relative_to(root).as_posix(), t["id"]): t["tier"] for p in plans(root) for t in p["tasks"]}
    for s in found:
        if tiers.get((s["plan"], s["task"])) == "enterprise" and s["security_review"] in (None, "n/a"):
            errors.append(f"{s['path'].relative_to(root).as_posix()}: task {s['task']} is Enterprise tier "
                          "but has no security-reviewer verdict")
    evidenced = defaultdict(set)
    for s in found:
        evidenced[s["plan"]].add(s["task"])
    for p in plans(root):
        rel = p["path"].relative_to(root).as_posix()
        for t in p["tasks"]:
            if t["status"] == "done" and t["id"] not in evidenced.get(rel, set()):
                errors.append(f"{rel}: task {t['id']} is marked done but has no evidence summary")
    return errors, warnings


# ---------- verify ----------

def check_commands(root):
    """{label: command} from the bullets under '## Check commands' in .averforge/state.md."""
    state = root / ".averforge" / "state.md"
    if not state.exists():
        return {}
    section = re.search(r"(?ms)^## Check commands\s*$(.*?)(?=^## |\Z)", read(state))
    found = re.findall(r"(?m)^-\s*([^:\n]+):[ \t]*(\S.*?)\s*$", section.group(1)) if section else []
    commands = {}
    for label, value in found:
        quoted = re.search(r"`([^`]+)`", value)  # "- Tests: `npm test` (unit)" -> npm test
        cmd = quoted.group(1).strip() if quoted else value
        if cmd.lower() not in PLACEHOLDERS:
            commands[label.strip()] = cmd
    return commands


def cmd_verify(root):
    """Re-run the recorded check commands; fail if any doesn't exit 0 now.

    Together with `evidence` (every recorded Check line exits 0) this catches a made-up exit code for any
    command that state.md records.
    """
    commands = check_commands(root)
    if not commands:
        print("FAIL  no check commands under '## Check commands' in .averforge/state.md: nothing to verify")
        return 1
    failed = 0
    for label, cmd in commands.items():
        try:
            result = f"exit {subprocess.run(cmd, shell=True, cwd=root, timeout=VERIFY_TIMEOUT).returncode}"
        except subprocess.TimeoutExpired:  # ponytail: kills the shell only; a CI job timeout reaps the rest
            result = "timeout"
        failed += result != "exit 0"
        print(f"{'ok   ' if result == 'exit 0' else 'FAIL '} {label}: {cmd} -> {result}")
    print(f"\n{'verify failed' if failed else 'verify passed'}: {len(commands)} command(s), {failed} failed")
    return 1 if failed else 0


# ---------- triage ----------

TIERS = ("lite", "standard", "enterprise")
REVIEWERS = {"lite": "code-reviewer at the standard model tier, with the Lite reviewer brief (diff only)",
             "standard": "code-reviewer at the strong model tier",
             "enterprise": "code-reviewer and security-reviewer, both at the strong model tier"}
# Paths and added lines that touch security-sensitive behaviour: Enterprise, so security-reviewer looks too.
SENSITIVE_PATH = re.compile(
    r"auth(?!or)|login|logout|passw|session|oauth|oidc|saml|jwt|jwk|perm|rbac|(^|[/_.-])acl|polic|guard|admin|impersonat"
    r"|csrf|cors|xss|saniti[sz]|middleware|(^|[/_.-])(sso|otp|totp|mfa|2fa|keys?|api[_-]?keys?)([/_.-]|$)"
    r"|(^|[/_.-])roles?([/_.-]|$)|tenan|billing|payment|invoice|checkout|subscription|stripe|paddle|webhook|upload"
    r"|attachment|multipart|secret|credential|crypt|hmac|signature|kms|keystore|(^|/)\.env|\.(pem|key|p12|pfx)$"
    r"|(^|[/_.-])certs?([/_.-]|$)|pii|gdpr|privacy|consent|personal"
    r"|(^|[/_.-])(ai|llm|rag|prompts?|embeddings?|openai|anthropic)([/_.-]|$)", re.I)
SENSITIVE_DIFF = re.compile(
    r"passw|secret|api[_-]?key|access[_-]?token|refresh[_-]?token|bearer|\bjwt\b|\bsession\b|cookie|csrf"
    r"|authori[sz]|authenticat|permission|tenant[_-]?id|org[_-]?id|stripe|payment|refund|invoice|webhook|hmac"
    r"|encrypt|decrypt|signature|upload|multipart|\beval\(|\bexec\(|subprocess|shell\s*=\s*true|innerhtml"
    r"|dangerouslysetinnerhtml|\.raw\(|openai|anthropic|\bllm\b", re.I)
# Schema, infrastructure, CI/CD, containers, deploy config, dependency manifests and tool config: Enterprise.
INFRA_PATH = re.compile(
    r"(^|/)(migrations?|alembic)/|(^|/)db/migrate/|(^|/)prisma/|\.sql$|(^|/)(schema|structure)\.(prisma|rb|sql)$"
    r"|\.tfvars$|\.tf$|(^|/)(terraform|pulumi|cdk|infra|infrastructure|k8s|kubernetes|helm|charts|deploy|ansible)/"
    r"|(^|/)Dockerfile[^/]*$|(^|/)(docker-)?compose[^/]*\.ya?ml$|(^|/)\.github/"
    r"|(^|/)\.gitlab-ci\.yml$|(^|/)Jenkinsfile$|(^|/)\.circleci/|azure-pipelines|(^|/)\.buildkite/"
    r"|(^|/)(vercel\.json|netlify\.toml|fly\.toml|render\.yaml|app\.yaml|Procfile|wrangler\.toml|serverless\.ya?ml)$"
    r"|(^|/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|requirements[^/]*\.txt|pyproject\.toml"
    r"|poetry\.lock|uv\.lock|Pipfile(\.lock)?|go\.(mod|sum)|Cargo\.(toml|lock)|Gemfile(\.lock)?|composer\.(json|lock)"
    r"|pom\.xml|build\.gradle(\.kts)?|[^/]+\.csproj)$"
    r"|(^|/)\.(averforge-guard|claude|codex|cursor|gemini|agents|husky)/|(^|/)\.?mcp\.json$", re.I)
# Docs, tests, copy, styles and images: the only changes that can stay Lite.
LITE_PATH = re.compile(
    r"\.(md|mdx|rst|adoc|txt)$|(^|/)docs?/|(^|/)(tests?|__tests__|specs?|e2e|cypress|playwright)/"
    r"|\.(test|spec)\.[cm]?[jt]sx?$|(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(css|scss|sass|less)$"
    r"|(^|/)(locales?|i18n|translations|lang)/|\.(po|pot)$|\.(svg|png|jpe?g|gif|webp|ico)$", re.I)
DOC_TEXT = re.compile(r"\.(md|mdx|rst|adoc|txt)$", re.I)  # prose: its added lines aren't scanned for sensitive words
LITE_MAX_FILES, STANDARD_MAX_FILES, STANDARD_MAX_LINES = 3, 5, 400


def triage(paths, added="", lines=None, phase=None, mode=None, tasks=1, default="lite"):
    """(tier, reasons): the lowest tier a change may run at, and the rule behind every raise.

    Rules only raise the tier, never lower it; the model or the user may raise it further.
    """
    floor, why = 0, []

    def raise_to(tier, reason):
        nonlocal floor
        why.append(f"{tier}: {reason}")
        floor = max(floor, TIERS.index(tier))

    if default in TIERS[1:]:
        raise_to(default, "'Default tier' in .averforge/state.md")
    paths = [p.replace("\\", "/").removeprefix("./") for p in paths]
    paths = [p for p in paths if not p.startswith(".averforge/")]  # the coordinator's own state and evidence
    if not paths:
        raise_to("standard", "no changed files are known, so nothing proves the change is small")
    for p in paths:
        if SENSITIVE_PATH.search(p):
            raise_to("enterprise", f"sensitive path {p}")
        elif INFRA_PATH.search(p):
            raise_to("enterprise", f"schema, infrastructure, CI, deploy, dependency or tool config: {p}")
        elif not LITE_PATH.search(p):
            raise_to("standard", f"application code: {p}")
    m = SENSITIVE_DIFF.search(added or "")
    if m:
        raise_to("enterprise", f"the added lines mention '{m.group(0)}'")
    if len(paths) > LITE_MAX_FILES:
        raise_to("standard", f"{len(paths)} files (Lite allows {LITE_MAX_FILES})")
    if len(paths) > STANDARD_MAX_FILES or (lines or 0) > STANDARD_MAX_LINES:
        raise_to("standard", f"{len(paths)} files, {lines or '?'} changed lines: review it as one change at least")
    if tasks > 1:
        raise_to("standard", f"the plan has {tasks} tasks")
    if phase is not None and phase >= 4:
        raise_to("enterprise", f"phase P{phase}")
    if mode in ("launch", "operate"):
        raise_to("enterprise", f"{mode} mode")
    return TIERS[floor], why


def project_settings(root):
    """(phase number or None, default tier) from .averforge/state.md."""
    state = root / ".averforge" / "state.md"
    text = read(state) if state.exists() else ""
    phase = re.search(r"(?mi)^-?\s*Current phase:\s*P(\d)", text)
    default = re.search(r"(?mi)^-?\s*Default tier:\s*(\w+)", text)
    return (int(phase.group(1)) if phase else None,
            default.group(1).lower() if default and default.group(1).lower() in TIERS else "lite")


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else None


def changed_files(root, base=None):
    """(paths, added text, changed lines) of the working tree against `base` (default HEAD), untracked files included.

    None when this isn't a git repository.
    """
    if git(root, "rev-parse", "--git-dir") is None:
        return None
    base = base or ("HEAD" if git(root, "rev-parse", "--verify", "-q", "HEAD") else None)
    ref = [base] if base else []
    paths, lines = [], 0
    for row in (git(root, "diff", "--numstat", *ref) or "").splitlines():
        added, removed, path = row.split("\t", 2)
        paths.append(path)
        lines += int(added) + int(removed) if added.isdigit() and removed.isdigit() else 0
    added, current = [], ""
    for line in (git(root, "diff", "-U0", *ref) or "").splitlines():
        if line.startswith("+++ "):
            current = line[4:].removeprefix("b/")
        elif line.startswith("+") and not DOC_TEXT.search(current):  # prose about passwords isn't a password change
            added.append(line[1:])
    for path in (git(root, "ls-files", "--others", "--exclude-standard") or "").splitlines():
        paths.append(path)
        try:
            body = (root / path).read_text(encoding="utf-8", errors="replace")[:200_000]
        except OSError:
            continue
        lines += body.count("\n")
        if not DOC_TEXT.search(path):
            added.append(body)
    return paths, "\n".join(added), lines


def cmd_triage(root, opts):
    """Print the floor tier, the reviewers it needs, and why. Paths come from --paths, a plan task, or git."""
    phase, default = project_settings(root)
    added, lines, tasks = "", None, 1
    if "--task" in opts:
        found = [(p, t) for p in plans(root) for t in p["tasks"] if t["id"] == opts["--task"]
                 and ("--plan" not in opts or p["path"] == (root / opts["--plan"]).resolve())]
        if len(found) != 1:
            print(f"task {opts['--task']}: found in {len(found)} plans; name one with --plan")
            return 2
        plan, task = found[0]
        paths, tasks = task["files"], len(plan["tasks"])
    elif "--paths" in opts:
        paths = split_list(opts["--paths"])
    else:
        diff = changed_files(root, opts.get("--base"))
        if diff is None:
            print("not a git repository: pass --paths a,b or --task <id>")
            return 2
        paths, added, lines = diff
    tier, why = triage(paths, added, lines, phase, opts.get("--mode"), tasks, default)
    print(f"Tier: {tier}\nReviewers: {REVIEWERS[tier]}\nFiles: {len(paths)}" + (f", changed lines: {lines}" if lines is not None else ""))
    print("Why:\n" + "\n".join(f"- {w}" for w in why) if why else "Why:\n- docs, tests, copy or styles only, and small")
    return 0


# ---------- commands ----------

def cmd_evidence(root, require=False):
    if not (root / ".averforge").exists():
        print("no .averforge/ folder: nothing to check" + (" (failing because --require)" if require else ""))
        return 1 if require else 0
    errors, warnings = evidence_problems(root)
    errors += [f"{plan}: {msg}" for plan, msg in plan_problems(root)]
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"FAIL  {e}")
    n = len(summaries(root))
    print(f"\n{'evidence gate failed' if errors else 'evidence gate passed'}: {n} task summar{'y' if n == 1 else 'ies'}, "
          f"{len(errors)} problem(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


def cmd_plan_check(root):
    problems = plan_problems(root)
    for plan, msg in problems:
        print(f"FAIL  {plan}: {msg}")
    print(f"{len(plans(root))} plan(s), {len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_status(root):
    evid = {(s["plan"], s["task"]): s for s in summaries(root)}
    all_plans = plans(root)
    if not all_plans:
        print("no plans in .averforge/plans/")
        return 0
    for p in all_plans:
        rel = p["path"].relative_to(root).as_posix()
        counts = Counter(t["status"] for t in p["tasks"])
        print(f"{rel}: " + ", ".join(f"{counts[s]} {s}" for s in STATUSES if counts[s]))
        for t in p["tasks"]:
            if t["status"] != "done":
                s = evid.get((rel, t["id"]))
                where = s["path"].relative_to(root).as_posix() if s else "no evidence yet"
                print(f"  {t['id']:<6} {t['status']:<8} {t['owner']:<18} {t['task'][:60]}  [{where}]")
    return 0


def cmd_report(root):
    found = summaries(root)
    if not found:
        print("no evidence summaries yet")
        return 0
    by_owner = defaultdict(list)
    for s in found:
        by_owner[s["owner"] or "unknown"].append(s)
    print(f"{'Role':<20}{'Tasks':>6}{'First-pass':>12}{'Avg fix rounds':>16}")
    for owner, items in sorted(by_owner.items()):
        first = sum(1 for s in items if s["fix_rounds"] == 0 and s["code_review"] in {"pass", "pass with notes"})
        rounds = [s["fix_rounds"] for s in items if s["fix_rounds"] is not None]
        avg = f"{sum(rounds) / len(rounds):.1f}" if rounds else "-"
        print(f"{owner:<20}{len(items):>6}{first / len(items):>11.0%}{avg:>16}")
    tags = Counter(t for s in found for t in s["tags"])
    if tags:
        print("\nReview findings: " + ", ".join(f"{t} {n}" for t, n in tags.most_common()))
    recurring = [t for t, n in tags.items() if n >= RECURRING]
    proposals = sorted((root / ".averforge" / "proposals").glob("*.md"))
    covered = {t for p in proposals for t in re.findall(r"(?mi)^Finding tag:\s*(\S+)", read(p))}
    for t in recurring:
        if t not in covered:
            print(f"PROPOSE  '{t}' found {tags[t]} times with no proposal: write one in .averforge/proposals/")
    for p in proposals:
        status = (re.search(r"(?mi)^Status:\s*(\S+)", read(p)) or [None, "?"])[1]
        print(f"proposal {p.name}: {status}")
    uncovered = [m for _, m in plan_problems(root) if "not covered" in m]
    for m in uncovered:
        print(f"GAP      {m}")
    return 0


# ---------- doctor ----------

# The sections of templates/state.md (kit.py check keeps the two in step). New versions only ever add sections.
STATE_SECTIONS = ("Handoff", "Product", "Active triggers", "Phase", "Stack", "Check commands", "Run", "Waivers",
                  "Recent decisions", "Next actions", "Lessons")
INSTRUCTION_GLOBS = ["CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".github/copilot-instructions.md",
                     ".github/instructions/*.md", ".cursor/rules/*.md*", ".claude/rules/*.md", ".agents/rules/*.md"]
DOC_EXTS = {"md", "mdc", "py", "ts", "tsx", "js", "jsx", "mjs", "cjs", "json", "yaml", "yml", "toml", "sql", "sh",
            "go", "rs", "java", "kt", "rb", "php", "cs", "css", "scss", "html", "lock", "cfg", "ini", "txt", "prisma"}
PATH_REF = re.compile(r"`([A-Za-z0-9_.@-]*[/.][A-Za-z0-9_./@-]*)`")


def doctor(project, quiet=False):
    """Report stale paths and other problems in a project's agent instruction files.

    Agents tend to follow a stale instruction file over the code, and nothing fails when a file goes stale,
    so this checks that every backticked path in those files still exists. Returns [(file, path, reason)].
    """
    root = Path(project).resolve()
    files = sorted({f for g in INSTRUCTION_GLOBS for f in root.glob(g) if f.is_file()})
    files += sorted(f for f in root.rglob("AGENTS.md") if f.is_file() and f not in files
                    and not {".git", "node_modules"} & set(f.parts))
    problems, notes = [], []
    for f in files:
        rel = f.relative_to(root).as_posix()
        text = read(f)
        for ref in sorted(set(PATH_REF.findall(text))):
            ext = ref.rsplit(".", 1)[-1].lower() if "." in ref else ""
            if ("/" not in ref and ext not in DOC_EXTS) or ref.startswith(("http", "//", "~", "$", "@")) \
                    or any(ch in ref for ch in "*<>{}") or re.fullmatch(r"v?\d+(\.\d+)+", ref):
                continue  # not a project path: a URL, glob, placeholder, version number or plain word
            if not ((root / ref.lstrip("./")).exists() or (f.parent / ref).exists()):
                problems.append((rel, ref, "path does not exist"))
        lines = text.count("\n") + 1
        if lines > 200:
            notes.append(f"{rel}: {lines} lines. Long instruction files cost tokens on every request; keep under 200.")
    state = root / ".averforge" / "state.md"
    if state.exists():
        have = set(re.findall(r"(?m)^##[ 	]+(.+?)\s*$", read(state)))
        missing = [s for s in STATE_SECTIONS if s not in have]
        if missing:
            notes.append(f".averforge/state.md has no {', '.join('## ' + s for s in missing)} section(s), which this "
                         "version of averforge uses. Add them from the skill's templates/state.md; nothing else changes.")
    names = {f.name for f in files if f.parent == root}
    if {"CLAUDE.md", "AGENTS.md"} <= names and "@AGENTS.md" not in read(root / "CLAUDE.md"):
        notes.append("CLAUDE.md and AGENTS.md both exist and CLAUDE.md doesn't import AGENTS.md. "
                     "Keep one source of truth: put the rules in AGENTS.md and make CLAUDE.md say @AGENTS.md.")
    if not quiet:
        print(f"checked {len(files)} instruction file(s) in {root}")
        for rel, ref, why in problems:
            print(f"STALE   {rel}: `{ref}` ({why})")
        for n in notes:
            print(f"NOTE    {n}")
        if not problems and not notes:
            print("ok: no stale paths found")
    return problems


def main(argv):
    if not argv or argv[0] not in {"evidence", "verify", "plan-check", "status", "report", "doctor", "triage"}:
        print(__doc__)
        return 2
    valued = {"--paths", "--task", "--plan", "--base", "--mode"}
    opts = {a: argv[i + 1] for i, a in enumerate(argv[:-1]) if a in valued}
    cmd = argv[0]
    rest = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] not in valued]
    root = Path(rest[0] if rest else ".").resolve()
    if not root.is_dir():
        print(f"not a folder: {root}")
        return 2
    if cmd == "evidence":
        return cmd_evidence(root, require="--require" in argv)
    if cmd == "verify":
        return cmd_verify(root)
    if cmd == "plan-check":
        return cmd_plan_check(root)
    if cmd == "status":
        return cmd_status(root)
    if cmd == "report":
        return cmd_report(root)
    if cmd == "triage":
        return cmd_triage(root, opts)
    return 1 if doctor(root) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
