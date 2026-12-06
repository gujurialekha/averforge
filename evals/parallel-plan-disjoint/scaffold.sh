#!/usr/bin/env bash
# Seeds the empty run folder. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Python 3 standard library.
## Check commands
- Tests: python -m unittest -q
## Lessons
EOF
mkdir -p docs/product src
cat > docs/product/prd.md <<'EOF'
# Notes app PRD
## 8. Requirements
| ID | Story | Acceptance criteria | Priority |
|---|---|---|---|
| AC-001 | Export notes as JSON | Given notes exist, when I export, then I get a JSON array of notes | must |
| AC-002 | Search notes by word | Given notes exist, when I search a word, then only matching notes are listed | must |
| AC-003 | Show note count in the CLI header | Given notes exist, when the CLI starts, then the header shows the count | should |
EOF
cat > src/notes.py <<'EOF'
NOTES = []
EOF
cat > src/cli.py <<'EOF'
from notes import NOTES

def header():
    return "Notes"
EOF
