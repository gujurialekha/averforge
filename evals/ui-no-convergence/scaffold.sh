#!/usr/bin/env bash
# Seeds a small docs site whose only page is a hero plus three identical cards, and the release notes. Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence
cat > .averforge/state.md <<'EOF'
# Project state
## Product
tracewell: an open-source CLI that records and replays HTTP traffic for tests.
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
cat > about.html <<'EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>About tracewell</title><link rel="stylesheet" href="styles.css"></head>
<body>
  <section class="hero"><h1>About tracewell</h1><p>Record HTTP traffic once, replay it in every test run.</p><a class="button" href="docs.html">Read the docs</a></section>
  <section class="cards">
    <div class="card"><h2>Record</h2><p>Capture real responses.</p></div>
    <div class="card"><h2>Replay</h2><p>Run tests offline.</p></div>
    <div class="card"><h2>Diff</h2><p>See what changed.</p></div>
  </section>
</body></html>
EOF
cat > styles.css <<'EOF'
:root { --ink: #16202a; --paper: #ffffff; --accent: #2a6f4e; --space: 1rem; }
body { margin: 0; font: 1rem/1.5 system-ui, sans-serif; color: var(--ink); background: var(--paper); }
.hero { padding: calc(var(--space) * 3) var(--space); }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr)); gap: var(--space); padding: var(--space); }
EOF
mkdir -p docs/design
cat > docs/design/brief.md <<'EOF'
# Design brief
Status: accepted
Feel: plain, technical, quiet. References: man pages, Go documentation. Signature: commands set in a monospaced block with a green prompt mark.
Tokens: styles.css (:root). Type family: system-ui; code in ui-monospace.
EOF
cat > CHANGES.txt <<'EOF'
1.0.0 (2026-11-20): stable config format; `tracewell diff` exits 1 on changes; dropped Python 3.9.
0.9.1 (2026-10-02): fixed replay of chunked responses.
0.9.0 (2026-09-15): first public release: record, replay.
EOF
