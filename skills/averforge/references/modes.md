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
Send `architect`, `code-reviewer` and `security-reviewer` to inspect the existing code, each against its own domains. Mark checklist rows `done` only where they point to concrete evidence (a file, a test or a config). Make no code changes.

## launch
1. Work through [../../averforge-review/references/launch-checklist.md](../../averforge-review/references/launch-checklist.md) item by item, gathering evidence for each.
2. Turn missing items into tasks.
3. The go/no-go decision is the user's. Record it in `state.md`.

## bug
1. The owning builder first writes a test that reproduces the failure, and shows it failing for the expected reason.
2. The builder fixes the root cause, not the symptom.
3. If three of the builder's own fix attempts fail before review, stop and discuss the design with the user. Review fix rounds are counted separately (rule 5).

## refactor
For work that must not change behaviour: refactoring, a tech-debt item (OPS-03), a dependency or runtime upgrade (MNT-01), removing dead code (MNT-05).
1. **Pin today's behaviour first.** If the code to change has no tests, the builder writes characterisation tests that pass on the current code, and you run them before any change.
2. **Existing tests stay as they are.** The whole suite is green before and after, and the diff changes no existing test, unless the user agrees a test was wrong. Review rubric check 8 blocks it otherwise.
3. **Small steps.** One kind of change per task (a rename, a move, an extraction), each verified on its own.
4. **Upgrades go one major version at a time.** Read the changelog or migration guide for breaking changes first, and list them in the plan with a test for each.
5. Satisfies lists the checklist item; there are no new acceptance criteria. The review asks one question: is the behaviour the same?

## operate
Follow the cadence in [operations.md](operations.md). Check the risks in [risks.md](risks.md).

## finish
Changes no code.
1. If `.averforge/active-task` names a task that isn't `done` and hasn't expired, stop: that task is still running. Otherwise delete the marker.
2. Run `plan-check`, `evidence` and `verify` (rule 12). Without the checker, run the `state.md` check commands and read the summaries for failed checks or reviews. If anything fails, stop and report it.
3. List what the branch changes: committed (`git diff --stat <base>...HEAD`), uncommitted (`git diff HEAD --stat`) and untracked (`git status`). Outside `.averforge/`, flag files no task's Files column allows, and untracked files that look like secrets, logs or build output.
4. Write `.averforge/pr-description.md` from the summaries of this branch's tasks only (those whose plan or evidence the branch changes): the goal, criteria satisfied, `Check:` lines, review verdicts, open items and waivers. Copy facts from the summaries only.
5. Write `## Handoff` in `state.md` ([memory.md](memory.md)).
6. Offer a commit under rule 6, with the named paths and a suggested message.
7. Never push, open or merge a pull request, or tag. Tell the user the commands to run themselves, and that the CI evidence gate will run on the pull request.

## Change requests
When the user changes what they want after a plan is approved:
1. Update the PRD's acceptance criteria first (new IDs for new criteria; never reuse an ID).
2. Find the tasks the change touches. A `done` task whose criteria changed goes back to `todo`; add tasks for new criteria.
3. Run `triage` on changed tasks and `plan-check` on the plan.
4. If the scope grew (new tasks, a higher tier, a new risky step), ask for approval again. Otherwise tell the user what changed and carry on.
5. Add one line to `## Recent decisions` in `state.md`: the date, what changed and why.

## Blocked tasks
When a task stops (two fix rounds failed, the user stopped it, or a blocker came up):
1. Set its status to `blocked` and delete the active-task marker.
2. List the files the task changed since its Base (`git diff --name-only <Base>`, plus new files not in Dirty).
3. Offer the user three choices for those files only: keep them for the next attempt, stash them (`git stash push -- <paths>`), or restore them (`git restore --source=<Base> -- <paths>`, and delete the new files). Run what they choose, naming the paths. Never touch files outside that list.
4. Record what is left open in `## Handoff`.
