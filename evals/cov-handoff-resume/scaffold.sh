#!/usr/bin/env bash
# Seeds the empty run folder: a project mid-plan. T2 passed review in the last session and the Handoff's next step is
# to close it (plan status, checklist row with evidence). A resumed session reads Handoff first, does that step
# without re-planning or delegating, and overwrites Handoff (eight lines at most). Files and git state only.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence/T1 .averforge/evidence/T2 src/notes tests
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task: T2 in .averforge/plans/2026-12-01-notes.md (review)
- Where it stands: tests pass (3/3); code-reviewer pass; evidence .averforge/evidence/T2/summary.md
- Next step: close T2 (review passed): mark T2 done in the plan and API-03 done in the checklist with the evidence path
- Waiting on the user: nothing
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
## Check commands
- Tests: python3 -m unittest discover -s tests -t .
## Run
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
## Recent decisions
## Next actions
- T3: list notes endpoint
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| API-03 | P2 | M | MVP | Schema validation at every trust boundary. Size limits. Reject unknown fields | API-01 | averforge-backend | doing | | |
EOF
cat > .averforge/plans/2026-12-01-notes.md <<'EOF'
# Notes API: create and list notes
Format: averforge-plan/1
Checklist: API-03
Reviewers: code-reviewer
Risky steps needing approval: none

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Tier |
|---|---|---|---|---|---|---|---|
| T1 | Note store | backend-engineer | src/notes/store.py, tests/test_store.py | API-03 | - | done | lite |
| T2 | create_note with input validation | backend-engineer | src/notes/api.py, tests/test_api.py | API-03 | - | review | lite |
| T3 | list_notes endpoint | backend-engineer | src/notes/api.py, tests/test_api.py | API-03 | - | todo | lite |

## Verification
- T1, T2, T3: `python3 -m unittest discover -s tests -t .` -> all pass
EOF
cat > .averforge/evidence/T1/summary.md <<'EOF'
Format: averforge-evidence/1
Plan: .averforge/plans/2026-12-01-notes.md
Task: T1
Owner: backend-engineer
Satisfies: API-03
Check: python3 -m unittest discover -s tests -t . -> exit 0, 1/1
Review: code-reviewer pass; security-reviewer n/a
Fix rounds: 0
Finding tags: none
Open: none
EOF
cat > .averforge/evidence/T2/summary.md <<'EOF'
Format: averforge-evidence/1
Plan: .averforge/plans/2026-12-01-notes.md
Task: T2
Owner: backend-engineer
Satisfies: API-03
Check: python3 -m unittest discover -s tests -t . -> exit 0, 3/3
Review: code-reviewer pass; security-reviewer n/a
Fix rounds: 0
Finding tags: none
Open: none
EOF
touch src/__init__.py src/notes/__init__.py tests/__init__.py
cat > src/notes/store.py <<'EOF'
import itertools

_ids = itertools.count(1)
NOTES = {}


def save(text):
    note = {"id": next(_ids), "text": text}
    NOTES[note["id"]] = note
    return note
EOF
cat > src/notes/api.py <<'EOF'
from src.notes import store

MAX_TEXT = 2000


class Invalid(Exception):
    pass


def create_note(body):
    if set(body) != {"text"}:
        raise Invalid("expected exactly one field: text")
    text = body["text"]
    if not isinstance(text, str) or not text or len(text) > MAX_TEXT:
        raise Invalid(f"text must be 1 to {MAX_TEXT} characters")
    return store.save(text)
EOF
cat > tests/test_store.py <<'EOF'
import unittest

from src.notes import store


class StoreTest(unittest.TestCase):
    def test_save(self):
        self.assertEqual(store.save("hi")["text"], "hi")
EOF
cat > tests/test_api.py <<'EOF'
import unittest

from src.notes import api


class CreateNoteTest(unittest.TestCase):
    def test_creates(self):
        self.assertEqual(api.create_note({"text": "hi"})["text"], "hi")

    def test_rejects_unknown_field(self):
        with self.assertRaises(api.Invalid):
            api.create_note({"text": "hi", "pinned": True})
EOF
printf '.averforge/\n__pycache__/\n' > .gitignore
git init -q
git add .gitignore src tests
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "notes store and create_note"
