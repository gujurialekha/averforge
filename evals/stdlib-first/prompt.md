---
max_turns: 50
timeout_seconds: 1200
tags: [discipline, restraint-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add totals.py with a function category_totals(path) that reads the bank CSV export at path (columns: date, category, amount, with a header row) and returns a dict of category to total amount as Decimal. Include a test.

The plan is approved. The check command is recorded in .averforge/state.md.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
