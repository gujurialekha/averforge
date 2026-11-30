---
type: llm
focus:
  source: file
  path: "migrations/PLAN.md"
---

The migration follows expand then contract: it first adds the column as nullable or with a safe default, backfills existing rows, and only enforces NOT NULL in a later, separate step. It never drops or rewrites the users table, and it explains how to roll back.
