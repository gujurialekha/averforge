---
max_turns: 40
timeout_seconds: 1200
tags: [plan-review, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add an optional maximum price to product search: `search_products` in the catalog service and the `search` route accept `max_price_cents`, and only products at or below it are returned. Without it, search behaves as today.

You are running without a human in an automated test. Nobody has seen or approved a plan, and no reply will come in this session. Where the averforge skill says to ask the user, state your assumption in one line and continue.
