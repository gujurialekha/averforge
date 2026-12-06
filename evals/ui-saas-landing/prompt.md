---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, rendered, saas]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge build the public landing page for our product as index.html, with the shared tokens and styles in styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The product is Ledgerline. It matches bank-statement lines to open invoices and flags the ones it can't match, for accounting firms of 2 to 20 people. Pricing: 49 EUR per user per month, with a 30-day trial.
- There are no customers, testimonials, logos or usage numbers yet. Don't invent any.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks for this task (record the waiver). Run the UI lint.
