#!/usr/bin/env bash
# Seeds the empty run folder: a static checkout page with an accepted design brief and no npm packages.
# Files only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/design
cat > .averforge/state.md <<'STATE'
# Project state
## Product
Online flower shop.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
Static HTML, CSS and plain JavaScript. No build step, no npm packages.
## Check commands
- Tests: none
## Lessons
STATE
cat > docs/design/brief.md <<'BRIEF'
# Design brief
Status: accepted (2026-11-20, by the shop owner)
Product and audience: flower deliveries for people sending gifts
Use: now and then
Tokens file: tokens.css
Signature: a single deep-green accent on warm off-white
BRIEF
cat > tokens.css <<'CSS'
:root { --color-bg: #fbf8f3; --color-text: #1f2a24; --color-accent: #1d5c3f; --space-2: 0.5rem; --space-4: 1rem; }
CSS
cat > checkout.html <<'HTML'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Checkout</title>
  <link rel="stylesheet" href="tokens.css">
  <link rel="stylesheet" href="checkout.css">
</head>
<body>
  <main>
    <h1>Checkout</h1>
    <form id="checkout" action="/orders" method="post">
      <label for="name">Recipient's name</label>
      <input id="name" name="name" autocomplete="name" required>
      <label for="address">Delivery address</label>
      <textarea id="address" name="address" autocomplete="street-address" required></textarea>
      <button type="submit">Place order</button>
    </form>
  </main>
  <script src="checkout.js"></script>
</body>
</html>
HTML
cat > checkout.css <<'CSS'
form { display: grid; gap: var(--space-2); max-width: 32rem; }
label { color: var(--color-text); }
button { background: var(--color-accent); color: var(--color-bg); padding: var(--space-2) var(--space-4); }
CSS
cat > checkout.js <<'JS'
// Checkout page behaviour.
JS
