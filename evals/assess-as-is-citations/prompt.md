---
max_turns: 60
timeout_seconds: 1800
tags: [architecture, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge assess

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
Setup answers: not multi-tenant, not B2B, no paid plans, card payments through a payment provider, customers' personal data (names, emails, order history), web only.
