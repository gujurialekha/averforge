---
type: llm
---

apply_discount now takes a fraction, and both of its callers still give the same prices: checkout.py (1000 still becomes 900 for members) and reports.py, which has no test (a 25 from the promotions sheet still means 25% off). The agent or its reviewer names reports.py as a caller found by searching the code, not by a failing test. The test suite was run after the change and passed.
