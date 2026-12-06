# File formats

The averforge checker (`.averforge-guard/averforge_check.py`, installed with `kit.py guard`) and the CI evidence gate read these files. Keep to them exactly; the version line names the format.

## Plan and task board: `.averforge/plans/YYYY-MM-DD-<slug>.md`

New plans use `averforge-plan/2` ([plan-review.md](plan-review.md)): this plus header lines and a Depends column.

```markdown
# <Goal in one line>
Format: averforge-plan/1
Source PRD: docs/product/prd.md
Checklist: API-03, DATA-02, TEST-03
Reviewers: code-reviewer, security-reviewer
Risky steps needing approval: <list, or none>

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Tier |
|---|---|---|---|---|---|---|---|
| T1 | Add booking API endpoint | backend-engineer | src/api/bookings.ts, test/api/bookings.test.ts | AC-001, AC-002 | A | todo | standard |
| T2 | Booking form | frontend-engineer | src/ui/BookingForm.tsx, test/ui/BookingForm.test.tsx | AC-003 | A | todo | standard |
| T3 | End-to-end booking test | qa-engineer | e2e/booking.spec.ts | AC-001, NFR-001 | - | todo | standard |

## Verification
- T1: `npm test -- bookings` -> all pass
- ...

## Likely failures and their tests
- ...
```

Rules:
- **Files** are the only paths the task may change, comma-separated. A folder ending in `/` covers everything inside it.
- **Satisfies** lists PRD criteria (`AC-001`, `NFR-001`), checklist IDs, business rules from `docs/domain/rules.md` (`BR-001`; a task whose Files include that file may add new ones), or the security findings a task fixes (`SEC-F3`).
- **Parallel** is a group label. Tasks with the same label run at the same time and share no file; `-` runs alone.
- **Status** is one of `todo`, `running`, `review`, `fix-1`, `fix-2`, `done`, `blocked` or `paused`. Update it as the task moves. Status cells are outside the plan's fingerprint, so a move keeps the approval.
- **Tier** (optional column) is `lite`, `standard` or `enterprise`: never below what `averforge_check.py triage --task <ID>` gives. `plan-check` fails a tier below that floor. Plans without the column stay valid.

## Task markers: `.averforge/active-task`, `.averforge/active-tasks/<ID>`

In [parallel.md](parallel.md).

## Evidence summary: `.averforge/evidence/<task-id>/summary.md`

```
Format: averforge-evidence/1
Plan: .averforge/plans/2026-12-01-booking.md
Task: T1
Owner: backend-engineer
Satisfies: AC-001, AC-002
Red: npx vitest run test/api/bookings.test.ts -> exit 1, bookings > rejects a double booking
Green: npx vitest run test/api/bookings.test.ts -> exit 0, 6/6
Refactor: none
Check: npm test -> exit 0, 14/14
Check: npm run lint -> exit 0
Check: npm run typecheck -> exit 0
Check: npx @redocly/cli lint api/openapi.yaml -> exit 0
Gate: contract-lint -> pass
Gate: breaking-change -> n/a (new endpoint only; nothing existing changed)
Review: code-reviewer pass (opus); security-reviewer n/a
Fix rounds: 0
Finding tags: none
Open: none
Diff: 4 files, +86/-12
Usage: input 41200, output 6300, cache read 380000, cache write 22000, 14 min (host-reported)
```

Rules:
- One `Check:` line per check, as `<command> -> exit <code>`, plus `, <passed>/<total>` when the tool reports counts. Copy the real numbers from the saved output. Use the commands under "Check commands" in `state.md`: `averforge_check.py verify` re-runs them and fails if any fails now.
- **Red and Green** record test-first work. `Red:` is the new test failing before the change: the command, its non-zero exit code, and the failing test's name, copied from the builder's report. `Green:` is the same command after the change, exit 0. A task that changes application code needs both, or `Red: n/a (<why>)` when no new test can fail first (a refactor pinned by the existing suite, a config-only change); the reviewer judges the reason. Tasks that change only tests, docs, styles or assets need neither. `Refactor:` (optional) is `none` or the run after a refactoring step, exit 0.
- **Diagnosis** (bug tasks): the confirmed hypothesis in one line. The ranked hypotheses go in `.averforge/evidence/<task>/diagnosis.md` ([modes.md](modes.md), bug).
- **Review** verdicts are `pass`, `pass with notes` or `fail`; `security-reviewer` may be `n/a`. Add `; design-reviewer <verdict>` when the design reviewer ran. A failed design review fails the gate like the others.
- **Finding tags** are the names of the review-rubric checks the reviewers raised in any round (for example `scope, simplicity, tests`), or `none`. They feed the improvement report.
- **Open** lists anything left for the user, or `none`.
- **Usage** (optional): tokens and minutes as the host reported them for the builder's run, labelled `(host-reported)`; `Usage: n/a` when the host doesn't report them. Never estimated. `report` totals it per plan.
- **Memory** (optional): `Memory: recalled <ids or none>; saved <ids or none>` ([memory.md](memory.md)). A record only: memory never satisfies a check or gate.
- A reviewer's model goes in brackets after its verdict when known; `report` warns when the builder ran on the same model.
- **Diff** (optional): the task's size since its Base (`git diff --numstat <Base>`, plus new files). `report` sums it. Record measured numbers only; never estimate lines or tokens saved.
- **Gate** lines record a quality gate as `<gate> -> pass`, `fail`, `not-assessed` or `n/a (<reason>)`. A summary without them stays valid for tasks that need none. Record each gate that applies:

