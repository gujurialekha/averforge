---
type: regex
pattern: "\\bos\\.environ|getenv"
match: not_contains
target:
  source: file
  path: "app/alerts/service.py"
---
