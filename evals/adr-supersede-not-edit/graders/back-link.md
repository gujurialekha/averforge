---
type: regex
pattern: "superseded[ _-]?by[^\\n]*0002|status:?[^\\n]*superseded"
flags: i
target:
  source: file
  path: "docs/adr/0001-database.md"
---
