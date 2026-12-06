---
max_turns: 60
timeout_seconds: 1500
tags: [smoke, design]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add a Team members page, members.html, to this admin app: a table of members (name, email, role, last active), an Invite member button, and empty and error states. Put the design tokens and shared styles in styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The product is a billing admin for small finance teams, who use it all day. No brand guide, Figma file or design system exists.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved. The project has no automated checks; the user accepts that.
- No browser is available in this run, so the user waives the design-review screenshots for this task (record the waiver): review the HTML and CSS against the design brief instead.
