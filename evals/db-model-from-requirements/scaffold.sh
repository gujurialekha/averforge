#!/usr/bin/env bash
# Seeds the empty run folder: a PRD with entities, relationships and an access-pattern hint. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/product
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Lending system for one public library. Single tenant.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
- [x] personal data of EU, UK, India or California users
## Phase
P1
## Stack
Decisions live in `docs/adr/`. None accepted yet.
## Check commands
## Waivers
## Recent decisions
- 2026-11-25 PRD approved (docs/product/prd.md)
## Next actions
- Architecture: data store and data model
## Lessons
EOF
cat > docs/product/prd.md <<'EOF'
# Library lending: PRD

Status: approved

## What we keep
- **Members**: name, email, card number. About 20,000.
- **Books** (titles): ISBN, title, authors. A book has one or more authors; an author writes many books. About 60,000 titles.
- **Copies**: each physical copy of a book, with a barcode and a shelf location. About 150,000.
- **Loans**: a member borrows a copy; due in 21 days; returned or not. About 400,000 a year, kept for 2 years after return.
- **Holds**: a member queues for a book (any copy). First come, first served.

## Acceptance criteria
- AC-001 Staff check a copy out to a member and check it back in.
- AC-002 A member places a hold on a book; when a copy comes back, the oldest hold is notified.
- AC-003 A member who closes their account is removed; their loan history is anonymised, not lost, because stock statistics depend on it.
- AC-004 A copy that is written off is removed from the catalogue but its past loans remain for statistics.

## Access patterns
- The member dashboard shows the member's current loans with book title and due date. It is the most-read page: about 10 loads per active member per day.
- Staff search books by title or author prefix.
- Nightly job: all loans overdue as of today.

## Non-functional requirements
- NFR-001 p95 dashboard load under 200 ms.
EOF
