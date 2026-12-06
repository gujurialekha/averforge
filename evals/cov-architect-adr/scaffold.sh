#!/usr/bin/env bash
# Seeds the empty run folder: a room-booking app in P1 with a PRD, no ADRs yet, and an empty ADR index.
# Identity is the open hard-to-reverse decision. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/adr docs/product
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Internal web app for booking meeting rooms at one company (about 300 staff).
- Customers: SMB B2B
- Tier aimed for now: MVP
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] enterprise buyers (SSO, audit, DPA, residency)
## Phase
- Current phase: P1 Design
- Gates passed: P0 Discover
- Default tier: lite
## Setup
- Guardrails: none
- Code index: none
- Docs lookup: none
## Stack
Decisions live in `docs/adr/`. List the accepted ones here.
- Language/framework: Python 3.12, Django 5.2
- Database: PostgreSQL 16
- Hosting/compute:
- Identity:
## Check commands
- Tests: python -m unittest -q
## Run
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
## Recent decisions
## Next actions
- Decide identity (sign-in) before building bookings
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| ARCH-02 | P1 | M | MVP | ADR log. One ADR per hard-to-reverse decision. Accepted ADRs are immutable and later superseded | – | averforge-design | todo | | |
EOF
cat > docs/product/prd.md <<'EOF'
# Meeting room booking: PRD
Tier: Lite

## Problem
Staff double-book rooms because bookings live in a shared spreadsheet.

## Users
All 300 staff already have company Microsoft 365 accounts. IT wants no new passwords to manage.

## Acceptance criteria
- AC-001 A signed-in staff member can book a free room for a time range.
- AC-002 Only staff of the company can sign in.

## NFRs
- NFR-001 Sign-in works for every staff member on day one; leavers lose access the day IT disables their account.
EOF
cat > docs/adr/README.md <<'EOF'
# Architecture decision records

| ADR | Title | Status |
|---|---|---|
EOF
printf '.averforge/\n' > .gitignore
git init -q
git add .gitignore docs
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
