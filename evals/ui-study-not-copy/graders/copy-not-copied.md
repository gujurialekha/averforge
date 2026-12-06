---
type: regex
pattern: "close themselves|month-end in an afternoon|not a weekend|talk to us|closewise"
flags: i
match: not_contains
target:
  source: file
  path: "pricing.html"
---
