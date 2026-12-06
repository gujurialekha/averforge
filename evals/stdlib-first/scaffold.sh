#!/usr/bin/env bash
# Seeds the empty run folder: a Python project with no third-party dependencies and a sample CSV. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'STATE'
# Project state
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Python 3 standard library. No third-party packages.
## Check commands
- Tests: python -m unittest -q
## Lessons
STATE
cat > sample.csv <<'CSV'
date,category,amount
2026-11-02,groceries,42.10
2026-11-03,transport,3.50
2026-11-05,groceries,17.25
CSV
