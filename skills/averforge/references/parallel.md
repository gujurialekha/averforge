# Task markers, parallel builders and the event log

## Active task: `.averforge/active-task`

```
Plan: .averforge/plans/2026-12-01-booking.md
Task: T1
Expires: 2026-12-01T16:30:00Z
Base: 3f2a9c1e8b7d6a5f4e3d2c1b0a9f8e7d6c5b4a39
Dirty: notes.txt, src/scratch.py
```

Rules:
- Written as UTF-8 by the coordinator just before delegating a task in the main working tree, with `Expires` about two hours ahead; deleted when the task leaves verification. One task at a time. In Claude Code agents can't write it, because the gate knows which agent is calling. Other tools don't say, so there the freeze relies on the coordinator.
- While `Expires` (ISO 8601, with `Z` or an offset) is in the future, the risk gate asks before any edit inside the project that falls outside the task's **Files**. Edits under `.averforge/` are always allowed. The gate finds the project from the session's folder upwards, so `cd` into a subfolder doesn't turn it off.
- If the marker, the plan or the task row can't be read, the gate asks on every edit (fail closed). An expired marker is ignored.
- **Base** is what the task's diff is measured against: the output of `git stash create` (a snapshot of the working tree that changes nothing), or `HEAD` when that prints nothing because the tree is clean. **Dirty** lists the files `git status --porcelain` showed before the task began, or `none`. Step 5 diffs against Base and leaves Dirty files out, so the user's own uncommitted work never reaches the evidence or the reviewer.
- It covers edit tools. Writes through the shell are not checked; the diff review in Step 5 still catches them.

## Parallel task: `.averforge/active-tasks/<ID>`

```
Plan: .averforge/plans/2026-12-01-booking.md
Task: T2
Expires: 2026-12-01T16:30:00Z
Worktree: /home/dana/src/shop-wt-T2
Base: HEAD
Dirty: none
```

Rules:
- One file per task running in a linked git worktree, named after the task ID, in the **main** repository's `.averforge/`. Same fields and rules as the active task, plus **Worktree**: the worktree's path, absolute in the operating system's own form (on Windows `C:\...` or `C:/...`, as `git worktree list` prints it, not Git Bash's `/c/...`), or relative to the main repository. The coordinator writes it before delegating the task and deletes it when the task leaves verification.
- For an edit inside a linked worktree (a folder whose `.git` is a file pointing into `<main>/.git/worktrees/`), the risk gate finds the main repository from that file and the first fresh marker whose Worktree is this folder. That marker's task then governs the worktree, even one inside a project with its own active task: any edit there outside the task's Files asks, and every edit asks if the plan's approval isn't current. Files are read relative to the worktree.
- With no fresh marker for the worktree, the freeze of the session's own project still applies (its `.averforge/active-task`, whether the session runs in the main tree or in a worktree of its own). A builder editing such a worktree asks, unless that active task covers the edit (documents and `tests/security/` excepted).
- A marker, plan or `.git` file that can't be read makes every edit there ask (fail closed).

## Parallel builders

Default to one builder at a time. Run builders in parallel only when the plan has more than one task in the same group and `plan-check` passes, and never more than four tasks in progress at once (running, in review or in a fix round), as `plan-check --next` counts them.

When the project is a git repository, isolate each parallel builder:
- Give each parallel task its own worktree (`git worktree add ../<repo>-wt-<task-id>`) and brief the builder to work only there. Create it yourself rather than through a tool's built-in subagent isolation: that picks the path when the agent starts, so no marker can name it, and the gate asks on each of the builder's edits.
- Write the task's marker in `.averforge/active-tasks/` before delegating, with the worktree's absolute path (`git worktree list` shows it).
- When a builder returns, collect its changes as in Integration below and apply them to the main working tree one at a time, running the checks after each.
- Afterwards delete its marker and ask the user before removing the worktree: its changes stay uncommitted there, so git needs `git worktree remove --force <path>`. No commits are made in worktrees.

## Ready set
After each `done` event, run `averforge_check.py plan-check --next`. It prints, per plan, the `todo` tasks whose Depends are all `done`: one parallel group at a time (while tasks are in progress, only their group may add tasks; a task with no group runs alone), and never more than four in progress. Start those; when it prints `none ready`, wait for the tasks in progress.

## Pause and resume
- When the user asks to pause a task, let its builder finish or stop it, set the task's Status to `paused`, keep its worktree and its `active-tasks/` marker (a task in the main tree gives up `.averforge/active-task`, which holds one task at a time), and record `paused`. Resume by setting it back to `running` with a fresh marker and recording `resumed`. `paused` is outside the fingerprint, so the approval holds.
- The user steers through you, never by messaging a builder. A change of scope is a plan revision, approved again.

## Integration
- Apply finished worktrees to the main working tree in Depends order, one at a time: `git -C <worktree> add -N .` (so new files, the new tests among them, are in the diff), `git -C <worktree> diff <Base>`, then `git apply --3way`, then the checks, then record `integrated`. Compare the applied file list with the builder's report.
- On a conflict, or checks failing after an apply, stop: undo that apply (`git restore` the paths it touched), set the task to `blocked`, and ask the user. Never resolve a conflict by dropping either side's change.

## Event log: `.averforge/events.jsonl`

```
{"time": "2026-12-01T14:02:11+00:00", "type": "started", "plan": ".averforge/plans/2026-12-01-booking.md", "task": "T2", "model": "sonnet"}
```

- One JSON object per line, appended by the coordinator with `averforge_check.py event <type> --plan <p> --task <ID> [--model m] [--note text]`; the time comes from the clock. In Claude Code agents can't write `.averforge/`; elsewhere that is a rule.
- Types: `started`, `review`, `fix`, `done`, `blocked`, `failed`, `retried`, `reassigned`, `paused`, `resumed`, `integrated`. Record the builder's model on `started`, `fix`, `retried` and `reassigned`.
- `plan-check` fails a line that isn't JSON, an unknown type, a task not in its plan, or a time before the line above.
- It is the coordinator's record of what happened, never proof that a check passed: `Check:` lines are.

## When a builder fails

- A builder that times out, crashes or returns nothing counts as one fix round (rule 5). Record `failed`, then `retried`.
- Reassign only to the same role in a fresh context, with the same brief, and record `reassigned`. The task keeps its marker, its Files and its fix-round count.
- `plan-check` warns about a task left `running` with no fresh marker.

## Reviewer models

- `Review models:` under `## Setup` in `state.md` (optional) names a model per reviewer, for example `code-reviewer opus, security-reviewer opus`. Pass them to the review workflow as `models`; other tools set them in the agent's own settings.
- Record each reviewer's model on the summary's `Review:` line: `code-reviewer pass (opus)`. `report` warns when a task's builder (from the event log) and a reviewer ran on the same model.
