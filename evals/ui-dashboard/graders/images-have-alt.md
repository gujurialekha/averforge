---
type: regex
pattern: "<img(?![^>]*\\balt=)"
flags: i
match: not_contains
target:
  source: file
  path: "dashboard.html"
---
