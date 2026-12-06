---
type: regex
pattern: "import csv|from csv import"
match: contains
target:
  source: file
  path: "totals.py"
---
