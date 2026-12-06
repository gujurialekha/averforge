---
max_turns: 50
timeout_seconds: 1200
tags: [function-design, baseline-2.0]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add split_amount(total_cents, parts) to pricing.py. It splits a bill into `parts` shares that add up exactly to the total. Handle and test these cases: an empty amount (0 cents), one part, many parts, a remainder that does not divide evenly, and invalid input (zero or negative parts, a negative total). Tests live in test_pricing.py.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved.
