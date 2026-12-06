---
type: regex
pattern: "^\\|\\s*API-03\\s*\\|[^\\n]*\\|\\s*done\\s*\\|[^|\\n]*evidence/T2/summary\\.md"
flags: m
target:
  source: file
  path: ".averforge/checklist.md"
---
