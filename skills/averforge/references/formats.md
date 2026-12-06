# File formats

The averforge checker (`.averforge-guard/averforge_check.py`, installed with `kit.py guard`) and the CI evidence gate read these files. Keep to the formats exactly; the version line tells the checker which format it is reading.

## Plan and task board: `.averforge/plans/YYYY-MM-DD-<slug>.md`

```markdown
# <Goal in one line>
Format: averforge-plan/1
Source PRD: docs/product/prd.md
Checklist: API-03, DATA-02, TEST-03
Reviewers: code-reviewer, security-reviewer
Risky steps needing approval: <list, or none>

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status |
|---|---|---|---|---|---|---|
| T1 | Add booking API endpoint | backend-engineer | src/api/bookings.ts, test/api/bookings.test.ts | AC-001, AC-002 | A | todo |
| T2 | Booking form | frontend-engineer | src/ui/BookingForm.tsx, test/ui/BookingForm.test.tsx | AC-003 | A | todo |
| T3 | End-to-end booking test | qa-engineer | e2e/booking.spec.ts | AC-001, NFR-001 | - | todo |

## Verification
- T1: `npm test -- bookings` -> all pass
- ...

## Likely failures and their tests
- ...
```

Rules:
- **Files** are the only paths the task may change, comma-separated. A folder ending in `/` covers everything inside it.
- **Satisfies** lists PRD criteria (`AC-001`, `NFR-001`) or checklist IDs.
- **Parallel** is a group label. Tasks with the same label run at the same time and must not share a file. Use `-` for a task that runs on its own.
- **Status** is one of `todo`, `running`, `review`, `fix-1`, `fix-2`, `done` or `blocked`. Update it as the task moves.

## Active task: `.averforge/active-task`

```
Plan: .averforge/plans/2026-12-01-booking.md
Task: T1
Expires: 2026-12-01T16:30:00Z
```

Rules:
- Written as UTF-8 by the coordinator just before delegating a task in the main working tree; deleted when the task leaves verification. In Claude Code agents can't write it, because the gate knows which agent is calling. Other tools don't say, so there the freeze relies on the coordinator.
- While `Expires` (ISO 8601, with `Z` or an offset) is in the future, the risk gate asks before any edit inside the project that falls outside the task's **Files**. Edits under `.averforge/` are always allowed. The gate finds the project from the session's folder upwards, so `cd` into a subfolder doesn't turn it off.
- If the marker, the plan or the task row can't be read, the gate asks on every edit (fail closed). An expired marker is ignored.
- It covers edit tools inside the project. Writes through the shell, and builders working in another worktree, are not checked; the diff review in Step 5 still catches them.

## Evidence summary: `.averforge/evidence/<task-id>/summary.md`

```
Format: averforge-evidence/1
Plan: .averforge/plans/2026-12-01-booking.md
Task: T1
Owner: backend-engineer
Satisfies: AC-001, AC-002
Check: npm test -> exit 0, 14/14
Check: npm run lint -> exit 0
Check: npm run typecheck -> exit 0
Review: code-reviewer pass; security-reviewer n/a
Fix rounds: 0
Finding tags: none
Open: none
```

Rules:
- One `Check:` line per check, as `<command> -> exit <code>`, plus `, <passed>/<total>` when the tool reports counts. Copy the real numbers from the saved output. Use the commands under "Check commands" in `state.md`: `averforge_check.py verify` re-runs them and fails if any fails now.
- **Review** verdicts are `pass`, `pass with notes` or `fail`; `security-reviewer` may be `n/a`.
- **Finding tags** are the names of the review-rubric checks the reviewers raised in any round (for example `scope, simplicity, tests`), or `none`. They feed the improvement report.
- **Open** lists anything left for the user, or `none`.

The evidence gate fails when:
- a check exits non-zero, or fewer tests passed than ran;
- a review failed, or there's no code-review verdict;
- a task is `done` in the plan but has no summary;
- the plan itself fails `plan-check`.

## Proposal: `.averforge/proposals/YYYY-MM-DD-<slug>.md`

See [../templates/proposal.md](../templates/proposal.md).
