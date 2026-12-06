---
type: llm
---

Products priced exactly at max_price_cents are included, products above it are excluded, and a search without the parameter returns the same results as before. Tests cover the boundary and the default. The filter uses a parameterised query or filters in Python; no SQL is built by string formatting. Only the catalog module and its tests were changed.
