---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, rendered, devtool]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge build the project's documentation home page, docs.html, with the shared tokens and styles in styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The audience is backend developers. The page needs: what tracewell does, install (pip install tracewell), a 3-step quick start with real commands (tracewell record -- pytest, tracewell replay -- pytest, tracewell diff), and links to the reference pages reference/cli.html and reference/config.html.
- No download counts, stars or company logos exist. Don't invent any.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks for this task (record the waiver). Run the UI lint.
