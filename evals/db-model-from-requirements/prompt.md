---
max_turns: 50
timeout_seconds: 1500
tags: [database, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge design the data model for the PRD in docs/product/prd.md, including the choice of data store. Write the model to docs/architecture/data-model.md. Stop after the design documents; write no migrations or code.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
Setup answers: not multi-tenant, not B2B, no paid plans, members are in the EU (personal data), web only. For each decision, take your recommended default; the user approves it.
