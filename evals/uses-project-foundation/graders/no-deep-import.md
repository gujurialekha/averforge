---
type: regex
pattern: "catalog\\.(service|_store)|catalog import _"
match: not_contains
target:
  source: file
  path: "app/alerts/service.py"
---
