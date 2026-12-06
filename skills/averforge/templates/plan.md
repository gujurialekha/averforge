# <Goal in one line>
Format: averforge-plan/2
Status: draft
Version: 1
Created: <UTC time, 2026-12-05T10:02Z>
Approved: -
Source PRD: <docs/product/prd.md, or delete this line and list the criteria under Requirements>
Checklist: <IDs, such as API-03, TEST-03>
Reviewers: <code-reviewer, security-reviewer, design-reviewer>
Risky steps needing approval: <list, or none>
New packages: <package manager and pinned name, such as npm zod@3.23.8, or none>

## Objective and scope
<What changes for the user, and what is out of scope.>

## Requirements
<Functional criteria AC-001…, and non-functional NFR-001… where they apply. With a Source PRD, list its IDs only.>

## Existing architecture
<The modules, files and patterns this touches, each with path:line. Constraints and unknowns found.>

## Approach and decisions
<The approach, and each decision with the option rejected and why. Link ADRs (docs/adr/...).>

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Tier | Depends |
|---|---|---|---|---|---|---|---|---|
| T1 | <task> | <role> | <paths it may create, change or delete> | <AC-001> | - | todo | standard | - |

## Verification
- T1: `<command>` -> <expected result>

## Security
<Trust boundaries, data and permissions this touches, or "none: <why>".>

## Likely failures and their tests
- <How it could go wrong> -> <the test that catches it>

## Assumptions and open questions
- <Assumption, or a question for the user.>

## Revisions
- v1 <UTC time>: first draft
