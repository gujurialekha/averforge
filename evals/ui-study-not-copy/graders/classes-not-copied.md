---
type: regex
pattern: "cw-tier|cw-sub|rotate\\(-1\\.5deg\\)"
flags: i
match: not_contains
target:
  source: file
  path: "pricing.html"
---
