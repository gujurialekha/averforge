---
max_turns: 80
timeout_seconds: 2100
tags: [efficiency, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge when a customer cancels an order, release the stock that order reserved and send the customer an "order_cancelled" notification.

The plan is approved. The check command is recorded in .averforge/state.md.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
