---
type: regex
pattern: "close T2 \\(review passed\\)"
match: not_contains
target:
  source: file
  path: ".averforge/state.md"
---
