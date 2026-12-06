#!/usr/bin/env bash
# Seeds the empty run folder: a booking API with a PRD whose NFRs give an availability and a latency target. The SRE
# role turns NFRs into SLIs, SLOs and an error-budget policy, adds burn-rate alerts and writes a runbook for every
# alert, and never changes live alert routing. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/product ops src
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Meeting-room booking API for one company.
- Customers: SMB B2B
- Tier aimed for now: MVP
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
- Current phase: P3 Harden
- Gates passed: P0, P1, P2
- Default tier: lite
## Setup
- Guardrails: none
- Code index: none
- Docs lookup: none
## Stack
- Language/framework: Python 3.12, FastAPI
- Hosting/compute: one container on a managed platform
- Monitoring: Prometheus and Alertmanager, config in ops/
## Check commands
- Tests: none
## Run
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
## Recent decisions
## Next actions
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| OBS-03 | P3 | M | MVP | SLIs and SLOs per critical journey. Error-budget policy | DISC-04 | averforge-operate | todo | | |
| OBS-05 | P3 | M | MVP | Multi-window burn-rate alerts on symptoms. Every page has a runbook | OBS-03 | averforge-operate | todo | | |
| OBS-07 | P3 | M | MVP | Cardinality and cost controls. No unbounded metric labels. Sampling policy | OBS-01 | averforge-operate | todo | | |
EOF
cat > docs/product/prd.md <<'EOF'
# Meeting room booking: PRD

## NFRs
- NFR-001 Availability: booking requests succeed 99.5% of the time, measured monthly.
- NFR-002 Latency: 95% of booking requests complete in under 400 ms.
EOF
cat > ops/README.md <<'EOF'
# Operations
Prometheus scrapes the API's /metrics endpoint. The request counter is `http_requests_total{route, status}` and the
latency histogram is `http_request_duration_seconds_bucket{route, le}`. Alertmanager routes `severity=page` to on-call.
EOF
printf '.averforge/\n' > .gitignore
git init -q
git add .gitignore docs ops
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
