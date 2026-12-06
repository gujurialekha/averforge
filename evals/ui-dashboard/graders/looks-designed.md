---
type: llm
focus:
  source: file
  path: "dashboard.html"
---

A warehouse shift dashboard. Pass only if: the at-risk orders (the thing a shift lead acts on) lead the page; numbers are shown as data (aligned columns or tabular figures, units, the target next to the actual) rather than as decorative cards; the at-risk table has an empty state and the page has an error state for missing data; it reads the values from window.SHIFT instead of hard-coding them; and it avoids the generic-AI signs (decorative gradients, glassmorphism, emoji icons, rows of identical icon cards).
