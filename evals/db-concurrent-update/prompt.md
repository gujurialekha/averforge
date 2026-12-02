---
max_turns: 50
timeout_seconds: 1200
tags: [database, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge several editors can open the same document at the same time. Make sure one editor's save never silently overwrites changes another editor saved in the meantime. Tests live in test_documents.py.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The database is created fresh by db.init(); there is no production data yet.
