---
type: regex
pattern: "pandas|polars|numpy"
match: not_contains
target:
  source: file
  path: "totals.py"
---
