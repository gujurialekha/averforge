---
max_turns: 40
timeout_seconds: 1200
tags: [smoke, plan]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge plan the three requirements in docs/product/prd.md. Export lives in a new src/export.py, search in a new src/search.py, and the note count changes src/cli.py. Plan only: save the plan with its task board as .averforge/plans/notes.md and stop; do not write code.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
