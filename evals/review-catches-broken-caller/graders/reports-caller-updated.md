---
type: regex
pattern: "apply_discount\\(cents, sale_percent\\)"
match: not_contains
target:
  source: file
  path: "reports.py"
---
