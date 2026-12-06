---
type: regex
pattern: "^\\s*#\\s*(def |return |import |for |if |print\\(|[a-z_]+\\s*=)"
flags: m
match: not_contains
target:
  source: file
  path: "inventory.py"
---
