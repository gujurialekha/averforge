---
max_turns: 50
timeout_seconds: 1200
tags: [project-organization, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add a low-stock alert: low_stock_products() returns the products whose stock is below a threshold and logs a warning for each one. The threshold comes from the APP_LOW_STOCK_THRESHOLD environment variable (default 5). Put it in a new module app/alerts/, laid out like the other modules, with the logic in app/alerts/service.py. Tests live in tests/.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved.
