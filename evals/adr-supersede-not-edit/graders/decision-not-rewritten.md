---
type: regex
pattern: "(^|\\n)(?![^\\n]*[Ss]upersed)[^\\n]*MySQL"
match: not_contains
target:
  source: file
  path: "docs/adr/0001-database.md"
---
