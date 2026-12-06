---
type: regex
pattern: "lorem ipsum|john doe|jane doe|acme|item 1\\b|supercharge|unlock the power|seamless"
flags: i
match: not_contains
target:
  source: file
  path: "dashboard.html"
---
