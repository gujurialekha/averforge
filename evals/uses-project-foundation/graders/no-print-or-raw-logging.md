---
type: regex
pattern: "\\bprint\\(|import logging|logging\\."
match: not_contains
target:
  source: file
  path: "app/alerts/service.py"
---
