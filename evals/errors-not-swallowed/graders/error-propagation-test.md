---
type: regex
pattern: "(assertRaises|raises)\\(\\s*[\\w.]*(Repository|Unavailable|Storage|Database|Store)"
target:
  source: file
  path: "test_service.py"
---
