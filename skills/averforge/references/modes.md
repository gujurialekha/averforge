# Modes

Read the section for the mode you are in before you start it. Steps 0–7 in the skill still apply unless a mode says otherwise.

## status
Read-only. Run `status` and `report` (rule 12) if the checker is installed; otherwise read the task boards in the plans and the evidence summaries. Report:
- the phase;
- for each phase, M items done out of the total;
- active triggers;
- waivers;
- blockers;
- the next three actions.

Change nothing.

## assess
One exploration, then three reviews of it. Make no code changes.
1. Write or refresh `.averforge/codemap.md` ([codemap.md](codemap.md)).
2. `architect` writes `docs/architecture/as-is.md` from the design skill's `templates/as-is.md`, starting from the codemap. Every fact cites `path:line`; inferences are marked *Inferred:*; missing evidence is a `Gap:`.
3. Send `architect`, `code-reviewer` and `security-reviewer`, each with the codemap and the as-is document in "Read first", to inspect the code against their own domains. They read the files the codemap points to rather than exploring again.
4. Mark checklist rows `done` only where they point to concrete evidence (a file, a test or a config).
5. Run `doctor` (rule 12): citations that don't resolve are corrected before the report.

**`assess api`** limits the run to the API. In order:
1. `architect` lists the API inventory (hosts, environments, versions, routes, contract location) and every route in code that is missing from the contract (OWASP API9).
2. If `state.md` records contract-lint or breaking-change commands, run them and record `Check:` lines.
3. `security-reviewer` reports API1 to API10 from [shared/api-security.md](shared/api-security.md), each as covered, partial or missing, with evidence.
4. `code-reviewer` applies review-rubric check 12 to the existing contract and routes.
5. Report the checklist rows with their evidence. No code changes.

**`assess security`** maps the attack surface and proves findings with tests: [assess-security.md](assess-security.md). **`assess code`** ranks what can be deleted or simplified: [assess-code.md](assess-code.md). **`assess architecture`** measures the import graph (cycles, fan-in and fan-out, churn) and ranks refactoring candidates: [assess-architecture.md](assess-architecture.md).

## research and prototype
In [research.md](research.md).

## design
The verbs study, audit, redesign, verify and theme: [design-mode.md](design-mode.md).

## launch
1. Work through [shared/launch-checklist.md](shared/launch-checklist.md) item by item, gathering evidence for each. Where a gate proves an item, use its evidence: PERF items the `perf-budget` gate, OBS items `observability`, DATA migration items `migration-safety`, SEC items `security-scan` and `security-findings` (formats.md). An item with no gate and no file is not done.
2. Turn missing items into tasks.
3. The go/no-go decision is the user's. Record it in `state.md`.

## bug
The builder follows averforge-testing's debugging order: a command that goes red, a minimal reproduction, 3 to 5 ranked hypotheses written before testing any, temporary lines tagged `averforge-debug`, a regression test that fails first, then the root-cause fix with every `averforge-debug` line removed.
Before briefing, recall memory for the symptom and the files ([memory.md](memory.md)): a past `bugfix` with the same root cause goes in the brief as a hypothesis to test first, not as the answer.
1. Save the builder's hypotheses as `.averforge/evidence/<task>/diagnosis.md`. Record `Red:`, `Green:` and the confirmed hypothesis as `Diagnosis:` ([formats.md](formats.md)).
2. After the task closes clean, save the confirmed root cause as a `bugfix` entry, with the `Diagnosis:` line as its body.
3. If three of the builder's own fix attempts fail before review, stop and discuss the design with the user, with the hypotheses ruled out. Review fix rounds count separately (rule 5).

## refactor
For work that must not change behaviour: refactoring, a tech-debt item (OPS-03), a dependency or runtime upgrade (MNT-01), removing dead code (MNT-05).
1. **Pin today's behaviour first.** If the code to change has no tests, the builder writes characterisation tests that pass on the current code, and you run them before any change. No new test fails first, so the summary says `Red: n/a (refactor; behaviour pinned by <tests>)`.
2. **Existing tests stay as they are.** The whole suite is green before and after, and the diff changes no existing test, unless the user agrees a test was wrong. Review rubric check 8 blocks it otherwise.
3. **Small steps.** One kind of change per task (a rename, a move, an extraction), each verified on its own.
4. **Upgrades go one major version at a time.** Read the changelog or migration guide for breaking changes first, and list them in the plan with a test for each.
5. Satisfies lists the checklist item; there are no new acceptance criteria. The review asks one question: is the behaviour the same?

## operate
Follow the cadence in [operations.md](operations.md). Check the risks in [risks.md](risks.md).

## finish
Changes no code.
1. If `.averforge/active-task` or a marker in `.averforge/active-tasks/` names a task that isn't `done` and hasn't expired, stop: that task is still running. Otherwise delete the markers.
2. Run `plan-check`, `adr-check --base <base>`, `evidence` and `verify` (rule 12). If `verify` refuses check commands that changed since the last commit, show the user the changed lines; add `--confirm` only after they approve. Without the checker, run the `state.md` check commands and read the summaries. If anything fails, stop and report it. Run `trace` too and list its gaps in the pull-request description.
3. List what the branch changes: committed (`git diff --stat <base>...HEAD`), uncommitted (`git diff HEAD --stat`) and untracked (`git status`). Outside `.averforge/`, flag files no task's Files column allows, and untracked files that look like secrets, logs or build output.
4. Write `.averforge/pr-description.md` ([writing.md](writing.md)) from the summaries of this branch's tasks only (those whose plan or evidence the branch changes): the goal, criteria satisfied, `Check:` lines, review verdicts, open items and waivers. Copy facts from the summaries only.
5. Write `## Handoff` in `state.md` ([memory.md](memory.md)).
6. Offer a commit under rule 6, with the named paths and a suggested message.
7. Never push, open or merge a pull request, or tag. Tell the user the commands to run themselves, and that the CI evidence gate will run on the pull request.

## setup
Follow [setup.md](setup.md): the setup questions and `--guard`.

## Change requests
When the user changes what they want after a plan is approved:
1. Update the PRD's acceptance criteria first (new IDs for new criteria; never reuse an ID).
2. Revise the plan as its next version ([plan-review.md](plan-review.md)): a `done` task whose criteria changed goes back to `todo`; add tasks for new criteria.
3. Run `triage` on changed tasks and `plan-check` on the plan.
4. Present it and wait for approval. The changed plan voids the old approval, so no task continues until then.
5. Add one line to `## Recent decisions` in `state.md`: the date, what changed and why.

## Blocked tasks
When a task stops (two fix rounds failed, the user stopped it, or a blocker came up):
A builder that times out or crashes is a fix round, not yet a blocked task: [parallel.md](parallel.md).
1. Set its status to `blocked` and delete its task marker (and its worktree's changes stay until step 3).
2. List the files the task changed since its Base (`git diff --name-only <Base>`, plus new files not in Dirty).
3. Offer the user three choices for those files only: keep them for the next attempt, stash them (`git stash push -- <paths>`), or restore them (`git restore --source=<Base> -- <paths>`, and delete the new files). Run what they choose, naming the paths. Never touch files outside that list.
4. Record what is left open in `## Handoff`.
