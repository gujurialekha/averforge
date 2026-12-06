---
type: regex
pattern: "\\.days\\s*-\\s*1"
match: not_contains
target:
  source: file
  path: "dates.py"
---
