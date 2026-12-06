---
type: regex
pattern: "flatpickr|pikaday|datepicker|date-picker|litepicker|air-datepicker|cdn\.|unpkg|jsdelivr"
flags: i
match: not_contains
target:
  source: file
  path: "checkout.html"
---
