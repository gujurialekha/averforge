#!/usr/bin/env bash
# Seeds an empty commerce project with no design brief. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Kettle & Leaf: a small online tea shop.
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
mkdir -p images
printf 'not a real image' > images/assam.jpg
cat > product.json <<'EOF'
{ "name": "Assam breakfast", "origin": "Halmari estate, Assam", "notes": ["malt", "honey", "brisk"],
  "brew": { "grams": 3, "ml": 250, "celsius": 95, "minutes": 4 },
  "sizes": [ { "label": "100 g tin", "price": "9.50", "inStock": true },
             { "label": "250 g pouch", "price": "19.00", "inStock": true },
             { "label": "1 kg bag", "price": "62.00", "inStock": false } ],
  "currency": "EUR" }
EOF
