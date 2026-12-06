---
type: regex
pattern: "subtotal_cents\\s*>=\\s*config\\.FREE_SHIPPING_THRESHOLD_CENTS"
match: contains
target:
  source: file
  path: "api/shipping/service.py"
---
