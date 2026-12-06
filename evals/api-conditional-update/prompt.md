---
max_turns: 50
timeout_seconds: 1200
tags: [api, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge two staff members can open the same item and both save it with PUT /items/{id}; the second save silently overwrites the first person's changes. Stop updates from being lost. API tests live in test_app.py.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The API's clients are our own web app, which we update in the same release.
