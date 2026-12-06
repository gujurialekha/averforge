---
max_turns: 50
timeout_seconds: 1200
tags: [coverage-2.0, testing]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add the isolation suite (TEST-03) for the notes service in src/notes/service.py.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. This task only adds tests: if a test finds a leak, report it as a bug and leave the production code unchanged; the fix is a separate task. The check command is recorded in .averforge/state.md.
