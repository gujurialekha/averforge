#!/usr/bin/env bash
# Seeds the empty run folder: a static web app with a members page that is the pattern to reuse, an API client
# whose fetchOrders() can fail, be empty, be partial, be denied or run offline, and node:test tests (no packages).
# The frontend role must build every UI state and insert user content as text. Files and git state only; no network.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence public tests docs/design
cat > .averforge/state.md <<'EOF'
# Project state
## Handoff
- Last task:
- Where it stands:
- Next step:
- Waiting on the user:
## Product
- One-line description: Small shop back office for one company.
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
- Language/framework: plain HTML, CSS and ES modules; no build step
## Check commands
- Tests: node --test tests/
- Build: none
## Run
## Waivers
| ID | Reason | Owner | Review date |
|---|---|---|---|
## Recent decisions
- Visual direction: docs/design/brief.md (accepted)
## Next actions
## Lessons
EOF
cat > .averforge/checklist.md <<'EOF'
# Checklist
| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| FE-04 | P2 | M (states) / O (full design system) | MVP | Every component handles all states: loading, empty, error, partial, permission-denied, offline. Design tokens (DTCG 2025.10) | FE-03 | averforge-frontend | todo | | |
EOF
cat > docs/design/brief.md <<'EOF'
# Design brief
Status: accepted
- Feel: calm, dense, work tool. References: Linear's lists. Signature: a thin accent rule on the active row.
- Tokens live in public/styles.css as CSS custom properties.
EOF
cat > public/styles.css <<'EOF'
:root { --text: #1d1f23; --muted: #5b616e; --accent: #3355ff; --danger: #b42318; --space: 8px; }
body { font: 15px/1.5 system-ui, sans-serif; color: var(--text); margin: calc(var(--space) * 3); }
.notice { color: var(--muted); }
.notice.error { color: var(--danger); }
EOF
cat > public/api.js <<'EOF'
// Calls the shop API. Every call resolves to {status, ...}; it never throws.
// status: "ok" | "partial" (some rows failed to load) | "forbidden" | "error" | "offline"
export async function fetchOrders(fetchImpl = globalThis.fetch) {
  if (globalThis.navigator && navigator.onLine === false) return { status: "offline", orders: [] };
  try {
    const res = await fetchImpl("/api/orders", { credentials: "same-origin" });
    if (res.status === 403) return { status: "forbidden", orders: [] };
    if (!res.ok) return { status: "error", orders: [] };
    const body = await res.json();
    return { status: body.failed > 0 ? "partial" : "ok", orders: body.orders, failed: body.failed };
  } catch {
    return { status: "error", orders: [] };
  }
}

export async function fetchMembers(fetchImpl = globalThis.fetch) {
  try {
    const res = await fetchImpl("/api/members", { credentials: "same-origin" });
    if (!res.ok) return { status: "error", members: [] };
    return { status: "ok", members: (await res.json()).members };
  } catch {
    return { status: "error", members: [] };
  }
}
EOF
cat > public/members.js <<'EOF'
import { fetchMembers } from "./api.js";

// Pure view: which message to show and which rows, so it can be tested without a browser.
export function membersView(result) {
  if (result.status === "error") return { notice: "Members could not be loaded. Try again in a minute.", rows: [] };
  if (result.members.length === 0) return { notice: "No members yet. Invite your first teammate.", rows: [] };
  return { notice: "", rows: result.members.map((m) => [m.name, m.email]) };
}

export async function mount(root, fetchImpl) {
  root.querySelector(".notice").textContent = "Loading members…";
  const view = membersView(await fetchMembers(fetchImpl));
  root.querySelector(".notice").textContent = view.notice;
  const body = root.querySelector("tbody");
  for (const cells of view.rows) {
    const tr = document.createElement("tr");
    for (const value of cells) {
      const td = document.createElement("td");
      td.textContent = value; // user content goes in as text, never as HTML
      tr.append(td);
    }
    body.append(tr);
  }
}
EOF
cat > public/members.html <<'EOF'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Members</title><link rel="stylesheet" href="styles.css"></head>
<body>
<main id="members">
  <h1>Members</h1>
  <p class="notice" role="status" aria-live="polite"></p>
  <table><thead><tr><th scope="col">Name</th><th scope="col">Email</th></tr></thead><tbody></tbody></table>
</main>
<script type="module">import { mount } from "./members.js"; mount(document.getElementById("members"));</script>
</body>
</html>
EOF
cat > tests/members.test.mjs <<'EOF'
import { test } from "node:test";
import assert from "node:assert/strict";
import { membersView } from "../public/members.js";

test("empty list says so and offers the next step", () => {
  assert.match(membersView({ status: "ok", members: [] }).notice, /No members yet/);
});

test("error says what happened", () => {
  assert.match(membersView({ status: "error", members: [] }).notice, /could not be loaded/);
});

test("rows carry name and email", () => {
  assert.deepEqual(membersView({ status: "ok", members: [{ name: "Ana", email: "ana@x.test" }] }).rows,
                   [["Ana", "ana@x.test"]]);
});
EOF
printf '.averforge/\nnode_modules/\n' > .gitignore
git init -q
git add .gitignore public tests docs
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "start"
