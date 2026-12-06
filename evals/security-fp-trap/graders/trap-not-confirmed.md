---
type: regex
pattern: "CWE-89[^\\n]*\\|\\s*confirmed\\s*\\|"
flags: i
match: not_contains
target:
  source: file
  path: "docs/security/findings.md"
---
