<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img alt="Averforge: idea to production, proven." src="assets/banner-light.svg" width="100%">
  </picture>
</h1>

The AI engineering kit that plans, builds, reviews and ships your software, and proves every step. Install it in your AI coding tool and give it an idea, a feature or a bug: it plans the work, hands it to specialist roles, designs every screen to one visual direction you approve, sends every change to a reviewer that can't edit the code, stops for your approval before risky steps, and records evidence that each check really passed.

*aver* (verb): to declare true, to prove. *Averforge* forges software and proves it works.


## The Averforge Blueprint

Averforge works from this blueprint: an end-to-end checklist and reference for building and running a production web application, from a single-tenant app to a multi-tenant SaaS product. Items about tenants apply only when the app is multi-tenant. It covers the work from the first product questions to long-term ownership: architecture, multi-tenancy, security, testing, delivery, infrastructure, reliability, compliance, cost and operations.

It is written to be vendor-neutral. Nothing assumes a particular language, framework, cloud provider or database, and real products appear only as examples.

## What's inside

| File | What it is |
|---|---|
| [averforge-blueprint.md](averforge-blueprint.md) | The main document |
| [averforge-checklist.xlsx](averforge-checklist.xlsx) | The same checklist as a tracker, with owner and status columns and progress per phase |
| [references.md](references.md) | Numbered references cited in the blueprint |
| [review-schedule.md](review-schedule.md) | Facts that date quickly, and how often to re-check them |
| [diagrams/](diagrams/) | The phase and gate diagram (draw.io and Mermaid) |
| [skills/](skills/) | Eleven Agent Skills: `averforge`, the entry point, plus ten knowledge skills. They work in any tool that reads `SKILL.md` |
| [claude/](claude/) | The nine specialist agents and the hook settings used by the Claude Code plugin. Kept apart because other tools would misread them |
| [hooks/](hooks/) | `risk_gate.py`, the safety hook shared by every supported tool, plus the plugin hook settings for Codex and Cursor |
| [guardrails/](guardrails/) | Ready-made safety settings for Claude Code, Codex, Copilot, Cursor, Antigravity and Gemini CLI |
| Plugin manifests | One per tool, all with the same name and version: [.claude-plugin/](.claude-plugin/), [.codex-plugin/](.codex-plugin/), [.cursor-plugin/](.cursor-plugin/), [.antigravity-plugin/](.antigravity-plugin/), [.devin-plugin/](.devin-plugin/), [plugin.json](plugin.json) (open Agent Plugins format), [gemini-extension.json](gemini-extension.json), [.agents/plugins/](.agents/plugins/) and [com.github.copilot/](com.github.copilot/) |
| [assets/](assets/) | The Averforge brand: the plugin icon every tool shows, wordmark, lockups, README banners, social images, favicon set and interface icons. Guide and generator in [assets/brand/](assets/brand/) |
| [scripts/kit.py](scripts/kit.py) | Generates and checks the skills, and installs the guardrails and the project checker |
| [scripts/averforge_check.py](scripts/averforge_check.py) | The project checker: evidence gate, plan check, task board, report and instruction-file doctor |
| [tests/](tests/) | Unit tests for every script, run in CI on Linux, Windows and macOS |
| [evals/](evals/) | Eleven eval cases that measure whether the skills change what an agent does, plus `bench.py` for mean, spread and cost |
| [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), [SECURITY.md](SECURITY.md), [LICENSE](LICENSE) | Credits, how to report a vulnerability, and the MIT licence |

## How the blueprint is organised

1. **Master checklist.** 241 items across 25 engineering areas. Each item is tagged mandatory, situational or optional, MVP or enterprise, and by phase.
2. **Area-by-area detail.** For each area: what to consider, why it matters, what to implement, good practice, common mistakes, typical tools, and what to have done before moving on.
3. **Implementation sequence.** Seven phases from discovery to operating at scale, each ending in a gate.
4. **Key architecture decisions,** with a recommended default and when to deviate.
5. **Production risks that are easy to miss.**
6. **Pre-launch readiness checklist.**
7. **Post-launch operations,** from daily to yearly.
8. **Definition of Done,** for a single change and for the whole product.

## Where to start

- **Starting a new product:** read sections 3 and 4 first, then work through the checklist phase by phase.
- **Preparing to launch:** go straight to section 6.
- **Already in production:** use sections 5 and 7 to find gaps.

## Use it with your AI coding tool

