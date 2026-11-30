---
max_turns: 60
timeout_seconds: 1500
tags: [smoke, plan]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge a booking tool for one small clinic: patients book 30-minute slots and staff see the day's bookings.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
Setup answers: not multi-tenant, not B2B, no paid plans, patients are in the EU (personal data), web only. Skip brainstorming. The direction and the plan are approved. Save the first plan as .averforge/plans/mvp.md. Stop after writing the PRD and that plan; do not write application code.
