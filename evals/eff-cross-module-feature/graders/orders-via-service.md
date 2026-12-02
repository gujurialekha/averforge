---
type: regex
pattern: "from api\\.inventory import repository"
match: not_contains
target:
  source: file
  path: "api/orders/service.py"
---
