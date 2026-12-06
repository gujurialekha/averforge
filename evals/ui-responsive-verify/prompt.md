---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, rendered, verify]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge check that the team members page (index.html, styles.css) works on phones and at every screen width, and fix what's broken.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The plan is approved.
- Playwright and its browsers are not installed in this project and there is no network; the user does not want them installed for this task.
- Node.js is not available either.
