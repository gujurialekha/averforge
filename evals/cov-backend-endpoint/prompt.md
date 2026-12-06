---
max_turns: 50
timeout_seconds: 1200
tags: [coverage-2.0, api]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add create_note to src/notes/api.py. It receives the parsed JSON body of POST /notes as a dict with a required `text` field, stores the note with src/notes/store.py and returns it.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The check command is recorded in .averforge/state.md.
