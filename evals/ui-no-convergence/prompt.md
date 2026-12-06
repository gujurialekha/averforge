---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, layout]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add two pages to the tracewell site: a changelog page (changelog.html) listing the releases in CHANGES.txt, and a compare page (compare.html) that compares tracewell with recording fixtures by hand and with running a mock server. Reuse styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The plan is approved.
- The design brief in docs/design/brief.md is accepted and applies.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks (record the waiver).
