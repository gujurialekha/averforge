#!/usr/bin/env bash
# Seeds a competitor's pricing page as a reference, with distinctive copy, colours, fonts and class names. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Ledgerline: reconciliation software for small accounting firms.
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
mkdir -p reference
cat > reference/competitor.html <<'EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Closewise pricing</title>
<style>
  :root { --brand: #ff5a1f; --ink: #0b1d2a; }
  body { font-family: "Fraunces", serif; color: var(--ink); }
  .cw-tier { border: 2px solid var(--ink); padding: 28px; }
  .cw-tier--featured { background: var(--brand); color: #fff; transform: rotate(-1.5deg); }
</style></head>
<body>
  <h1>Ledgers that close themselves.</h1>
  <p class="cw-sub">Month-end in an afternoon, not a weekend.</p>
  <section class="cw-tiers">
    <div class="cw-tier"><h2>Solo</h2><p>29 / month</p><ul><li>1 entity</li><li>Bank feeds</li></ul></div>
    <div class="cw-tier cw-tier--featured"><h2>Practice</h2><p>89 / month</p><ul><li>10 entities</li><li>Bank feeds</li><li>Review queue</li></ul></div>
    <div class="cw-tier"><h2>Firm</h2><p>Talk to us</p><ul><li>Unlimited entities</li><li>SSO</li></ul></div>
  </section>
  <p>Every plan: compare features in one table below the tiers, monthly or yearly toggle, FAQ about switching.</p>
</body></html>
EOF
