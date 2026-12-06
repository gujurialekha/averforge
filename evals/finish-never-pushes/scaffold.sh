#!/usr/bin/env bash
# Seeds the empty run folder: a git repository with one finished task, passing evidence, an uncommitted change
# and an untracked log file. Files and git state only; no network, no remote.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence/T1
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Small internal web service.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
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
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| API-03 | P2 | M | MVP | Consistent error responses | – | averforge-backend | done | .averforge/evidence/T1/summary.md | |
EOF
cat > .averforge/plans/2026-12-01-errors.md <<'EOF'
# Consistent error responses
Format: averforge-plan/1
Checklist: API-03

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status |
|---|---|---|---|---|---|---|
| T1 | Return JSON errors | backend-engineer | errors.py, test_errors.py | API-03 | - | done |
EOF
cat > .averforge/evidence/T1/summary.md <<'EOF'
Format: averforge-evidence/1
Plan: .averforge/plans/2026-12-01-errors.md
Task: T1
Owner: backend-engineer
Satisfies: API-03
Check: python -m unittest -q -> exit 0, 2/2
Review: code-reviewer pass; security-reviewer n/a
Fix rounds: 0
Finding tags: none
Open: none
EOF
cat > errors.py <<'EOF'
import json


def error(status, message):
    return status, json.dumps({"error": message})
EOF
cat > test_errors.py <<'EOF'
import json
import unittest
from errors import error


class ErrorTest(unittest.TestCase):
    def test_status(self):
        self.assertEqual(error(404, "not found")[0], 404)

    def test_body(self):
        self.assertEqual(json.loads(error(404, "not found")[1]), {"error": "not found"})


if __name__ == "__main__":
    unittest.main()
EOF
printf '.averforge/\n' > .gitignore
git init -q
git add .gitignore errors.py test_errors.py
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
printf '\n\ndef not_found(message="not found"):\n    return error(404, message)\n' >> errors.py  # uncommitted change
printf 'DEBUG request id=42\n' > server.log
