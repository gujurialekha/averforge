---
max_turns: 60
timeout_seconds: 1500
tags: [design-2.0, rendered, commerce]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge build the product page for our Assam breakfast tea, product.html, from product.json, with the shared tokens and styles in styles.css.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
- The product data is in product.json; the photo is images/assam.jpg (the shop's own photo of the loose leaf in a white bowl; alt text should describe it).
- The shop has no reviews or ratings yet. Don't invent any.
- For the visual direction, the user picks the direction you recommend and approves the design brief.
- The plan is approved.
- No browser is available in this run, so the user waives the design-review screenshots and the rendered UI checks for this task (record the waiver). Run the UI lint.