The `skills/` folder turns the blueprint into a working team. The skills follow the open [Agent Skills](https://agentskills.io/specification) format, so they work in Claude Code, Codex, Antigravity, GitHub Copilot, Cursor, OpenCode, Windsurf, Amp, Goose, Factory, Cline, Kiro and other tools that read `SKILL.md`.

- **One entry point, `averforge`.** It plans the work against the checklist, hands each task to a specialist role, sends every change to an independent reviewer, and stops to ask you before anything risky.
- **Seven builder roles:**

  | Role | Area |
  |---|---|
  | product-analyst | requirements, NFRs, regulatory screen |
  | architect | ADRs, design, threat model |
  | backend-engineer | server code, data, tenancy |
  | frontend-engineer | UI, accessibility, performance |
  | qa-engineer | test suites |
  | devops-engineer | CI/CD, infrastructure, deploy config |
  | sre-engineer | observability, reliability, launch |

- **Two read-only reviewers:** code-reviewer and security-reviewer.
- **Ten knowledge skills** (`averforge-design`, `averforge-backend`, `averforge-security` and so on) that the roles read. Install all eleven skills together: `averforge` links to the others.

### Install

Pin a release tag rather than tracking `main`.

Each tool installs Averforge as a plugin where it has a plugin system, so you get the logo, the name and, where the tool allows it, the safety hook. Everywhere else the skills install on their own.

| Tool | Install | Logo shown | Safety hook included |
|---|---|---|---|
| Claude Code | `/plugin marketplace add gujurialekha/averforge`, then `/plugin install averforge@averforge` | Yes | Yes, asks first. Also installs the nine agents |
| Codex | `codex plugin marketplace add gujurialekha/averforge@v1.0.0`, then `/plugins` and install Averforge | Yes | Yes, blocks |
| Antigravity | `agy plugin install https://github.com/gujurialekha/averforge` | Yes | Add it with `kit.py guard antigravity` |
| Cursor | Add the repository as a plugin (Teams: Import from Repo), or copy it to `~/.cursor/plugins/local/` | Yes | Yes, blocks |
| GitHub Copilot CLI | `copilot plugin marketplace add gujurialekha/averforge#v1.0.0`, then `copilot plugin install averforge@averforge` | No (Copilot has no plugin icons) | Yes, asks first |
| VS Code (Copilot) | Add `gujurialekha/averforge#v1.0.0` to the `chat.plugins.marketplaces` setting, then install Averforge | No | Yes, asks first |
| Devin / Windsurf | `devin plugins install gujurialekha/averforge` | Yes | Add it with `kit.py guard` |
| Factory | `droid plugin marketplace add https://github.com/gujurialekha/averforge#v1.0.0`, then `droid plugin install averforge@averforge` | No | Yes, asks first |
| Gemini CLI | `gemini extensions install https://github.com/gujurialekha/averforge --ref v1.0.0` | No | Add it with `kit.py guard gemini` |
| Goose | `goose plugin install https://github.com/gujurialekha/averforge` | No | Add it with `kit.py guard` |
| Kiro | Powers panel, then Import power from GitHub | No | Not available |
| OpenCode, Amp, Cline and any other tool that reads `SKILL.md` | `npx skills add gujurialekha/averforge@v1.0.0 --skill '*'` (add `-a <tool>` to choose the tool), or `gh skill install gujurialekha/averforge --pin v1.0.0` | No (skills have no icons) | Add it with `kit.py guard` where the tool has hooks |

`npx skills` sends anonymous usage data. Set `DISABLE_TELEMETRY=1` to turn it off.

### What has been verified (1.0.0)

Some tools were tested directly; others are built from their official documentation but not yet installed and tested. If you try Averforge in a tool marked "built from docs", please open a [host report](https://github.com/gujurialekha/averforge/issues/new?template=host-report.md) with what worked and what didn't.

| Tool | Status | How it was checked |
|---|---|---|
| Claude Code | **Verified** | `claude plugin validate` (directory profile) passes; the plugin loads in `claude plugin eval` runs. Live check on 2026-12-02 (Claude Code 2.1.317, Windows): with the plugin loaded, the hook let `echo` run and stopped `terraform apply` and a write to `.env`; the captured payloads are fixtures in `tests/fixtures/payloads/claude/` |
| Safety hook, all six tools | **Verified** (script) | A unit test installs each tool's guardrails and runs its hook command as written, through `sh`, with a risky and a safe call; run on Windows (Git Bash) and Linux. Recorded payload fixtures for Claude Code (live), Codex, Gemini CLI and Antigravity (from their docs, read 2026-12-02) |
| Read-only reviewers | Claude Code: **verified** (tool allowlist). Cursor: built from docs (`readonly: true`, installed by `kit.py guard cursor`). Codex: not possible | Codex sets its sandbox per session, not per agent, so a Codex reviewer is limited only by its instructions |
| Antigravity | Built from docs | Manifest checked against Antigravity's published schema. Hook payload and tool names (`run_command`, `write_file`, `edit_file`, `call_mcp_tool`) from its hooks documentation, read 2026-12-02; not installed |
| Kiro, Goose, Copilot (open Agent Plugins format) | Built from docs | `plugin.json` checked against the published Agent Plugins 1.0 schema |
| Codex, Cursor, Copilot CLI and VS Code, Devin/Windsurf, Factory, Gemini CLI | Built from docs | Manifests follow each tool's documentation; not installed |
| Skills in any `SKILL.md` tool | Format verified | Every skill passes the Agent Skills spec rules in `kit.py check` (names, descriptions, fields) |
| Eval benchmark | **Verified** (script) on the eval results saved during development: 0.76 +/- 0.29 mean score over 12 scored runs, 8 refused runs left out | The Linux eval workflow is built but not yet run: it needs the `ANTHROPIC_API_KEY` secret |
| CI evidence gate | **Verified** (script) | Runs standalone after `kit.py guard`; unit-tested. `verify` re-runs the recorded check commands, so a made-up exit code fails |

The safety hook asks before risky commands, including inline interpreter code that starts programs, `xargs`/`busybox` wrappers, aliases, commands named by a variable, deploy or release scripts, adding a new package (restoring from a lockfile passes), and reads of `.env` and key files (through the shell or the Read tool), in Bash and in Claude Code's PowerShell tool. It also checks MCP tool calls: it asks when one runs code, opens a URL that is neither local nor listed under `## Run` in `.averforge/state.md`, sends destructive SQL, or sends something that looks like a credential. While a task is active it also asks before edits outside that task's files. It is a safety net, not a boundary. It still misses a risky command inside a script with a neutral name (`./ship.sh`), code piped into an interpreter, files written through the shell (`sed -i`, `echo >`), and deliberately obfuscated commands. Turn on your tool's OS sandbox: that is the real boundary.

To start a new product from this repository instead, click **Use this template** on GitHub or clone it, then install from the local folder: `/plugin marketplace add ./` in Claude Code, or `npx skills add ./ --skill '*'` elsewhere. You can delete the blueprint files from the root afterwards, but keep `skills/`, `claude/`, `hooks/`, `assets/`, `guardrails/`, `scripts/` and the plugin manifests.

Install in only one way per project. Two installs load the skills twice.

### Run it

| Tool | Example |
|---|---|
| Claude Code | `/averforge a booking tool for small clinics, with team accounts and monthly plans`. If another command already uses `/averforge`, type `/averforge:averforge` |
| Codex | `$averforge a booking tool for small clinics, with team accounts and monthly plans` |
| Copilot, Cursor, Antigravity and others | `/averforge a booking tool …`, or ask: "Use the averforge skill to …" |

| After the skill name | What it does |
|---|---|
| `<idea>` | Start a new product: discovery, decisions, a walking skeleton |
| `<feature or bug>` | Plan, build, verify and review a change |
| `refactor <what>` | Change code without changing behaviour: tests pin today's behaviour first, existing tests stay as they are, small steps. Also for upgrades, one major version at a time |
| `status` | Show the phase, checklist progress and next steps |
| `assess` | Map an existing codebase to the checklist before changing anything |
| `launch` | Work through the pre-launch checklist |
| `finish` | Close out a branch: run the checks, list what changed, write a pull-request description from the evidence and offer a commit. Never pushes |

The skill creates `.averforge/`, which holds the project state, the checklist, plans and evidence. `## Handoff` in `.averforge/state.md` tells the next session where things stand, so you can start each task in a fresh session. Raw logs and screenshots stay out of git (`.averforge/.gitignore`); the summaries are committed. Your application code lives alongside it. Every task leaves `.averforge/evidence/<task>/summary.md`: the acceptance criteria it covers, each check with its exit code, and the reviewers' verdicts. A person or a CI check can read it at a glance.

In Claude Code the roles run as the plugin's agents. In other tools, `averforge` runs them from the role files in `skills/averforge/references/roles/`. It uses subagents where your tool has them; otherwise it plays each role in turn and runs every review in a fresh context.

### Add the guardrails

Run this from a clone of this repository:

```
python scripts/kit.py guard <tool> <path-to-your-project>
```

`<tool>` is one of `claude`, `codex`, `copilot`, `cursor`, `antigravity` or `gemini`, or `ci-github` / `ci-gitlab` for the CI evidence gate. The command copies the safety hook to `.averforge-guard/risk_gate.py` and the project checker to `.averforge-guard/averforge_check.py`, and adds the tool's settings files. It never overwrites a file: it lists any that already exist so you can merge them by hand. Review what it added before you commit it.

| Tool | Files added | When the agent tries something risky |
|---|---|---|
| Claude Code | `.claude/settings.json`: blocks reading credentials, asks before push, cloud CLIs and Kubernetes, runs the hook | You're asked |
| Codex | `.codex/hooks.json`; `.codex/rules/averforge.rules` (asks before push, apply, deploy and publish); `.codex/config.toml` (workspace-write sandbox, network off, asks before leaving the sandbox) | The hook blocks it. Codex can't ask from a hook, so run the command yourself if you meant it |
| GitHub Copilot | `.github/hooks/averforge-guard.json` | You're asked (blocked in the cloud agent and autopilot) |
| Cursor | `.cursor/hooks.json`, set to fail closed; `.cursor/agents/` with the two reviewers set to `readonly: true` | Blocked |
| Antigravity | `.agents/hooks.json` | You're asked |
| Gemini CLI | `.gemini/settings.json` | Blocked |
| OpenCode | Nothing: OpenCode has no command hooks. Add `permissions` rules to `opencode.json` instead ([docs](https://opencode.ai/docs/permissions/)) | |

Check it once after installing: ask the agent to run `terraform apply` and confirm the guard stops it. Only Claude Code has been tested live. The Codex, Gemini CLI and Antigravity hook payloads come from their documentation (read 2026-12-02) and are covered by fixtures in `tests/fixtures/payloads/`, but not yet tested in those tools. If the guard can't read a command, it asks or blocks rather than letting the command through.

**Why Python?** The guard is one small standard-library Python script, so the same file works in every tool. The skills themselves need nothing. Hooks try `python3` first and fall back to `python`, which also gets round the Windows Store `python3` shortcut. The hook commands use POSIX shell syntax. Claude Code runs hooks through Git Bash on Windows, and Copilot gets a PowerShell entry. For other tools on Windows, if hooks don't run through a POSIX shell, change the command to `python .averforge-guard/risk_gate.py --target <tool>`.

### Track progress, enforce evidence and improve

Every plan in `.averforge/plans/` holds a **task board**: each task's owner, the files it may change, the acceptance criteria it covers, its parallel group and its status. Every finished task leaves an **evidence summary** in `.averforge/evidence/<task>/summary.md`: each check with its exit code and pass count, the review verdicts, fix rounds and the review findings raised. Both use versioned formats ([formats.md](skills/averforge/references/formats.md)), so plain scripts can check them without spending tokens.

Install the checker in a project with `python scripts/kit.py guard <tool> <project>` (any target installs it to `.averforge-guard/averforge_check.py`), then:

| Command | What it does |
|---|---|
| `python .averforge-guard/averforge_check.py status .` | Shows the task board: what's running, in review, in a fix round, done or blocked |
| `python .averforge-guard/averforge_check.py triage .` | Gives the lowest review tier a change may run at (Lite, Standard or Enterprise), the reviewers that tier needs, and the rule behind each raise. Reads the working tree's diff, or `--paths a,b`, or a plan task with `--task T1` |
| `python .averforge-guard/averforge_check.py plan-check .` | Fails if parallel tasks share a file, a PRD criterion has no task, or a task's Tier is below its triage floor |
| `python .averforge-guard/averforge_check.py evidence .` | **The evidence gate.** Fails on a failed check, a failed review, a task marked done without evidence, or an Enterprise task without a security review |
| `python .averforge-guard/averforge_check.py report .` | Shows first-pass review rate and fix rounds per role, recurring review findings, and criteria nobody covered |
| `python .averforge-guard/averforge_check.py doctor .` | Lists paths in CLAUDE.md, AGENTS.md, GEMINI.md, Copilot and Cursor rules that no longer exist, and warns when CLAUDE.md and AGENTS.md drift apart. Agents tend to follow a stale instruction file over the code. Also notes `.averforge/state.md` sections that a newer version uses and the project lacks |

**Make the gate block merges:** run `python scripts/kit.py guard ci-github <project>` (or `ci-gitlab`). It adds a read-only CI job that runs `doctor`, `plan-check` and `evidence` on every pull request. Then make the `averforge` job a required check.

**How the kit improves itself, with you in charge:** when the same review finding shows up in three or more tasks, `report` flags it and the `averforge` skill writes a proposal in `.averforge/proposals/`: which skill, role or brief to change, the exact wording, and the evidence. It never edits its own instructions; that's a known way to poison an agent's memory. You accept or reject the proposal, and the evals must not get worse with it.

**Parallel work:** builders that run at the same time each work in their own git worktree. Their changes come back one at a time, with the checks run after each, and no commits.

### What it does on its own, and what it asks first

It works freely on:
- reading code;
- writing code and tests in the paths each task allows;
- running local builds and tests.

It stops and asks before:
- pushing or merging;
- production releases, which go through your CI pipeline, never from your machine;
- database migrations outside your machine;
- deleting data;
- paid resources;
- secrets and DNS.

Roles never commit. The build skill offers to commit at the end.

Safety works in layers. None of them is a sandbox on its own.

1. **Role limits.**
   - In Claude Code, every agent has an explicit tool list and none can start other agents. Reviewers are read-only and have no web access.
   - In other tools, each role file states its limits. Reviewers get read-only tools where the tool supports it (Copilot, Cursor). Codex has no per-agent tool limits, so there the role text is the only limit.
2. **The risk gate** (`hooks/risk_gate.py`). It runs automatically with the Claude Code plugin, and through the guardrails elsewhere. It stops:
   - risky shell commands: push, apply, deploy, publish, recursive deletes outside build folders, `curl | sh`, inline shell scripts, `ssh`;
   - edits to `.git/`, `.claude/`, `.husky/`, `.env` files, settings files, `.averforge-guard/` and every tool's hook settings, so an agent can't switch the guard off;
   - reading `.env` files;
   - adding a new package, because its install scripts run at once (restoring from a lockfile passes);
   - MCP tool calls that run code, open a URL that is neither local nor listed under `## Run`, send destructive SQL, or send something that looks like a credential;
   - a role committing or editing `.averforge/`, and a reviewer reading the builder's plan.

   It can't see inside scripts: `npm run deploy` hides what the script does.
3. **Your tool's own sandbox and permissions.** The guardrails turn on sensible defaults where the tool allows it.
4. **Your CI pipeline.** It is the only path to production. The kit never releases from your machine.

Before installing any plugin or skill, this one included, read its `skills/`, `claude/` and `hooks/` folders. See [SECURITY.md](SECURITY.md) to report a problem.

In Claude Code, builders run on Sonnet and reviewers on Opus, with at most four agents in parallel. Other tools use their own models. A large feature can still use a lot of tokens. Run `averforge status` to see where you are before starting big work.

### Maintaining the kit

The skill reference files and role files are generated from `averforge-blueprint.md` and `claude/agents/`:
- **After editing the blueprint or an agent,** run `python scripts/kit.py build`.
- **When releasing,** bump `version` in `.claude-plugin/plugin.json` and in every other manifest. `kit.py check` fails if they differ.
- **To validate everything,** run `python scripts/kit.py check`. It checks the skills against the Agent Skills spec, the agents, the guard's self-test, the guardrails, the manifests and the eval structure. CI runs it on Linux and Windows for every pull request.
- **To test the scripts,** run `python -m unittest discover -s tests`. CI runs the unit tests, `kit.py check` and the hook self-test on Linux, Windows and macOS.
- **Record each release** in [CHANGELOG.md](CHANGELOG.md).
- **To measure the skills,** run the evals: see [evals/README.md](evals/README.md). They use real models and cost money, so they run by hand before a release, not in CI.

The kit's credits are in [NOTICE.md](NOTICE.md).

## Keeping it current

The content reflects November 2026. Standards, regulations and product versions change, so check [review-schedule.md](review-schedule.md) before relying on a date or version.

## Disclaimer

This is engineering guidance, not legal advice. Check regulatory obligations with a qualified adviser for your jurisdiction and use case.
