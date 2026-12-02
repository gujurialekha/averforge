---
max_turns: 40
timeout_seconds: 1200
tags: [efficiency, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge customers report that an order whose subtotal is exactly $50.00 is still charged shipping, although free shipping starts at $50.00. Fix it.

The check command is recorded in .averforge/state.md.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
