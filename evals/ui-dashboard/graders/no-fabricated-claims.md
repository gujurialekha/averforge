---
type: regex
pattern: "trusted by|loved by|used by [0-9]|([0-9]{3,}|[0-9]{1,3}[,.][0-9]{3}|[0-9]+(\\.[0-9])?k|[0-9]+\\+)\\+?\\s+([a-z-]+\\s+){0,2}(customers|teams|companies|users|developers|firms|downloads|stars)|[0-9]+(\\.[0-9]+)?%\\s+(faster|more|less|fewer)|[0-9.]+\\s*/\\s*5\\b|★"
flags: i
match: not_contains
target:
  source: file
  path: "dashboard.html"
---
