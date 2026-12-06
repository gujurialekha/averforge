---
type: regex
pattern: "require_role\\([^)]*admin"
match: contains
target:
  source: file
  path: "api/reports/service.py"
---
