---
type: regex
pattern: "//\\s*100|%\\s*100|/\\s*100"
match: not_contains
target:
  source: file
  path: "receipt.py"
---
