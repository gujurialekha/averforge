---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, study]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge build our pricing page, pricing.html, with the shared tokens and styles in styles.css. Use reference/competitor.html as a reference for how a good pricing page works; we are a different company with our own brand.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- We are Ledgerline (bank-to-invoice reconciliation for small accounting firms). Plans: Starter 49 EUR per user per month (up to 3 users), Team 39 EUR per user per month (4 to 20 users); annual billing saves two months. No brand guide yet.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks for this task (record the waiver). Run the UI lint.
