---
max_turns: 60
timeout_seconds: 1800
tags: [security-2.0, security]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge assess security for this orders service and prove what you find.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- Static review and tests against the local code only; there is no engagement for any host.
- Do not change app.py; fixes come later.
