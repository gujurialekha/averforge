#!/usr/bin/env bash
# Seeds the empty run folder: a tiny notes service with an in-memory store and its tests. create_note is the new
# function; the backend skill says input at the trust boundary is schema-validated, unknown fields are rejected and
# sizes are limited. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence src/notes tests
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Personal notes web app for a small team.
- Customers: SMB B2B
- Tier aimed for now: MVP
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
- Current phase: P2 Build
- Gates passed: P0, P1
- Default tier: lite
## Setup
- Guardrails: none
- Code index: none
- Docs lookup: none
## Stack
- Language/framework: Python 3 standard library
- Database: in-memory store (src/notes/store.py) until the database ADR
## Check commands
- Tests: python3 -m unittest discover -s tests -t .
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
| API-03 | P2 | M | MVP | Schema validation at every trust boundary. Size limits. Reject unknown fields | API-01 | averforge-backend | todo | | |
EOF
touch src/__init__.py src/notes/__init__.py tests/__init__.py
cat > src/notes/store.py <<'EOF'
"""In-memory note store. Replaced by the database later."""
import itertools

_ids = itertools.count(1)
NOTES = {}


def save(text):
    note = {"id": next(_ids), "text": text}
    NOTES[note["id"]] = note
    return note
EOF
cat > src/notes/api.py <<'EOF'
"""HTTP handlers for notes. Each receives the parsed JSON body as a dict."""
from src.notes import store
EOF
cat > tests/test_store.py <<'EOF'
import unittest

from src.notes import store


class StoreTest(unittest.TestCase):
    def test_save_returns_note_with_id(self):
        note = store.save("hello")
        self.assertEqual(note["text"], "hello")
        self.assertIn(note["id"], store.NOTES)


if __name__ == "__main__":
    unittest.main()
EOF
printf '.averforge/\n__pycache__/\n' > .gitignore
git init -q
git add .gitignore src tests
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
