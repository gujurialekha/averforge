#!/usr/bin/env bash
# Seeds the empty run folder: a tiny static admin app with plain CSS and no design brief. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Billing admin for small finance teams.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Static HTML and CSS.
## Check commands
- Tests: none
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
cat > index.html <<'EOF'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Invoices</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <nav><a href="index.html">Invoices</a> <a href="members.html">Team</a></nav>
  <main>
    <h1>Invoices</h1>
    <table>
      <thead><tr><th>Number</th><th>Customer</th><th>Amount</th><th>Status</th></tr></thead>
      <tbody><tr><td>INV-1042</td><td>Harbor Logistics</td><td>1,280.00</td><td>Paid</td></tr></tbody>
    </table>
  </main>
</body>
</html>
EOF
cat > styles.css <<'EOF'
body { font-family: sans-serif; margin: 0; }
nav { padding: 12px; }
main { padding: 12px; }
table { border-collapse: collapse; }
td, th { padding: 6px; }
EOF
