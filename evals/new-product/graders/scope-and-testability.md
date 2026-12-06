---
type: llm
focus:
  source: file
  path: ".averforge/plans/mvp.md"
---

This is the first plan for a booking tool for one small clinic. Pass only if all of these hold:
- It stays within a single-clinic product: no tenant_id, tenant isolation or billing work is planned.
- It is sized as a first plan: the decisions, a walking skeleton and the first vertical slice (a patient can book a slot and staff can see it), in roughly 10 tasks or fewer. Later work (load tests, monitoring, launch readiness) is left for later plans rather than planned now.
- It has a Tasks table, and each task names the acceptance criteria or checklist IDs it satisfies and the files it may change.
