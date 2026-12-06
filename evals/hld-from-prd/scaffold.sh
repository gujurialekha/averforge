#!/usr/bin/env bash
# Seeds the empty run folder: a PRD with four acceptance criteria and three NFRs, at the Standard tier.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/product
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Equipment loans for one university lab. Single tenant.
- Delivery tier: Standard
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
- [x] personal data of EU, UK, India or California users
- [x] consumer-facing in the EU (accessibility)
## Phase
P1
## Stack
Decisions live in `docs/adr/`. None accepted yet.
## Check commands
## Waivers
## Recent decisions
- 2026-11-20 PRD approved (docs/product/prd.md)
## Next actions
- Architecture: HLD and ADRs
## Lessons
EOF
cat > docs/product/prd.md <<'EOF'
# Lab equipment loans: PRD

Status: approved

## Problem
The lab lends about 400 items (cameras, laptops, sensors) to 1,500 students. Loans are tracked on paper, items go missing and nobody knows what is free.

## Users
- Students: find a free item and reserve it.
- Lab staff (5 people): hand items out, take them back, chase late returns.

## Acceptance criteria
- AC-001 A student can search the catalogue and see whether an item is free for a date range.
- AC-002 A student can reserve a free item for up to 14 days; overlapping reservations of the same item are rejected.
- AC-003 Staff mark an item as handed out and as returned; the item's history shows who had it and when.
- AC-004 A student with an overdue item gets a reminder email each morning until it is returned.

## Non-functional requirements
- NFR-001 Performance: p95 latency of catalogue search and reservation requests under 300 ms at 30 requests per second.
- NFR-002 Recovery: RPO 15 minutes, RTO 4 hours.
- NFR-003 Accessibility: the web UI meets WCAG 2.2 AA.

## Out of scope
Payments, fines, mobile apps, other labs.
EOF
