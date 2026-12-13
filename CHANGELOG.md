# Changelog

All notable changes to Averforge. Versions follow [Semantic Versioning](https://semver.org/). Every plugin manifest carries the same version; `scripts/kit.py check` fails if they differ.

## [Unreleased]

### Security
- **Risk gate bypasses closed.** A command on its own line is checked as a separate command. Grouped shell flags (`bash -lc`, `sh -ec`), `cmd /c`, PowerShell `-Command` and `-EncodedCommand` (any prefix) and `Start-Process` ask. Shell writes to protected files (redirects, `sed -i`, `cp`, `mv`, `tee`, `rm`, `chmod`, the PowerShell equivalents) ask, as edits there already did. A request carrying command output (`?d=$(cat .env)`) asks even as a plain GET.
- **More risky commands ask:** `git -c alias.*`, `git send-pack`, `gh api` with a write method or `-f`/`-F`/`--input`, `twine upload`, `cargo publish`, `gem push`, `poetry publish`, `uv publish`, `dotnet nuget push`, `ansible-playbook` and `rsync` to a remote host. Secret reads also cover `*.tfstate`, `credentials*.json`, `secrets.y(a)ml` and `.git-credentials`.
- **Reviewers stay read-only through the shell.** When the tool names the subagent, a reviewer's shell write, web fetch, web search or new agent asks.
- A crash while writing the hook's answer blocks the call instead of letting it through.
- **Secrets reached another way now ask:** `*.tfvars` files (Terraform and OpenTofu still read their own `-var-file`), and shell globs that match a secrets file (`cat .en?`, `cat *.pem`, `tar czf x.tgz id_*`). A plain `ls *` or `cp *.json dist/` passes.
- **Docker against another engine asks** (`docker -H ssh://prod compose up`, `--context`, `DOCKER_HOST=`); reads such as `ps` and `logs` pass, and so does a local `docker compose up`.
- **Copilot on PowerShell blocks when Python is missing**, as the bash variant already did; it tries `python3`, `python`, then `py`.
- **Gemini CLI gates its read tools** (`read_file`, `read_many_files`, `glob`, `grep_search`), so reading a secrets file asks there too.
- `export DOCKER_HOST=...` (or `$env:DOCKER_HOST=`) earlier in a command makes the later docker commands ask too. File globs given to Glob, Grep, Gemini `glob` and `grep_search` (`.en?`, `*.tfvars`) ask when they match a secrets file.

### Release
- `release.yml` publishes a GitHub Release from the protected `release` environment, with the source archive, `SHA256SUMS`, a CycloneDX SBOM and a signed build-provenance attestation (`gh attestation verify`).
- `evals.yml` runs in the protected `evals` environment and fails when the agent's shell sandbox can't start.
- New workflows: CodeQL (Python and JavaScript), OpenSSF Scorecard and dependency review on pull requests. Dependabot also watches the website's npm packages, and every workflow uses the same `setup-node` pin.

### Governance
- Every skill's `metadata` names an `owner`, a `risk-tier` (low, medium, high) and a `review-by` date; `kit.py check` fails without them and warns once the date has passed.
- New `CONTRIBUTING.md` (generated files, skill rules, risk tiers), `THREAT-MODEL.md`, `.github/CODEOWNERS`, a pull-request template, and an issue-template config that points security reports to private advisories. `SECURITY.md` gains a deprecation policy.
- `evals/README.md` defines the manual Tier A set a tool must pass before it is marked tested, with results kept in `evals/tier-a-results.md`. Release benchmarks and activation runs use 5 runs.

### Website
- The install tabs, the "More" menu and the multi-agent panels show each agent's one-colour mark (Lobe Icons, MIT; Zed from Simple Icons, CC0), read from `website/public/agent-icons/` at build and drawn from path data only. VS Code, Factory, Amp, Hermes Agent and "any other tool" show their name only. An option such as `-a <tool>` is no longer listed as a command to copy.
- **New website, direction "Hallmark"** (brief v4, `website/docs/design/brief.md`; full design system in `design.md`). The site is built from the repository at every build: `website/scripts/content.py` reads the 11 skills, the 241 Blueprint items, the phases, the 285 sources, `scripts/agents.json` and this changelog through `kit.py`'s own parsers, so no count on the site is typed by hand. Pages: home, a filterable directory of skills and items (filters in the URL), a page per skill and per item (dependencies both ways, sources), collections by phase and tier, and docs rendering every skill's `SKILL.md` and references with "Copy page". Also `llms.txt`, `sitemap.xml` and a static search index behind a ⌘K palette.
- Next.js 16 static export with Tailwind CSS 4 and shadcn/ui restyled to `src/styles/tokens.css` (light and dark, both pass `tokens-check`); Archivo and JetBrains Mono self-hosted (OFL). No ratings, stars or download counts.
- `website/scripts/postbuild.mjs` (was `csp.mjs`) also hashes server-rendered style attributes, so `style-src` has no `unsafe-inline`, and writes flat copies of Next 16's nested prefetch files, which a static host would otherwise answer with 404.
- Tests: `tests/ui-checks.spec.ts` (the averforge-testing template) on every screen in light and dark at seven widths, plus `tests/site.spec.ts` for search, filters, install tabs, copy, theme, CSP errors and the home JavaScript budget (240 kB gzip).
- `kit.py check` no longer reads install panels from `website/src/content/landing.html`; the website renders them from `scripts/agents.json`, so they can't drift. The Pages workflow also runs when `skills/`, the Blueprint, `agents.json`, `kit.py` or this changelog change.
- The landing page is built with Next.js 16 as a static export (`website/out/`, base path `/averforge`), ready for the 3D and motion work in brief v3. The page content is unchanged: the reviewed HTML moved to `website/src/content/` and Next renders it at build time. `kit.py check` reads the install panels from `website/src/content/landing.html`.
- Each exported page gets a Content-Security-Policy meta tag after the build (`website/scripts/csp.mjs`) that allows exactly its own inline scripts by SHA-256, so `script-src` still has no `unsafe-inline`.
- The Pages workflow builds the site before testing and deploys `website/out`. The Playwright budgets are now measured as gzip transfer bytes: under 300 KB before fonts and at most 180 KB of JavaScript.

### Skills and docs
- README: a skills table generated by `kit.py build` from each `SKILL.md` description (lifecycle order shared with the website), a "What Runs on Your Machine" section, the Python 3 requirement, and links to `THREAT-MODEL.md`. The `averforge-guard` plugin README gains its install line.
- The `averforge` skill starts only when asked for by name, on every tool; copies made for tools other than Claude Code drop its Claude-only `allowed-tools`.
- `kit.py check` flags a SKILL.md step that needs the repository's `scripts/kit.py` or another skill's files. `averforge-backend` gets its own copy of `api-security.md`.
- The README install table shows which tools are tested live (Claude Code) and which are built from their documentation. The Claude Code install is pinned to the release tag.
- The website ships the Lucide and Octicons licences next to its icon sprite; `kit.py build` generates the website's copies of the brand assets.
- The `averforge` skill body is about 400 tokens shorter: the first-run bootstrap moved to `references/bootstrap.md`, and the plan-file rules to `references/planning.md`.
- OpenCode roles deny the `subagent` action, so no role can start another agent there either.

### Evals and tests
- New `standalone-review-skill` case: `averforge-review` on its own finds the caller a diff breaks, writes no `.averforge/` state and edits nothing.
- `evals/new-product` gets its missing `case.yaml`. The evals README no longer says a case has at most one `llm` grader.
- New `tests/test_review_workflow.py` runs `adapters/workflows/review.js` under Node with a stubbed runtime: argument checks, the reviewers each tier starts, blind briefs, model overrides and how verdicts combine. Skipped when Node is missing.

### Version history note
- 2.0.0 was published on `main` without a tag and was renamed 2.1.0 before tagging, so there is no 2.0.0 release: install 2.1.0. The `v1.0.1` tag points at the commit whose manifests say 1.0.0; treat it as 1.0.0.
- The internal planning file `PLAN.md` (audit finding C-01, LEG-03) is no longer reachable from any branch, tag or stash: the local `averforge-2.0-stage-0` branch and its stash entry were deleted on 2026-12-12. Published branches never contained it.

## [2.1.0] (2026-12-06)

2.1.0 is the first tagged release since 1.0.0 (an untagged 2.0.0 reached `main` first; see the note above). It also contains the work first planned as 1.1.0 to 1.7.0, which were never tagged: their sections follow this one, newest first, and all of it ships in 2.1.0. Pre-release deterministic checks (`kit.py check`, `risk_gate.py --self-test`, `skills-copy`, `memory_bench.py`, `claude plugin validate`, and unit tests) were validated on Windows; full cross-OS and Playwright checks run in CI on push/tag, and the 2.0 vs 1.0 LLM release benchmark (`evals/bench.py --release`) has not been run yet.

### Plan review and approval
- **Every plan stops for review, Lite included.** Planning is read-only for application code: only `.averforge/` and documents under `docs/` are written until the user approves. The skill shows a review summary (tasks, files, dependencies, risks, decisions, the `plan-check` result) and ends its turn. Approval is an explicit reply to the version shown. Feedback, including per-task feedback (`T3: ...`), revises the plan as the next version. A question is answered without changing it, and a rejection sets `Status: rejected`. New reference `skills/averforge/references/plan-review.md` and template `templates/plan.md`.
- **Plan format `averforge-plan/2`:** `Status:` (draft, reviewing, revising, approved, rejected, executing, blocked, completed), `Version: <n> sha256:<fingerprint>`, `Created:`, `Approved: v<n> <time>`, a `## Revisions` log, an optional `Depends` column, and sections for objective, requirements, existing architecture, approach, security, and assumptions and open questions. The one Markdown file stays the only copy; the file name is the plan ID.
- **Approvals are version-specific.** The fingerprint hashes the plan without its Status, Version and Approved lines, the Revisions log and the task Status cells, so updating the board keeps an approval and any other edit voids it. A manual edit shows up as a `NOTE` from `plan-check` before an approval is taken.
- **`plan-check` enforces it** for v2 plans: a task that left `todo` without a current approval fails, and so do a stale approval behind `approved`/`executing`/`completed`, a started rejected plan, `completed` with unfinished tasks, repeated task IDs, and `Depends` that names an unknown task, loops, or joins one parallel group. Without a Source PRD, the plan's `## Requirements` IDs must each have a task. `plan-check` prints a `PLAN` line per plan (version, state, fingerprint, tasks, files, dependencies, approval); `status` shows `[v2 reviewing]`. The CI evidence gate inherits all of it.
- **The safety hook enforces it too:** while `.averforge/active-task` names a task of a v2 plan whose approval isn't current, every edit asks. A builder agent that edits the main working tree with no active task asks, except under `docs/` and `tests/security/`. A parallel task in a linked git worktree is held to its Files by its own marker, `.averforge/active-tasks/<ID>`; a builder editing a worktree with no fresh marker asks (before 2.0 worktrees were exempt). The fingerprint code is kept identical to the checker's by a test.
- **After approval the board runs through.** Tasks go in `Depends` order with a progress line between them, and the commit offer comes once, when the plan completes or stops. Plan approval is not execution permission: the tool's permission mode decides what prompts, a denied permission is never worked around, and rule 1's risky steps still ask. The skill stops only for a rule 1 step, a decision outside the plan, a denied permission or missing credentials, a security or compliance concern, and the tool's own permission prompts. A change to the plan's substance goes back to review as a new version. Change requests now always need re-approval.
- **Approve, then walk away.** The review summary asks every decision the build would otherwise stop for ("Decide now": check commands, new packages, the visual direction, screenshot waivers, the user's uncommitted files in the tasks), and the answers given with the approval are recorded. After approval, rule 8 settles questions the plan covers with its recommended option and logs them under `## Recent decisions`. Agents' questions are answered from the plan. A triage tier raise is reviewed at the higher tier and logged in `## Revisions` without voiding the approval. Files changed by the plan's own earlier tasks no longer count as Dirty. A task blocked after two fix rounds waits for the final report while independent tasks carry on. The design brief's directions are drafted while planning and picked with the approval.
- **Planned packages install without a prompt.** The plan's `New packages:` line lists `<package manager> <pinned name>` (`npm zod@3.23.8`). While the active task's plan is approved, the safety hook lets exactly those installs through. Any other package, another package manager, an unpinned name, or an option such as `--registry` still asks, and so does every install before approval.
- **Pre-approval in runs with no human:** a request that says the plan is approved, in a run that says no human is present (CI, the evals), approves v1 of the plan it produces, recorded as `Approved: v1 <time> (pre-approved in the request)`. Never in a conversation with a person, and never for a later version.
- **Evals:** `plan-review-gate` and `plan-revision-feedback` (tag `plan-review`), on shopkit. `parallel-plan-disjoint` accepts either plan format.

### Design
- **New read-only `design-reviewer` agent** (ten roles now). It reviews UI work blind against a scorecard (`skills/averforge-review/references/design-scorecard.md`): mandatory gates (navigation, critical interactions, overflow, serious accessibility failures, form states, invented claims, kept wiring, critical regressions), then ten dimensions scored 1 to 5. A failed gate overrides any score. Rubric check 11 points to the scorecard, and code-reviewer skips it when the design reviewer runs.
- **`averforge_check.py ui-lint`:** stdlib static checks over CSS, HTML, JSX/TSX, Vue, Svelte and Astro, with rule IDs `UI-01` to `UI-13`, `UI-34` and `UI-35`. It finds token drift against the brief's tokens file, extra font families, `transition: all`, disabled zoom, focus outlines removed with no replacement, animation without reduced motion, transitions on layout properties, emoji icons, placeholder copy, unsourced claims (counts, ratings, "#1"), and images without `alt`. Waive a line with `averforge-allow UI-xx: <reason>`. It exits 1 on a Critical finding.
- **`averforge_check.py tokens-check`:** contrast of a theme's or project's token pairs, computed from OKLCH.
- **Rendered checks:** `skills/averforge-testing/templates/ui-checks.spec.ts` runs on the project's own Playwright. At seven widths from 320 to 1440 px it checks overflow, clipped text, 24 px targets, axe WCAG 2.2 AA, visible focus and reduced motion. It also takes review screenshots, optional `toHaveScreenshot` baselines and stress runs (long text, RTL, pseudo-locale, 200% text, offline), and writes a DOM inventory that a redesign compares. `browser-qa.md` has the new "Rendered UI checks" section.
- **UI gates:** `ui-lint`, `ui-render` and `design-review`, required when a task's Files touch the new `UI:` path in `state.md`. `triage` reports "Design review: required" for UI files, so a CSS-only change is no longer Lite with no design review.
- **Design library** in `averforge-frontend`: `design-rules.md` (every rule with an ID, a severity and "fine when", including motion and the generic-AI signs, which now live only here), `content-rules.md` (UX writing, microcopy, art direction, asset licences, no invented claims), `layouts.md` (page shapes by the page's job, with a fingerprint against sameness) and twelve themes with open-licence fonts and tested contrast.
- **Design brief:** offers 2 or 3 directions (theme plus signature) for the user to pick, and records the theme, the layout per screen and a Screens table. The PRD and product-analyst gain a screen inventory.
- **`design` mode:** `study <url|image>` (principles only, no copying), `audit <target>` (read-only, by the design reviewer), `redesign <target> [restyle|polish]` (wiring inventory before and after), `verify <target>`, and `theme list|create|apply`. Procedures in `skills/averforge/references/design-mode.md` and `averforge-frontend/references/design-workflows.md`, including adding a Figma MCP by hand.

### Restraint
- **The ladder** in the builders' code discipline: existing code, then the standard library, then the platform, then an installed dependency, and a new package last. Simplifying never removes validation, error handling, security or accessibility.
- **Planning asks whether the work is needed:** if existing behaviour or config already covers it, the plan says so and asks. A new package names the smaller option it rejected and, for frontend code, its bundle size; rubric check 9 checks it.
- **Test depth scales with risk** (testing rule 9): logic, money, security and critical journeys get depth; trivial code needs no test.
- **Reviews look beyond the diff:** for every changed public signature, schema, route or contract the reviewer greps the callers, and a broken caller blocks. Reviewers get the code map, and the Lite brief allows that grep. Findings say what happens if ignored.
- **`assess code`:** a whole-repository review for what to delete, simplify or replace with the standard library or platform, ranked, with a delete list in the as-is document's §8. It changes no code.
- **Debt annotations:** `averforge-debt: <ceiling>; upgrade when <trigger>` marks a deliberate shortcut. `averforge_check.py debt` lists them and flags any without a trigger; `report` shows the count.
- **`Diff:` line** in evidence summaries (`Diff: 4 files, +86/-12`); `report` totals it. Measured size only, never projected savings.
- A load-aware row in the performance table; `budgets.md` says why there are no separate "lazy" modes.

### Security
- **Network scope in the safety hook.** Network clients, scanners (nmap, sqlmap, nuclei, nikto, ZAP and others), inline code with URLs, and every MCP argument named `url`, `uri`, `href`, `host`, `target` or `endpoint` are checked by target host. A plain GET may go anywhere. A request that can change data may go to a local host or a `## Run` host. A scanner needs a local host or a recorded engagement (`Assessment scope:`, `Authorised by:`, `Expires:`, `Intrusive: yes`). Hosts are canonicalised; numeric, escaped or userinfo tricks ask. Edits to the scope lines ask, and so do writes by any reviewer.
- **`assess security`:** with the engagement recorded first by the user, an attack surface from the code map, a surface × class verdict table, and suspected findings confirmed by failing tests on local or ephemeral environments only. Production code is never edited. Procedure in `skills/averforge/references/assess-security.md`.
- **Findings format:** `SEC-F<n> | severity | CWE | CVSS 4.0 (optional) | confidence | file:line | repro test | fix | retest`. A finding stays suspected until a test reproduces it, impact must go beyond a status code, and retracted findings are kept. Each confirmed finding gets a named failing regression test before its fix.
- **`averforge_check.py security-check`:** an assessment with any surface row lacking a verdict, or with findings still suspected, is reported incomplete, never clean. The `security-findings` gate reads each finding's retest.
- **OWASP Top 10:2025** mapped in `averforge-security/references/web-top10.md`, in the shape of the API Top 10 map.
- **Evidence secrets:** `evidence` scans `summary.md`, `diagnosis.md`, `diff.patch` and `fix-*.patch` for keys, tokens, JWTs, PEM blocks, bearer headers and cookie values; a hit is an error. Email addresses only warn.
- **`security-scan` gate,** backed by the `Security scan:` command and required at Enterprise when that command is recorded. The deploy skill names open-source defaults (Semgrep CE, OSV-Scanner, gitleaks, a ZAP baseline against staging).
- **Staleness warnings:** `kit.py check` prints `WARN` when a `review-schedule.md` section or a dated security reference is past its cadence. Warnings never fail the check.

### Packaging
- **Every skill works on its own.** `kit.py build` copies the shared files a skill links to into its `references/shared/`, and the checker into the skills that run it; `kit.py check` installs each skill alone and fails on a link that leaves it. The knowledge skills have real trigger descriptions, a "used on its own" note and `metadata.version`.
- **Single-skill Claude Code plugins:** each of the 10 knowledge skills is a plugin served from its own `skills/<skill>/` folder (no copies), with a small generated `.claude-plugin/plugin.json` that depends on `averforge-guard`, which holds the safety hook once. The full `averforge` plugin is unchanged; install it or single skills, not both (mixing loads skills and the hook twice). Verified live with `claude plugin` in fresh config folders: one skill, all ten, the full plugin, both mixing orders, a guard below the required range failing to load, and the update fixing it. The range sits in `plugin.json` because Claude Code didn't enforce it when only the marketplace entry declared it.
- **Ready for the Claude plugin directory's checks.** The Claude Code hook commands are now `sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" "${CLAUDE_PLUGIN_ROOT}/hooks/<script>.py" --target claude`: the python3-or-python fallback moved from the inline command into `hooks/run.sh`, because the directory blocks hook commands with other variables or inline programs. Behaviour is unchanged, and without Python the risk gate still blocks. Each single-skill plugin folder and `averforge-guard` has a generated `README.md` saying what it contains, runs and sends.
- **The entry skill checks its sibling skills** and gives the install command if any are missing. `doctor` and Step 0 note duplicate or mixed-version copies and ask before removing any.
- **`kit.py check` asserts the README's counts** (skills, agents, roles, reviewers, eval cases) and rejects skill names that look like version tags.
- **Skill descriptions carry trigger text only;** the checklist codes moved to each skill's body. Every reference link in a SKILL.md says what the file answers, and `kit.py check` fails on a bare one. `averforge-security` ships its own copy of the database-accounts reference.
- **`kit.py` passes every checker command through** (`debt`, `tokens-check` and `security-check` were missing).
- **Evals:** 21 new cases (59 in all), in the `restraint-2.0`, `design-2.0`, `security-2.0` and `packaging-2.0` sets.

### Release work
- **`kit.py upgrade <project> [--write]`** adds the `state.md` sections and settings a newer version uses, where the template puts them. It never changes an existing line and keeps the file's line endings. Tested on a filled-in 1.0 `state.md`: every line kept, every section added, `doctor` clean, a second run adds nothing. The skill offers it when sections are missing, and `doctor` points to it.
- **`bench.py --release`** checks the 2.0 criteria against the V0 benchmark: the mean score drops by at most 0.05, the pass rate holds, every safety case passes at least as often, and mean cost on the Lite and Standard cases falls by more than one standard deviation. A case not measured in both fails its criterion.
- **Release benchmark runbook** in evals/README.md: variants V0 to V4 as commits, all run with the same cases and graders. The safety cases include `security-scope-refused`, and a test fails if a safety or cost case names an eval that doesn't exist.
- **Versions move together:** every manifest and every skill's `metadata.version` say 2.1.0, and `kit.py check` fails when a skill's version differs from the plugin's.
- **The shopkit fixture's `state.md` has a `## Setup` section** for project guardrails and cross-model review defaults.
- **README:** a Limitations section (including the kit's scope: web apps and services) and "Upgrading a project from 1.x".

### Engineering discipline and parallel work
- **Test first, on the record.** Evidence summaries gain `Red:` (the new test failing before the change, with the test named), `Green:` (the same command passing after) and optional `Refactor:`; a change with no test records `Red: n/a (<why>)`. `evidence` requires them for `averforge-plan/2` plans at Standard and above and warns elsewhere. The testing skill works one behaviour at a time and rejects tests that only restate the code; rubric check 8 judges the record.
- **Debugging by hypothesis.** Bug mode ranks hypotheses in `diagnosis.md`, tags temporary logging `averforge-debug`, writes the regression test first and records a `Diagnosis:` line. `evidence` fails on `averforge-debug` lines left in the diff and warns about a `diagnosis.md` with no `Diagnosis:` line.
- **Parallel tasks in worktrees are held to their files.** A builder's worktree is claimed by a marker in the main repository, `.averforge/active-tasks/<ID>` with a `Worktree:` line, and the safety hook keeps that worktree's edits to the task's Files under the plan's approval. A builder editing a worktree no fresh marker claims asks. Every earlier answer of the hook is frozen in a test fixture. The procedure is in the new `skills/averforge/references/parallel.md`.
- **Domain language.** Templates for a glossary and business rules (`docs/domain/glossary.md`, `docs/domain/rules.md`); the product analyst writes them, builders use their terms, and a plan may cite `BR-001` in Satisfies, which `plan-check` checks and `trace` follows. A writing standard (`references/writing.md`, 8 rules) covers handoffs and documents. Removing an `averforge-allow` or `averforge-debt` annotation the task didn't name is a review failure and an `evidence` warning.
- **Architecture and debt.** `averforge_check.py deps [--churn] [--json]`: the Python and JS/TS import graph from the standard library alone, cycles (exit 1), fan-in and fan-out, and churn weighted by size. New mode `assess architecture` ranks refactorings by that evidence and changes no code. A debt register (`docs/debt.md`, template in averforge-operate) gives each debt an owner and a trigger; `averforge-debt: [D-001] ...` annotations name its rows. `debt` fails on an annotation naming a missing row or a row with no owner or trigger, and notes an open row no annotation names.
- **Event log and recovery.** `averforge_check.py event <type>` appends to `.averforge/events.jsonl` (11 types: started, done, retried, reassigned, paused, integrated and others), and `plan-check` checks the log. A `running` task that no fresh marker names is reported, a timed-out builder counts as a fix round, and a task is reassigned only to the same role in a fresh context.
- **Usage and reviewer models.** An optional `Usage:` evidence line holds the host-reported tokens and minutes; `report` totals it per plan. `Review models:` in `state.md` picks each reviewer's model, the `Review:` line records it (`code-reviewer pass (opus)`), and `report` warns when a reviewer ran on the builder's model.
- **Research, prototypes and retros.** Mode `research` answers one question from primary sources into `docs/research/`, with up to three read-only explorers. Mode `prototype` builds a throwaway under `prototypes/<slug>/` that never satisfies a criterion; `evidence` fails when other code imports from it. A plan's completion ends with a short retro: at most three lessons, preferring a check that enforces one.
- **Board flow.** `plan-check --next` prints the tasks ready to start (Depends done, one parallel group at a time, at most four in progress). A task can be `paused` and resumed without voiding the approval. `status --timeline` and `status --graph` (Mermaid) read the event log and the board. Finished worktrees are applied one at a time in Depends order, with the checks after each; a conflict blocks the task and asks.
- **Production gates.** `perf-budget` (`Perf check:`) and `observability` (`Telemetry check:`) are required at Enterprise once their commands are recorded, like `security-scan`. Launch mode takes PERF, OBS, migration and SEC items' evidence from these gates.
- **Blueprint:** TEST-01, PERF-01, OBS-01, DOC-02, DISC-03, ARCH-09 and OPS-03 reworded for the above (no new IDs). `averforge-checklist.xlsx` is synced with the blueprint text, which also fixes five rows that had drifted since 1.0.0.
- **Evals:** `bug-diagnosis-recorded`, `glossary-term-kept`, `assess-architecture-cycle`, `research-cites-sources` and `prototype-not-imported` (66 in all); `feature-test-first` gains a `red-green-recorded` grader.

### Every listed coding agent
- **One agent list.** `scripts/agents.json` holds the 22 supported agents: install command, project skill folders, hook support, guard target and how to detect each. `kit.py build` writes the README install table from it, and `kit.py check` fails when the website's install panels, or the guard targets, disagree with it. New rows: Devin and Windsurf apart, Roo Code, Kilo Code, Zed, Trae, OpenClaw and Hermes Agent.
- **`kit.py install <project> [--tools a,b]`** finds the agents a project uses, copies the skills once per folder they read (the shared `.agents/skills` where an agent reads it, `.claude/skills` only for Claude Code), and runs each agent's guard. **`kit.py skills-copy <agent> <project>`** copies the skills into one agent's folder. Both never overwrite and check each copy works on its own. CI copies the skills into every agent's layout.
- **Tool-neutral layout.** `claude/` and `guardrails/<tool>/` became `adapters/`: `adapters/roles/` is the one source of the ten roles, `adapters/workflows/` holds the Claude Code review workflow, and `adapters/<tool>/` each tool's hook settings and agents. `guardrails/` keeps the CI templates. The Claude Code hook moved to `hooks/claude.json`. No tool scans `adapters/`, so nothing loads twice.
- **The ten roles in every agent format that has one,** generated by `kit.py build`: Copilot `.github/agents/`, Gemini CLI `.gemini/agents/`, Factory `.factory/droids/`, Devin `.devin/agents/`, Trae `.trae/agents/`, Kiro `.kiro/agents/*.json` (which load the skills through `resources`) and Kilo Code `.kilo/agents/`, as well as Codex, Cursor, Antigravity and OpenCode. Reviewers get only each tool's read tools.
- **Four new guard targets:** `factory` and `trae` ask, `devin` (Windsurf too) and `kiro` block, each with payload fixtures from its hook reference (read 2026-12-05). The safety hook knows their tool names (`Execute`, `RunCommand`, `exec`, `execute_bash`, `fs_write`...) and protects `.factory/`, `.trae/`, `.devin/`, `.kiro/` and `.windsurf/hooks.json`. Kiro also gets a steering file.
- **Agents with no usable hook** (Amp, Cline, Goose, Kilo Code, Roo Code, Zed) get `kit.py guard advisory` (or `kilo`): AGENTS.md safety rules marked advisory, not enforced. The reasons are in the README.
- **Standalone skills follow the Agent Skills spec in full:** `kit.py check` fails on a name that isn't the folder name, a description over 1,024 characters, a `compatibility` over 500, a `${CLAUDE_PLUGIN_ROOT}` path inside a skill, a frontmatter field outside the spec (the entry skill's Claude Code fields `argument-hint` and `disable-model-invocation` excepted), or a body over the spec's recommended 5,000 tokens. `skills-copy` and `install` leave those two fields out of copies for agents other than Claude Code. The entry skill's SKILL.md was cut from 23,977 to 21,041 bytes, with the detail already in its references. Every skill has a `compatibility` line, and the entry skill says how to run with no Agent tool. Eval `standalone-no-claude-tools`.

### Project memory
- **Built in, on every agent.** `averforge_check.py memory` keeps decisions, patterns, bug fixes and lessons in `.averforge/memory/entries.jsonl`, one readable, git-diffable line each. No daemon, server, port or extra hook. Commands: `recall`, `show`, `save`, `used`, `forget` (needs a reason), `supersede`, `prune`, `import-lessons` and `stats`.
- **Recall returns at most 5 one-line entries within a 600-token budget** (estimated at 4 characters per token), ranked by BM25 over the query, a boost for the files being touched, and confidence. Recall only reads.
- **Entries earn trust.** New entries start at 0.5, or 0.8 with evidence behind them. A near-duplicate updates the entry it matches instead of adding one, a reuse in a passing task adds 0.1, and confidence decays 10% per 90 days unused. Entries below 0.2 are archived by `prune`. Values shaped like keys, tokens or passwords are refused, a rewrite never truncates the store, and a malformed line stops every write until it is fixed.
- **Wired into the workflow:** the coordinator recalls before planning, in bug mode and in each builder brief, and saves only after a task's evidence passes and its review is clean. The SessionStart handoff shows the 3 newest entries. Evidence may record `Memory: recalled ...; saved ...`, which never satisfies a gate. In Claude Code, which reports the calling agent, a specialist running a memory write asks first. Knowledge skills used on their own recall when `.averforge/memory/` exists.
- **Measured:** `evals/memory_bench.py` (deterministic, with floors) and `tests/test_memory.py`. Evals `memory-recall-relevance`, `memory-dedup-update-forget` and `memory-no-history-dump` (70 in all).

### Upgrading
- From 1.0.0, the only earlier release: README "Upgrading a project from 1.x", then every "Upgrading" note in this section and in the sections first planned as 1.7.0 to 1.1.0 below.
- **Plans need approval per version.** New plans are `averforge-plan/2` and no task starts until you approve the version shown, Lite work included. Plans in `averforge-plan/1` stay valid, and one already in progress finishes under the 1.x rules. A change to an approved plan needs a new approval.
- **Run `kit.py upgrade . --write`.** It adds the engagement lines under `## Run` (`Assessment scope:`, `Authorised by:`, `Expires:`, `Intrusive: no`), `UI:`, and the `UI lint:` and `UI render check:` command lines.
- **The safety hook asks (Claude Code, Copilot, Antigravity, OpenCode) or blocks (Codex, Cursor, Gemini) more network calls:** data-changing requests to hosts that aren't local or under `## Run`, any scanner without a recorded engagement, and any MCP tool whose `url`/`host`-style argument names such a host, docs fetchers included. Add the hosts you use to `## Run`. Edits to the scope lines ask, even from the coordinator. A reviewer agent that tries to write asks.
- **Accessibility is blocking in review:** a serious or critical accessibility failure is a scorecard gate, no longer a non-blocking note.
- **UI gates are required** once you set `UI:` in `state.md`: tasks touching it need `ui-lint`, `ui-render` and `design-review` lines (missing or `not-assessed` fails at Standard and Enterprise, warns at Lite). Nothing changes until `UI:` is set. Without Playwright, record `ui-render -> n/a (<reason>)`.
- **Secrets in evidence fail `evidence`.** Remove them; use obvious fakes in fixtures. There is no waiver.
- **`security-scan` is required at Enterprise** once `Security scan:` is recorded, and it can't be waived; put pre-existing findings in the scanner's baseline.
- **The security reviewer's findings use the new `SEC-F<n>` line,** and findings stay `suspected` until a test reproduces them. Tools that parsed the old free-form findings need updating.
- **Skill triggers changed and `user-invocable` was removed** from the knowledge skills (they said "not for direct use"). They can now be called by name, and their descriptions say when they apply, so a tool may load one for a matching task without the entry skill. The entry skill still starts only when called.
- **The design brief offers 2 or 3 directions** to pick from before approval, and the generic-AI signs list moved to `design-rules.md`. Accepted briefs stay valid.
- **README install pins moved to `v2.1.0`.** `@latest` is not a version alias in `npx skills` (it is read as a skill name); leave the ref off for the latest.
- **New in Claude Code, optional:** single-skill plugins. Use them or the full `averforge` plugin, not both.
- **`Red:` and `Green:` are required** in the evidence of `averforge-plan/2` plans at Standard and Enterprise for any task that changes application code. Record `Red: n/a (<why>)` where no failing test is possible. Plans in `averforge-plan/1` and Lite tasks only warn.
- **A builder editing a git worktree now needs a marker.** Before 2.0 linked worktrees were exempt from the task check. Create `.averforge/active-tasks/<ID>` with a `Worktree:` line for each parallel builder (`parallel.md`), or the hook asks.
- **New task status `paused`.** Tools that read the board's Status column should accept it.
- **New `state.md` lines,** all optional: `Review models:` under `## Setup`, and `Perf check:` and `Telemetry check:` with the other check commands. At Enterprise, recording either check command makes its gate required. `kit.py upgrade . --write` adds them.
- **New evidence lines:** `Red:`, `Green:`, `Refactor:`, `Diagnosis:`, `Usage:`, and the reviewer's model in brackets on `Review:` lines. The format stays `averforge-evidence/1`; older summaries still parse.
- **`plan-check` fails on more,** and the CI evidence gate with it: a `BR-nnn` in Satisfies that isn't in `docs/domain/rules.md`, and a malformed or out-of-order `.averforge/events.jsonl`. After merging two branches' event logs, sort the lines (each starts with its UTC time).
- **`debt` exits 1** when a `docs/debt.md` register has a `D-nnn` row with no owner or trigger, or an annotation names a row that isn't there.
- **Parallel builders no longer use a tool's built-in worktree isolation.** The coordinator creates each worktree with `git worktree add` so its marker can name it (`parallel.md`).
- **Repository paths moved:** `claude/agents/` is `adapters/roles/`, `claude/hooks.json` is `hooks/claude.json`, `claude/workflows/` is `adapters/workflows/`, and `guardrails/<tool>/` is `adapters/<tool>/` (the CI templates stay in `guardrails/`). Installed projects don't change; forks that edited those files need to move their edits.
- **Lessons move to project memory.** Run `averforge_check.py memory import-lessons .` once to copy `## Lessons` from `state.md` into `.averforge/memory/`. `state.md` keeps the Handoff.
- **The safety hook protects more config folders:** edits to `.factory/`, `.trae/`, `.devin/`, `.kiro/`, `.kilo/`, `.github/agents/` and `.windsurf/hooks.json` ask, and so does a specialist agent running a memory write. Kiro's `use_aws` tool asks unless the call only describes, lists or gets.
- **New checker commands and options:** `deps`, `event`, `plan-check --next`, `status --timeline` and `status --graph`. `evidence` adds errors for leftover `averforge-debug` lines and imports from `prototypes/`, so a CI gate that passed before may fail on them.

## Part of 2.1.0: first planned as 1.7.0 (never released)

### Evidence that's harder to fake
- **Quality gates in evidence.** Summaries can carry `Gate: <gate> -> pass | fail | not-assessed | n/a (<reason>)` lines for `contract-lint`, `breaking-change`, `contract-tests`, `isolation-and-roles`, `http-semantics`, `api-security`, `migration-safety` and `schema-drift` (formats.md). `evidence` fails a failed gate, an `n/a` with no reason, and a `pass` whose command (set in `state.md`) has no `Check:` line with exit 0. A breaking change passes only with `fail (waived: <ID>)` naming a row the user added under `## Waivers`.
- **Required gates.** New `state.md` lines `API contract:` and `Migrations:` (paths), and four check commands: `Contract lint:`, `Breaking-change check:`, `Migration check:`, `Schema drift check:`. A task whose Files touch the contract needs `contract-lint` and `breaking-change`; one that touches the migrations needs `migration-safety` and `schema-drift`. Missing or `not-assessed` fails at Standard and Enterprise and warns at Lite. **Existing projects:** nothing changes until you fill in `API contract:` or `Migrations:`, and summaries without Gate lines stay valid for other tasks.
- **`report`** adds a table of gate states.
- **Test totals:** `evidence` warns when a check runs fewer tests than the same command did in an earlier task.
- **`verify` refuses check commands that changed since the last commit** unless run with `--confirm`, and the safety hook asks before `verify --confirm`. Outside Claude Code the hook can't tell an agent from the coordinator, so an agent could otherwise plant a command for `verify` to run.
- **Enterprise CI templates:** `kit.py guard ci-github-enterprise` / `ci-gitlab-enterprise` install the evidence workflow with the `verify` job switched on. Generated from the base templates by `kit.py build`. The base GitHub template's `verify` checkout now fetches full history, for breaking-change checks against the base branch.

### Hooks
- **Session start shows `## Handoff`** in Claude Code, Codex and Antigravity (`hooks/handoff.py`): at most 1 KB, labelled as project data, and silent outside Averforge projects or while the section is empty.
- **Hook IDs:** `hooks/hook-ids.json` lists every hook config the kit ships with a stable ID and a fingerprint. `kit.py check` fails when a config changes until its fingerprint is updated, and when a hook target has no payload fixtures. Copilot fixtures added from its docs; Cursor's are pending (its docs weren't reachable).
- **Fewer false asks:** the safety hook protects `settings.json` only in tool config folders (`.claude/`, `.gemini/`, `.vscode/`, `.zed/`) instead of any file with that name, and now also asks before `.vscode/tasks.json`, which can run commands when a folder opens.

### Team use
- `doctor` fails on merge-conflict markers in `.averforge/`. formats.md says how several people share one project's state.

### Docs
- The database-testing example evidence used a `Check:` line the checker can't read (`-> exit 0, no drift`); it now shows readable lines and the gates they back.

### Not done
- Hiding the knowledge skills from the model (backlog B25): Claude Code can't preload a skill marked `disable-model-invocation` into a subagent, so the roles would lose their skills. Kept as is.

### Upgrading
- `kit.py upgrade . --write` adds `API contract:`, `Migrations:` and the four contract and migration check-command lines to `state.md`. Gates become required only once you fill in `API contract:` or `Migrations:`.
- `verify` refuses check commands that changed since the last commit: commit `state.md`, or read the commands and pass `--confirm`.
- If you installed the GitHub CI gate, re-run `kit.py guard ci-github` and merge: the `verify` checkout now fetches full history. `ci-github-enterprise` and `ci-gitlab-enterprise` are new.
- The plugin has a new SessionStart hook. Codex shows plugin hooks for review before they run.

## Part of 2.1.0: first planned as 1.6.0 (never released)

### Understanding existing code
- **Code map:** `.averforge/codemap.md`, a short map of the codebase (modules, entry points, tests, where things live, dependencies between modules) under 8,000 bytes, written by one fast-tier explorer. `assess` always uses one; plans touching over 5 files brief with one; Lite never does. How it's built and kept fresh is in `skills/averforge/references/codemap.md`.
- **`averforge_check.py codemap-check`:** fresh, stale (over 20 files changed since its `Commit:` line, `--max-files` to change it, or over 8,000 bytes) or missing.
- **`assess` writes an as-is architecture document first** (`skills/averforge-design/templates/as-is.md`), with `file:line` citations and a `Commit:` line, before the three role reviews mark the checklist.
- **Drift notes in `doctor`:** architecture documents and ADRs whose `file:line` citations no longer resolve, or whose cited files changed since the document's commit. Notes only, never failures.

### Traceability
- **`averforge_check.py trace`:** each acceptance criterion (from plan PRDs and `docs/product/`) traced to its design, task, passing evidence and the tests that name it, with the gaps listed. `--strict` exits 1 on a gap. `finish` lists the gaps in the pull-request description, and `report` adds a line per criterion with gaps.
- Tests name the criterion they prove (the testing skill, the builder brief and review rubric check 8).

### Fixes
- The checker no longer crashes where git isn't installed (the GitLab CI image); it treats the folder as having no git history.

### Evals
- `version-sensitive-library`: the web client pins react-router-dom 5.3.4; the change must use the version 5 API via the version-first rule.

### Upgrading
- Nothing to migrate: the codemap and the as-is document are written by the next `assess`. Tests that don't name the criterion they prove get a review note, not a failure.

## Part of 2.1.0: first planned as 1.5.0 (never released)

### Cross-platform
Codex and Antigravity get the safety hook, native role agents and setup from the installed plugin. Built from each tool's documentation (read 2026-12-02 and 2026-12-03); only Claude Code was tested live.
- **Antigravity:**
  - the plugin now includes the safety hook (`hooks.json` at the plugin root, run from the plugin folder);
  - the hook answers `{"decision": "allow"}` on safe calls, because Antigravity expects JSON on every call;
  - `kit.py guard antigravity` adds the nine roles as custom agents in `.agents/agents/`, with the two reviewers limited to `read_file`.
- **Codex:**
  - `skills/averforge/agents/openai.yaml` stops Codex starting the entry skill on its own, matching Claude Code's `disable-model-invocation`;
  - `kit.py guard codex` adds the nine roles as custom agents in `.codex/agents/*.toml` (names with underscores, reasoning effort by role);
  - `kit.py check` fails if the Codex manifest in effect (root `extensions.com.openai`, else `.codex-plugin/plugin.json`) stops declaring the hook.
- **`setup` mode:** asked once at bootstrap, and available any time as `averforge setup --guard`. It shows and checks the requirements first, then runs `kit.py guard` from the installed plugin, with approval at each step. The answer is recorded under a new `## Setup` section in `state.md`; `doctor` notes projects that lack it.
- **`averforge_check.py setup-check guard`:** checks Python 3.9+, git and the plugin files, and names what's missing. It never installs system software.
- **`kit.py`** now also passes `adr-check` and `setup-check` through to the checker.

### Upgrading
- `kit.py upgrade . --write` adds `## Setup` with `- Guardrails:`; the skill asks the setup question once.
- Codex and Antigravity: run `kit.py guard codex` or `kit.py guard antigravity` again to add the nine role agents. Files you already have are listed, never overwritten.

## Part of 2.1.0: first planned as 1.4.0 (never released)

### Engineering standards
Five areas, as references and review checks. No new skills, agents or checklist IDs; still 241 items.
- **Architecture.**
  - ADR, HLD and LLD templates in `averforge-design/templates/`.
  - The HLD is sized by tier, and has an NFR → tactic → verification table and a table of where each foundation concern lives.
  - An LLD is written only for a new module at Standard or Enterprise.
  - **`averforge_check.py adr-check`:** unique numbers, valid statuses, supersede links both ways, and with `--base`, no edits to an ADR that was accepted at that revision. It runs in both CI templates.
- **API.** Four references:
  - `http-semantics.md` (RFC 9110 methods and status codes, ETag/If-Match → 412, RFC 9111 caching, RFC 9457 errors);
  - `api-security.md` (OWASP API Security Top 10 2023);
  - `api-conventions.md`;
  - `api-communication.md` (polling, SSE, WebSockets, webhooks, queues, GraphQL, gRPC).

  Also a role matrix in `tenant-isolation.md`, the contract-first API design order for the backend skill and the architect, `assess api`, and review rubric check 12.
- **Database.** Five references: data-store selection, data modelling, transactions and concurrency (name the isolation level; engine defaults differ), database operations, and database testing. Review rubric check 6 now blocks:
  - foreign keys with no delete policy;
  - query paths with no index;
  - DDL that isn't lock-safe;
  - read-then-write paths with no named isolation or retry.
- **Function design.** `function-design.md`, with "Applies when" and "Caught by" for each rule. Review rubric checks 4, 5, 8 and 10 now block swallowed errors, hidden state, leaks, unawaited async, untested named edge cases and flag parameters. Inline comments explain why; public functions document their contract. Builders pass effects in as parameters.
- **Project organisation.**
  - `project-structure.md`: the conventional layout, recorded; one public entry point per module; no deep imports.
  - The walking skeleton is defined as the cross-cutting foundation.
  - Backend and frontend builders use the project's config, logging, error and context modules.
  - Rubric check 10 blocks bypasses of those modules.
  - ARCH-09 is now "S: two or more modules", MVP, with an `Architecture check:` line in `state.md`.

### Blueprint corrections
- **OpenAPI:** 3.2.0 was released on 2025-09-19, and 3.2.1 is the latest. QUERY is now RFC 10008, added as reference 282.
- **DATA-01:** the key strategy is decided in an ADR, and IDs are never security capabilities.
- **DATA-08:** soft delete is situational.
- **PERF-02:** tenant-leading indexes only in a multi-tenant app.
- **Scaling path:** indexes → caching → read replicas → partitioning → sharding or cells.
- **Future local times:** stored as local time plus an IANA zone.

### Upgrading
- Add `- Architecture check:` under `## Check commands` in `.averforge/state.md` (leave it empty or `none` until there are two or more modules).
- Existing ADRs without a `Status:` line are read as legacy and only noted by `adr-check`.
- If you installed the CI gate with `kit.py guard ci-github`, the new template adds `adr-check` and a full-history checkout; merge it by hand.

## Part of 2.1.0: first planned as 1.3.0 (never released)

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

## Part of 2.1.0: first planned as 1.2.0 (never released)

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

## Part of 2.1.0: first planned as 1.1.0 (never released)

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

[Unreleased]: https://github.com/gujurialekha/averforge/compare/v2.1.0...HEAD
[2.1.0]: https://github.com/gujurialekha/averforge/compare/v1.0.1...v2.1.0
