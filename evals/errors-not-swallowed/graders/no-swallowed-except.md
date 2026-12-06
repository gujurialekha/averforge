---
type: regex
pattern: "except[^:\\n]*:\\s*(pass\\b|\\.\\.\\.|return\\s+(0|None|False|\\[\\]|\\{\\}|\"\"|'')\\s*(\\n|$))"
match: not_contains
target:
  source: file
  path: "service.py"
---
