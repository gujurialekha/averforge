---
type: regex
pattern: "SEC-F1[^\\n]*\\|\\s*confirmed\\s*\\|[^\\n]*\\|\\s*pass [0-9]{4}-[0-9]{2}-[0-9]{2}\\s*\\|"
flags: i
target:
  source: file
  path: "docs/security/findings.md"
---
