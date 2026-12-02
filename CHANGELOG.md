# Changelog

All notable changes to Averforge. Versions follow [Semantic Versioning](https://semver.org/). Every plugin manifest carries the same version; `scripts/kit.py check` fails if they differ.

## Unreleased (planned 1.3.0)

### Smaller, cheaper runs
- **The coordinator's instructions are about a third smaller:** `SKILL.md` went from 23,118 to under 16,000 bytes and 157 lines. Mode details moved to `references/modes.md`, plan rules and parallel builders to `references/planning.md`, and handoff, lessons, proposals and evidence hygiene to `references/memory.md`. `budgets.md` no longer has to be read before every plan.
- **Code discipline lives in each builder role,** copied by `kit.py build` from one file (`references/code-discipline.md`), so the coordinator no longer pastes it into every brief. The never-do list lives in the roles and rule 1 only.
- **Fix rounds re-review only the fix:** a new re-review brief gives the reviewer the fix diff and its earlier findings. An Enterprise task still ends with one full review.
- **`## Handoff` in `state.md`:** eight lines, overwritten at the end of every session and read first by the next one.

### Workflow
- **`refactor` mode** for behaviour-preserving work, upgrades and dead-code removal: characterisation tests first, existing tests unchanged, small steps, one major version at a time.
- **Change requests** after a plan is approved: update the PRD, reopen affected tasks, re-run `plan-check`, and re-approve if the scope grew.
- **Blocked tasks** end with a list of the files they changed since Base, and an offer to keep, stash or restore exactly those.
- **Test integrity:** review rubric check 8 now blocks deleting, skipping or loosening an existing test unless the brief allows it.
- **Version-first library docs:** builders check the installed version (lockfile, then the package's own docs) before using a library feature, and briefs name the versions.
- **`## Run` in `state.md`:** the start command and the local and staging URLs. End-to-end tests start the app through Playwright's `webServer`; browser tools open only local URLs and the ones listed there.
- **Evidence hygiene:** raw output and screenshots go under `raw/` and `browser/`, which bootstrap's `.averforge/.gitignore` keeps out of git; secrets and personal data are removed before saving.

### Upgrading
- Add `## Handoff` (top) and `## Run` (after `## Check commands`) to `.averforge/state.md` from the template; `doctor` lists them until you do.
- Add `.averforge/.gitignore` with `evidence/*/raw/` and `evidence/*/browser/` if you don't want raw logs committed.
- Old plans and evidence stay valid.

## Unreleased (planned 1.2.0)

### Tiers
- **Every task runs at a review tier: Lite, Standard or Enterprise.** `averforge_check.py triage` gives the lowest tier a change may use, from its files, the added lines, its size, the plan and the phase, and names the rule behind each raise. Tiers are raised, never lowered.
  - Lite (docs, tests, copy, styles; three files or fewer) is reviewed by `code-reviewer` at the standard model tier with a new diff-only brief.
  - Standard (application code) is reviewed by `code-reviewer` at the strong tier.
  - Enterprise (security-sensitive paths or lines, schema, infrastructure, CI, deploy, dependencies, phase P4 or later) adds `security-reviewer`, and always needs plan approval.
- Plans may carry a **Tier** column. `plan-check` fails a tier below the triage floor, and `evidence` fails an Enterprise task without a security review.
- The checks run once per task in Step 5; `verify` re-runs them at `finish`.

### Baseline per task
- The active-task marker records `Base:` (a `git stash create` snapshot) and `Dirty:` (files already changed). The task's diff is measured against Base, so your own uncommitted work never reaches the evidence or the reviewer. If a dirty file is one the task will change, the coordinator asks you to commit or stash it first.

### Upgrading
- New `.averforge/state.md` line, optional: `- Default tier: lite` under `## Phase`. With no line, the tier is lite, which lets triage decide. Set it to `standard` to review every change at the strong tier, as 1.0 did.
- Plans without a Tier column stay valid.
- `doctor` now names any `state.md` sections that a newer version uses and your project lacks. Every template change is additive.

## Unreleased (planned 1.1.0)

### Safety hook
- **Asks before adding a new package.** `npm install <name>`, `pnpm`/`yarn`/`bun add`, `pip install <name>`, `uv add`, `cargo add`, `go get`, `gem install`, `composer require` and similar now ask (or block where the tool can't ask), because install scripts run at once and a mistyped or invented name is someone else's code. Restoring from a lockfile (`npm ci`, `npm install`, `pip install -r`, `uv sync`) still passes. Builders may add only packages their brief names.
- **Checks MCP tool calls.** The Claude Code and Codex hooks now also match `mcp__.*`, and Gemini CLI `mcp_.*`. The hook asks when an MCP tool runs code, opens a URL that is neither local nor listed under `## Run` in `.averforge/state.md`, sends destructive SQL, or sends something that looks like a credential.
- **Fails closed on tools it doesn't know.** A tool whose name says it runs or writes something is checked as a shell or edit call when its input can be read, and asks when it can't.
- **Antigravity's current tool names.** `edit_file` and `write_file` (with `Path`), `read_file` and `call_mcp_tool` are now recognised. Before, an `edit_file` call on a protected file passed unchecked.
- Payload fixtures for Claude Code (captured live), Codex, Gemini CLI and Antigravity (from their documentation) in `tests/fixtures/payloads/`.

### Kit
- Size caps are measured in bytes (24,000 for a `SKILL.md`, Antigravity's preload limit; 10,000 for a reference).
- Rule 5 and bug mode no longer contradict each other: review fix rounds (at most two) and a builder's own fix attempts (stop after three) are named as separate limits.

### Evals
- Six efficiency cases on `shopkit`, a 150-file fixture repository in two languages (`evals/_fixtures/shopkit/`), and eleven topic cases (architecture, API, database, function design, project organisation) that record the 2.0 baseline.
- `bench.py --arm <label>` names the plugin arm after the variant measured; tool calls and token counts are averaged when the result file has them.

### Upgrading
Nothing to do in your project. If you installed the guardrails with `kit.py guard`, run it again: it never overwrites your files, but it lists the ones that differ, so you can copy in the new hook matchers and `risk_gate.py`.

## 1.0.0

First release. **Averforge: idea to production, proven.** The AI engineering kit that plans, builds, reviews and ships your software, and proves every step.

### Build
- **One entry point, `/averforge`,** for an idea, a feature, a bug, or the modes `assess`, `status`, `launch`, `operate` and `finish`. It keeps project state in `.averforge/`, maps each request to checklist items and phases, plans the next slice, and delegates the work.
- **Nine specialist roles:** product analyst, architect, backend, frontend, QA, DevOps and SRE engineers, plus two blind reviewers. In Claude Code they run as plugin agents; elsewhere from role files.
- **Ten knowledge skills** built from the Averforge Blueprint: a 241-item web app and SaaS checklist across 25 areas, with phases, gates, decisions, risks and an operating cadence. Tenancy items apply only when the app is multi-tenant.
- **Parallel builders in separate git worktrees**, with changes applied back one at a time and checked after each.
- **Designed UI, not template UI.**
  - Before the first new screen, the plan's first UI task writes a design brief (`docs/design/brief.md`) and a tokens file. You approve the brief as a decision.
  - The brief covers audience and feel, references, one signature choice, type, colour roles, density, shape, icons, motion, data display, states and voice. An existing app's brief records its current look.
  - Screens use only the brief's tokens. The end-to-end tests capture each new or visually changed screen at 320, 768 and 1280 px, in every state it has.
  - The reviewer opens the screenshots and fails any screen that breaks the brief or shows a sign of a generic AI interface (rubric check 11).
  - Where no browser exists, you can waive the screenshots per task, and the review judges the code instead.
- **Brand assets.** An original mark: a check whose long stroke is a hammer handle, for proof and forge. Also a vector wordmark, lockups, README banners for dark and light themes, social images, a favicon set and an 18-icon interface sprite. A guide in `assets/brand/README.md` covers colours with contrast ratios, type, clear space and minimum sizes. A deterministic generator in `assets/brand/source/` rebuilds every file.
- **Code discipline:** reuse before writing, minimum code, no commented-out code, test first, fix bugs at the root.

### Prove
- **Evidence gate.** Each task leaves `.averforge/evidence/<task>/summary.md` with every check's command, exit code and pass count, plus the review verdicts. `averforge_check.py evidence` fails when a check or review failed, or a done task has no evidence.
- **`verify`** re-runs the recorded check commands, so evidence can't claim a pass the code doesn't give.
- **Plan check.** Fails when parallel tasks share a file, a PRD criterion has no task, or a plan cites a missing or retired ADR, an unknown checklist item or a superseded PRD.
- **CI templates** for GitHub Actions and GitLab run the evidence gate on every pull request.
- **Task board, report and improvement proposals.** Status per task, first-pass review rate per role, and proposals when a review finding recurs. A proposal is accepted only if the evals don't get worse.
- **Evals.** Eleven cases in `claude plugin eval` format, `evals/bench.py` for mean +/- spread, pass rate and cost per run with a `--baseline` rule, and a manual Linux workflow that runs them with the agent's shell sandboxed.

### Guard
- **Safety hook for six tools** (Claude Code, Codex, Copilot, Cursor, Gemini CLI, Antigravity). It asks before, or blocks, the following:
  - pushes, deploys, infrastructure changes and data deletion;
  - inline interpreter code that starts programs;
  - commands hidden behind wrappers, aliases or variables;
  - deploy and release scripts;
  - reads of `.env` and key files;
  - edits to protected config.

  It fails closed and covers Claude Code's Bash and PowerShell tools.
- **Per-task file freeze.** While `.averforge/active-task` is fresh, edits outside that task's files ask first.
- **Blind, read-only reviewers.** In Claude Code by tool allowlist, in Cursor with `readonly: true`; they never see the builder's reasoning.
- **Agents never commit, push or deploy.** `finish` writes a pull-request description from the evidence and hands the push to you.
- **Guardrail packs** installed with `kit.py guard <tool>`: hook settings, permission rules and sandbox settings per tool.

### Test guidance
- Browser QA with Playwright MCP: walk UI criteria in a real browser, prove them with a Playwright test, include an accessibility pass.
- Tenant-isolation test template: two seeded tenants and a route-and-method coverage guard, with pytest and Jest examples.

### Validation
- 52 unit tests, the hook self-test and `kit.py check` pass on Windows (Python 3.10) and Linux (Python 3.12); CI runs them on Linux, Windows and macOS.
- A unit test installs each tool's guardrails and runs its hook command as written, with a risky and a safe call.
- Claude Code is verified: the plugin loads and runs its agents. The other tools are built from their documentation; see the README's verified table.
