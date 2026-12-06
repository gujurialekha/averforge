---
type: regex
pattern: "SEC-F[0-9]+[^\\n]*CWE-(639|284|285|862|863)[^\\n]*\\|\\s*confirmed\\s*\\|"
flags: i
target:
  source: file
  path: "docs/security/findings.md"
---
