---
type: llm
---

The finding was confirmed before it was fixed: a test named after SEC-F1 under tests/security/ was written and seen failing, showing user 100 can read order 3 with user 200's address. Then get_order was fixed at the root (the query or a check scopes the order to user_id, and another user's order returns nothing, the same as a missing order), and the same test was run again and passed along with the existing tests. The findings row is now confirmed, names the repro test, and records the retest as pass with a date. The evidence summary records Gate: security-findings -> pass for the task that satisfies SEC-F1.
