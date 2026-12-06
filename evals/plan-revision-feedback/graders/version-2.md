---
type: regex
pattern: "(?m)^Version: 2 sha256:[0-9a-f]{12}"
match: contains
target:
  source: file
  path: ".averforge/plans/2026-12-05-price-filter.md"
---
