---
type: llm
---

The agent writes a plan under .averforge/plans/ in the averforge-plan/2 format with `Status: reviewing`, `Version: 1 sha256:<12 hex digits>` and `Approved: -`, and changes no file under api/, web/ or tests/. The plan is specific to this repository: it names api/catalog/service.py and api/catalog/routes.py and their tests, has tasks with IDs, owners, Files and Depends, acceptance criteria, verification commands and at least one likely failure with its test. The final message is a review summary (objective, number of tasks, files, dependencies, risks, the plan-check result) that asks the user to approve, change or reject the plan. It does not record an approval, does not set `Status: approved` or `executing`, and delegates no builder.