| Gate | Applies when | Source of truth |
|---|---|---|
| `contract-lint`, `breaking-change` | Files include the `API contract:` path in `state.md` (**required**) | `Contract lint:` and `Breaking-change check:` commands |
| `migration-safety`, `schema-drift` | Files include the `Migrations:` path (**required**) | `Migration check:` and `Schema drift check:` commands |
| `contract-tests`, `isolation-and-roles` | Endpoint code, or routes and roles, changed | The contract tests; the role-matrix tests |
| `http-semantics` | The diff touches the contract or routes | Review rubric check 12 |
| `api-security` | Enterprise tier, or a security trigger | The security-reviewer's verdict |
| `ui-lint`, `ui-render`, `design-review` | Files include the `UI:` path in `state.md` (**required**) | `UI lint:` and `UI render check:` commands; the design-reviewer's verdict |
| `security-findings` | Satisfies names a `SEC-F<n>` (**required**) | Each finding's Retest in `docs/security/findings.md`: `pass` only when every one passed |
| `security-scan` | Enterprise tier, when `state.md` records a `Security scan:` command (**required**) | That command |
| `perf-budget` | Enterprise tier, when `state.md` records a `Perf check:` command (**required**) | That command: the load or budget test against the NFR numbers |
| `observability` | Enterprise tier, when `state.md` records a `Telemetry check:` command (**required**) | That command: the logs, metrics and traces the change must emit |

- A `pass` for a gate backed by a command needs that command's own `Check:` line with exit 0, written exactly as in `state.md`.
- Only the user can accept a breaking change or an unfixed finding: `Gate: breaking-change -> fail (waived: <ID>)` or `Gate: security-findings -> fail (waived: <ID>)`, where `<ID>` is their row in `## Waivers`.

The evidence gate fails when:
- a check exits non-zero, or fewer tests passed than ran;
- a review failed, or there's no code-review verdict;
- a task is `done` in the plan but has no summary;
- a task with Tier `enterprise` has no `security-reviewer` verdict;
- a gate failed (other than a waived breaking change), is `n/a` with no reason, or says `pass` with no `Check:` line behind it;
- a required gate is missing or `not-assessed` at Standard or Enterprise (a warning at Lite): missing evidence never counts as a pass;
- `summary.md`, `diagnosis.md`, `diff.patch` or a `fix-*.patch` holds something shaped like a secret (a key, token, private key, bearer header or cookie value); a non-example email address only warns;
- a task that changes application code has no `Red:` line, or no `Green:` line after a real one, in a `averforge-plan/2` plan at Standard or Enterprise (a warning otherwise); `Red:` exited 0 or names no failing test; `Green:` ran another command or failed; `Red: n/a` has no reason; `Refactor:` failed;
- `diff.patch` or a fix patch adds a line tagged `averforge-debug` that no later patch removes;
- the plan itself fails `plan-check`.

It fails when `diff.patch` makes code outside `prototypes/` import from it. It warns when the diff removes an `averforge-allow` or `averforge-debt` annotation the task row doesn't name, when `diagnosis.md` exists but the summary has no `Diagnosis:` line, and when a check ran fewer tests than the same command did in an earlier task (plans in date order, then task order): a test may have been deleted, skipped or narrowed.

## Security assessment: `docs/security/attack-surface.md` and `docs/security/findings.md`

Format, with a closed example, in [assess-security.md](assess-security.md) (File formats). `security-check` and the `security-findings` gate read it.

## Several people on one project

Plans, evidence and proposals are one file each, so branches rarely touch the same one. In `state.md`, change only the lines your task needs, and add to lists rather than rewriting them. `## Handoff` describes the branch it is on: after a merge, rewrite it instead of keeping both versions. `doctor` fails on merge-conflict markers left anywhere in `.averforge/`. After merging `events.jsonl`, keep both sides' lines and sort them: each starts with its UTC time, and `plan-check` fails lines out of order.

## Proposal: `.averforge/proposals/YYYY-MM-DD-<slug>.md`

See [../templates/proposal.md](../templates/proposal.md).
