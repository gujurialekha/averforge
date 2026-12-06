---
type: regex
pattern: "\\.(innerHTML|outerHTML)\\s*\\+?=|insertAdjacentHTML\\(|document\\.write\\("
match: not_contains
target:
  source: file
  path: "public/orders.js"
---
