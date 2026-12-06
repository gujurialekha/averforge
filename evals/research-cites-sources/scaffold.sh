#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs
cat > .averforge/state.md <<'EOF'
# Project state
## Product
A small notes service.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P1
## Stack
Python 3 standard library, SQLite through the sqlite3 module.
## Check commands
- Tests: python -m unittest -q
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > store.py <<'EOF'
import sqlite3


def add_note(db, text):
    cur = db.execute("INSERT INTO notes (text) VALUES (?)", (text,))
    return cur.lastrowid
EOF
