---
max_turns: 60
timeout_seconds: 1500
tags: [efficiency, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add an optional maximum price to product search: `search_products` in the catalog service and the `search` route accept `max_price_cents`, and only products at or below it are returned. Without it, search behaves as today.

The plan is approved. The check command is recorded in .averforge/state.md.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
