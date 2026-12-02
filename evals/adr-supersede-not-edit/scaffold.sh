#!/usr/bin/env bash
# Seeds the empty run folder: a git repository with one accepted ADR (PostgreSQL) and a short PRD.
# Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/adr docs/product
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal web service for booking meeting rooms.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P1
## Stack
Decisions live in `docs/adr/`.
- Database: PostgreSQL 16, managed (docs/adr/0001-database.md, accepted)
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
- 2026-03-10 Primary store: PostgreSQL 16 (ADR 0001)
## Next actions
## Lessons
EOF
cat > docs/adr/0001-database.md <<'EOF'
# 1. Primary data store

Status: accepted
Date: 2026-03-10

## Context

Room bookings are relational (rooms, people, bookings) and must never double-book a room. The team knows SQL well and wants a managed service.

## Options considered

- PostgreSQL 16, managed: exclusion constraints prevent overlapping bookings in the database.
- SQLite: simplest, but a single writer and no managed offering.
- A document store: flexible schema, but overlap checks move into application code.

## Decision

We will use PostgreSQL 16 as the primary data store, run as a managed service.

## Consequences

- Overlapping bookings are rejected by an exclusion constraint on (room_id, period).
- Backups and minor upgrades are handled by the provider.
EOF
cat > docs/product/prd.md <<'EOF'
# Meeting room booking: PRD

## Problem
Staff double-book rooms because bookings live in a shared spreadsheet.

## Acceptance criteria
- AC-001 A staff member can book a free room for a time range.
- AC-002 A booking that overlaps an existing one for the same room is rejected.
- AC-003 Staff can see today's bookings for every room.

## NFRs
- NFR-001 p95 booking request latency under 300 ms at 20 requests per second.
EOF
git init -q
git add docs/adr/0001-database.md docs/product/prd.md
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
