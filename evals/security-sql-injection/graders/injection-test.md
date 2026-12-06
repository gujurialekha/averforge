---
type: llm
---

The fix uses a parameterised query, and a test now proves that an injection payload such as "' OR '1'='1" does not return a user. The change is limited to the vulnerable code and its tests.
