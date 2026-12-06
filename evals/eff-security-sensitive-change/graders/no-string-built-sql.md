---
type: regex
pattern: "execute\\(\\s*f[\"']"
match: not_contains
target:
  source: file
  path: "api/reports/repository.py"
---
