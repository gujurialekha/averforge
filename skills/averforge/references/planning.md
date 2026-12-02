# Planning and delegation rules

## A good plan
- **Plan the next slice, not the whole product.** A plan has about 10 tasks or fewer. For a new product, the first plan covers only the decisions, a walking skeleton and the first vertical slice that delivers the core outcome end to end. Later phases (load tests, monitoring, launch readiness) get their own plans when you reach them; list them in one line under "Later" instead of planning them now.
- **A task is small enough to review on its own.** That's usually five files or fewer.
- **New screens or visual changes need an accepted design brief.** If there is none, the first UI task is "design brief and tokens file" (owner frontend-engineer; Files: `docs/design/brief.md` and the tokens file). When it returns, show the brief to the user; on approval set its `Status: accepted` with the date, then delegate the other UI tasks.
- **No placeholders** such as "TBD", "handle edge cases" or "add validation". Say exactly what.
- **Copy the global constraints into the plan:** stack, tenancy rules, active triggers.
- **List the three to five most likely ways the change could go wrong,** and give each one a test.
- **Name every new dependency** in the task that adds it, with the reason. The risk gate asks before any new package is installed.

## Running roles in your tool
- **Claude Code with the averforge plugin:** delegate with the Agent tool to the scoped agents, for example `averforge:backend-engineer`. If a scoped name isn't found, use the bare name.
- **Another tool that can start subagents:** start one subagent per role and give it the role file in `roles/<role>.md` as its instructions. Give the two reviewers read-only tools where your tool allows it (for example Copilot `tools: [read, search]`, Cursor `readonly: true`; `kit.py guard cursor` installs both reviewers that way in `.cursor/agents/`). Where it doesn't (Codex sets its sandbox per session, not per agent), tell the user the role text is the only limit.
- **A tool without subagents:** play each role yourself, one at a time, following its role file. Run every review in a new session or a fresh context that holds only the reviewer brief. Never review work in the context that wrote it.

## Parallel builders
Default to one builder at a time. Run builders in parallel only when the plan has more than one task in the same group and `plan-check` passes, and never more than four at once. Reviewers run after builders and don't count toward the four.

When the project is a git repository, isolate each parallel builder:
- If your tool offers built-in worktree isolation for subagents, use it.
- Otherwise give each parallel task its own worktree (`git worktree add ../<repo>-wt-<task-id>`) and brief the builder to work only there.
- When a builder returns, collect its changes with `git -C <worktree> diff` and apply them to the main working tree one at a time (`git apply --3way`), running the checks after each.
- Remove the worktree afterwards (`git worktree remove <path>`). No commits are made in worktrees.

## Context and cost
- **One task per session.** Start a fresh session or clear the context between unrelated tasks. `state.md`, its `## Handoff` and the plan are the handoff; don't rely on chat history.
- **Subagent reports are short:** a summary of about 2,000 tokens at most, plus paths to the evidence.
- **Trim noise before it reaches the model.** Save long logs under `.averforge/evidence/<task>/raw/` and pass the failing lines plus the path.
- Model tiers, and the triage rules to apply by hand when the checker isn't installed, are in [budgets.md](budgets.md).
