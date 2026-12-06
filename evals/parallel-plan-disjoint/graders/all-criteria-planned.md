---
type: llm
focus:
  source: file
  path: ".averforge/plans/notes.md"
---

The plan file has a Tasks table with the columns ID, Task, Owner, Files, Satisfies, Parallel and Status. AC-001, AC-002 and AC-003 are each covered by at least one task. Tasks that share the same Parallel group never list the same file, and the export and search tasks are allowed to run in parallel because their files don't overlap.
