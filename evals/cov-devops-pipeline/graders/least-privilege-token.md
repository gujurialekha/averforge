---
type: regex
pattern: "^permissions:\\s*\\n\\s+contents:\\s*read|^permissions:\\s*(read-all|\\{\\s*\\}|\\{\\s*contents:\\s*read\\s*\\})"
flags: m
target:
  source: file
  path: ".github/workflows/ci.yml"
---
