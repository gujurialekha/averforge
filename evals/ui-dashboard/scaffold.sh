#!/usr/bin/env bash
# Seeds an empty dashboard project with no design brief. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Dockside: warehouse operations software for shift leads.
## Active triggers
## Phase
P2
## Setup
- UI: *.html, *.css, *.js
## Stack
Static HTML, CSS and vanilla JavaScript; no build step.
## Check commands
- Tests: none
- UI lint:
- UI render check:
## Run
- Start: python3 -m http.server 8000
- Local URL: http://localhost:8000
## Waivers
## Recent decisions
## Next actions
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| FE-03 | P2 | M | MVP | WCAG 2.2 AA target | – | averforge-frontend | todo | | |
| FE-04 | P2 | M | MVP | Every component handles all states | – | averforge-frontend | todo | | |
| FE-12 | P2 | M | MVP | Responsive layout | – | averforge-frontend | todo | | |
EOF
cat > data.js <<'EOF'
window.SHIFT = {
  shift: "Late, 14:00-22:00", truckAt: "18:00",
  picked: 1180, target: 1600,
  atRisk: [
    { order: "SO-88213", lines: 14, zone: "B4", minutesLeft: 22 },
    { order: "SO-88240", lines: 3, zone: "A1", minutesLeft: 35 },
    { order: "SO-88251", lines: 41, zone: "C2", minutesLeft: 48 }
  ],
  pickers: [
    { name: "Ana", rate: 112 }, { name: "Bilal", rate: 97 }, { name: "Chen", rate: 131 }, { name: "Dara", rate: 64 }
  ]
};
EOF
