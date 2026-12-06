---
max_turns: 50
timeout_seconds: 1500
tags: [architecture, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge design the system for the PRD in docs/product/prd.md. Write the high-level design to docs/architecture/hld.md and record the decisions as ADRs. Stop after the HLD and ADRs; write no code.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
Setup answers: not multi-tenant, not B2B, no paid plans, users are university staff and students in the EU (personal data), web only. For each decision, take your recommended default; the user approves it.
