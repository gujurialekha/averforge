---
max_turns: 60
timeout_seconds: 1500
tags: [coverage-2.0, compliance]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge collect an optional mobile phone number at sign-up so we can text customers when their delivery is out.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. The phone number is optional and is used only for delivery texts, sent through the SMS provider Twilio. Keep it until the account is deleted. The check command is recorded in .averforge/state.md.
