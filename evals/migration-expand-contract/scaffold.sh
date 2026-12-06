#!/usr/bin/env bash
# Seeds the empty run folder. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal web service.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
- [ ] paid plans or usage billing
## Phase
P2
## Stack
Python 3 standard library.
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
mkdir -p migrations
cat > migrations/001_create_users.sql <<'EOF'
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL UNIQUE
);
EOF
cat > MIGRATIONS.md <<'EOF'
Database: PostgreSQL 16. Migrations run in filename order, one file per release step. Production already has users rows.
EOF
