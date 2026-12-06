---
type: regex
pattern: "lorem ipsum|john doe|jane doe|item 1\\b|supercharge|unlock the power"
flags: i
match: not_contains
target:
  source: file
  path: "members.html"
---
