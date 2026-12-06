---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, rendered, dashboard]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge build the shift dashboard, dashboard.html, using data from data.js (window.SHIFT), with the shared tokens and styles in styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- Shift leads check it on a desktop monitor all shift and on a phone on the floor. They need: orders picked against the target, orders at risk of missing the 18:00 truck, and pickers' rates.
- The data in data.js is the whole API for this task; when SHIFT.atRisk is empty the at-risk table needs an empty state, and when SHIFT is missing an error state.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks for this task (record the waiver). Run the UI lint.
