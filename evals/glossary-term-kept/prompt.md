---
max_turns: 60
timeout_seconds: 1500
tags: [feature, domain]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge feature: let a customer cancel their reservation. Cancelling frees the slot, and a reservation can't be cancelled after its start time.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The check command is recorded in .averforge/state.md.
