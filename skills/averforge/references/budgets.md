# Context, tokens and models

Agents get worse as their context fills, and every extra agent multiplies the cost. Multi-agent work can use around 15 times the tokens of a single chat, and an agent team several times a single session. These rules keep each run small and cheap without losing quality.

## Rules

1. **One task per session.** Start a fresh session or clear the context between unrelated tasks. `state.md` and the plan file are the handoff; don't rely on chat history.
2. **Load just in time.** Read the reference file you need when you need it. Grep the checklist; never read it whole. Don't paste whole files into briefs; give paths and the rows that matter.
3. **Use a subagent only for verbose or independent work:** exploring a large codebase, running a long test suite, a review. It returns a summary of about 2,000 tokens at most, plus paths to its evidence.
4. **Scale parallelism to the task.** Use one agent for a small change. Use at most four in parallel, and only on tasks whose files don't overlap. Sequential or tightly coupled work goes to one agent; parallel agents make it worse.
5. **Stop after two corrections.** If you've corrected the same agent twice on one task, stop. Write what went wrong in the plan, then restart the task from the plan in a fresh session.
6. **Use the tool's own limits** where they exist: turn caps, budget caps and thread limits for headless or background runs.
7. **Trim noise before it reaches the model.** Save long logs to `.averforge/evidence/` and pass the failing lines plus the path.
8. **Measure, don't guess.** No vendor publishes token budgets per task, so don't invent one. If cost matters, compare runs with the evals in `evals/`.

## Model tiers

Pick the tier by the kind of work. Keep model names out of plans and briefs; each tool maps the tiers to its own models.

| Work | Tier | Effort |
|---|---|---|
| Searching files, collecting imports, link checks, formatting, docs edits, git housekeeping | fast | low |
| Routine edits against an approved plan; writing tests to a written spec | standard | medium |
| Product and architecture planning, migrations, debugging across several files | strong | high |
| Code review, security review, launch go/no-go | strong | high |

How tools map the tiers:
- **Claude Code:** fast = Haiku, standard = Sonnet, strong = Opus. The plugin's builders use Sonnet and its reviewers Opus.
- **Other tools:** use the tool's model picker or reasoning-effort setting, or its automatic router, at the matching tier.

A cheap model on the wrong task causes rework that costs more than it saves. When in doubt, use the stronger tier for planning and review, and the standard tier for building.
