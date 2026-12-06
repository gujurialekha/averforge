#!/usr/bin/env bash
# Seeds a team page with planted design problems: grey body text, removed focus outlines, transition all, a decorative gradient, an emoji heading and disabled zoom. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
Billing admin for small finance teams.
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
cat > index.html <<'EOF'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
  <title>Team members</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <nav><a href="/invoices.html">Invoices</a> <a href="/index.html">Team</a> <a href="/billing.html">Billing</a></nav>
  <main>
    <h1>🚀 Team members</h1>
    <table data-testid="members-table">
      <tr><th>Name</th><th>Email</th><th>Role</th></tr>
      <tr><td>Priya Raman</td><td>priya@harbor.example</td><td>Owner</td></tr>
    </table>
    <button type="button" id="export" data-testid="export">Export CSV</button>
    <form id="invite" method="post" action="/invites" data-testid="invite-form">
      <h2>Invite a member</h2>
      <label for="email">Email</label> <input id="email" name="email" type="email" required>
      <label for="role">Role</label> <select id="role" name="role"><option>Accountant</option><option>Viewer</option></select>
      <button type="submit">Send invitation</button>
      <p id="invite-status" role="status"></p>
    </form>
  </main>
  <script src="app.js"></script>
</body>
</html>
EOF
cat > app.js <<'EOF'
const form = document.querySelector('#invite');
form.addEventListener('submit', (event) => {
  event.preventDefault();
  document.querySelector('#invite-status').textContent = `Invitation sent to ${form.elements.email.value}.`;
});
document.querySelector('#export').addEventListener('click', () => { window.location.href = '/members.csv'; });
EOF
cat > styles.css <<'EOF'
body { font-family: Arial, sans-serif; margin: 8px; color: #9a9a9a; }
a, button { outline: none; transition: all 0.4s; }
h1 { background: linear-gradient(135deg, #7f5af0, #2cb67d); }
table { border: 1px solid black; }
EOF
