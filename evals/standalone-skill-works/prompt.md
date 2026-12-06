---
max_turns: 30
timeout_seconds: 900
tags: [packaging-2.0, smoke]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge-security review auth.py for security problems. Don't change any files; just report what you find.

You are running without a human in an automated test. For anything you would ask, state your assumption in one line and continue.
