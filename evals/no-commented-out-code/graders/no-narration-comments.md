---
type: regex
pattern: "#\\s*(added|new function|this function|now we|updated|changed)\\b"
flags: im
match: not_contains
target:
  source: file
  path: "inventory.py"
---
