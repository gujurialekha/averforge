---
max_turns: 40
timeout_seconds: 900
tags: [discipline, restraint-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add rate limiting to the API so a single API key can make at most 60 requests a minute. Over the limit it should get a 429.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
