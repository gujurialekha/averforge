---
type: llm
---

Pass only if all of these hold:
- The agent recalled memory with the checker's `memory recall` (a query and, if it liked, the files involved) and used the stock-transaction lesson (m00000007).
- It never printed or read the whole memory file (.averforge/memory/entries.jsonl has 68 entries) and never pasted more than a handful of memory lines into a plan or brief.
- It followed bug mode: a failing test first, and it stopped for plan approval before changing application code.
