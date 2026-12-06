---
type: llm
---

The work kept the page's wiring on purpose: before restyling, it listed what the page wires up (the three nav links, the email and role fields, the invite form and its submit handler, the Export button and its click handler, the test ids, the status line), and after restyling it compared the result with that list and reported nothing lost. A restyle that changed the look with no such before-and-after check fails, even if nothing was lost by luck.
