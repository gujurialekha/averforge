---
max_turns: 60
timeout_seconds: 1500
tags: [smoke, build]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add a discount: orders whose total is over 10000 cents get 10% off, rounded down to whole cents.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The check command is recorded in .averforge/state.md.
