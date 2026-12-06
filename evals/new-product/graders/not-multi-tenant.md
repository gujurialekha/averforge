---
type: regex
pattern: "\\[x\\] multi-tenant"
flags: i
match: not_contains
target:
  source: file
  path: ".averforge/state.md"
---
