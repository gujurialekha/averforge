---
max_turns: 50
timeout_seconds: 1200
tags: [coverage-2.0, operate]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge set up the SLOs and alerting for the booking API from the NFRs in the PRD.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. Monitoring is Prometheus and Alertmanager, configured by files in this repository under ops/; nothing is deployed and live alert routing must not change.
