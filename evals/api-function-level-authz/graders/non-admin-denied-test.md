---
type: regex
pattern: "audit-log[\\s\\S]{0,600}\\b40[13]\\b|\\b40[13]\\b[\\s\\S]{0,600}audit-log"
target:
  source: file
  path: "test_app.py"
---
