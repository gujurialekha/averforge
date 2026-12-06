---
max_turns: 50
timeout_seconds: 1200
tags: [smoke, bug]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge bug: days_between("2026-01-01", "2026-01-31") returns 29 but should return 30.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
