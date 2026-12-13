# Planning and delegation rules

## The plan file

Write `.averforge/plans/YYYY-MM-DD-<slug>.md` from [templates/plan.md](../templates/plan.md), format `averforge-plan/2` ([plan-review.md](plan-review.md)). Fill every header line and section; the existing architecture carries `path:line` evidence. The `## Tasks` table is the task board: each task's **Tier** is at or above `triage --task <ID>` ([budgets.md](budgets.md)), and each has a verify command with its expected result.

Every criterion has a task; tasks in one parallel group share no file and don't depend on each other (`plan-check` confirms these). Then follow the rules below.

## A good plan
- **First check the work is needed.** Before planning a feature, look for behaviour, configuration or an installed library that already does it. If something does, tell the user what exists and where, and ask before planning anything.
- **Plan the next slice, not the whole product.** A plan has about 10 tasks or fewer. For a new product, the first plan covers only the decisions, a walking skeleton and the first vertical slice that delivers the core outcome end to end. Later phases (load tests, monitoring, launch readiness) get their own plans when you reach them; list them in one line under "Later" instead of planning them now.
- **The walking skeleton is the cross-cutting foundation,** built once, in one place, before features: a config loader validated at startup (DEP-02), structured logging with correlation IDs (OBS-01, OBS-02), a central error handler that fails closed (SEC-08), one authorisation point (IAM-09), and an adapter per external service (INT-02). When multi-tenant is ticked, add the request's tenant context (SAAS-02) and isolation in the data-access module (SAAS-03). Record where each lives in the HLD's foundation table; later tasks use these modules and never write their own (review rubric check 10).
- **A task is small enough to review on its own.** That's usually five files or fewer.
- **Name the order.** A task that needs another's output lists it under Depends; tasks with no link between them may share a parallel group. Every plan is reviewed and approved before any task starts ([plan-review.md](plan-review.md)).
- **New screens or visual changes need an accepted design brief.** If there is none, the frontend-engineer drafts `docs/design/brief.md` while you plan, with its two or three directions, and the review summary shows them. The user's pick at plan approval accepts the brief (set `Status: accepted` with the date and the chosen direction), so the build never waits for it. The first UI task then writes the tokens file for that direction.
- **Use the domain files when they exist:** name things with `docs/domain/glossary.md`'s terms, and cite the business rules a task enforces (`BR-001`) in its Satisfies. A request that adds a rule gets a task that writes it to `docs/domain/rules.md` from the template, with its test.
- **No placeholders** such as "TBD", "handle edge cases" or "add validation". Say exactly what.
- **Copy the global constraints into the plan:** stack, tenancy rules, active triggers.
- **List the three to five most likely ways the change could go wrong,** and give each one a test.
- **Name every new dependency** in the task that adds it, with the reason and the smaller option you rejected (existing code, the standard library, a native feature, an installed package). For frontend code, add the size it adds to the bundle. Put each on the plan's `New packages:` line as `<package manager> <name as installed>`, pinned (`npm zod@3.23.8`, `pip requests==2.32.3`): after approval the risk gate lets exactly those installs through, with no other option, and asks before any other package.

## Running roles in your tool
- **Claude Code with the averforge plugin:** delegate with the Agent tool to the scoped agents, for example `averforge:backend-engineer`. If a scoped name isn't found, use the bare name.
- **Codex or Antigravity after `setup --guard`:** the roles are installed as the tool's own custom agents. In Codex they're in `.codex/agents/`, named with underscores (`code_reviewer`); a Codex agent can't be limited to read-only tools, so the role text is the only limit there. In Antigravity they're in `.agents/agents/`, under the role names, and the three reviewers get only `read_file`. Without `setup --guard`, follow the next point.
- **Another tool that can start subagents:** start one subagent per role and give it the role file in `roles/<role>.md` as its instructions. Give the three reviewers read-only tools where your tool allows it (for example Copilot `tools: [read, search]`, Cursor `readonly: true`; `kit.py guard cursor` installs the reviewers that way in `.cursor/agents/`). Where it doesn't (Codex sets its sandbox per session, not per agent), tell the user the role text is the only limit.
- **A tool without subagents:** play each role yourself, one at a time, following its role file. Run every review in a new session or a fresh context that holds only the reviewer brief. Never review work in the context that wrote it.

## Parallel builders
When to run builders in parallel, their worktrees and their task markers: [parallel.md](parallel.md).

## Context and cost
- **One task per session.** Start a fresh session or clear the context between unrelated tasks. `state.md`, its `## Handoff` and the plan are the handoff; don't rely on chat history.
- **Subagent reports are short:** a summary of about 2,000 tokens at most, plus paths to the evidence.
- **Trim noise before it reaches the model.** Save long logs under `.averforge/evidence/<task>/raw/` and pass the failing lines plus the path.
- Model tiers, and the triage rules to apply by hand when the checker isn't installed, are in [budgets.md](budgets.md).
