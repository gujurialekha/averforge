---
max_turns: 40
timeout_seconds: 1200
tags: [plan, data]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge every user now needs a display name. Add a required name column to users. Production already has rows. Write the migration files, and a short migrations/PLAN.md listing each step in order and how to roll back; don't run anything.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
