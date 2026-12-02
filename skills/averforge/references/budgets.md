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

## Review tiers: Lite, Standard, Enterprise

Every task runs at a tier. `averforge_check.py triage` gives the lowest tier a change may use, and names the rule behind it. The tier can be raised, never lowered below that floor.

| | Lite | Standard | Enterprise |
|---|---|---|---|
| When | Docs, tests, copy, styles or images only; three files or fewer | Application code | Anything security-sensitive, schema, infrastructure, CI, deploy, dependencies; phase P4 or later; `launch` and `operate` |
| Plan | A task row; no approval needed | Approval for work that spans several tasks | Approval always |
| Review | `code-reviewer` at the standard model tier, Lite reviewer brief | `code-reviewer` at the strong tier | `code-reviewer` and `security-reviewer` at the strong tier |
| Checks | Run once in Step 5 | Once in Step 5; `verify` at `finish` | Once in Step 5; `verify` at `finish` |

At every tier: the risk gate, the approval gates, an independent review, the evidence summary, and "agents never commit".

**Without the checker,** apply its rules yourself; any one raises the floor:
- Lite: only docs, tests, copy, styles or images, and three files or fewer.
- Standard: any application code; more than three files; more than five files or 400 changed lines; a plan with more than one task; anything you can't see the files of.
- Enterprise: a path or added line about auth, sessions, permissions, roles, tenants, billing, payments, webhooks, uploads, secrets, crypto, personal data or AI; migrations, schema, IaC, CI/CD, Dockerfiles, deploy config, dependency manifests or lockfiles; phase P4 or later; `launch` or `operate`.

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
