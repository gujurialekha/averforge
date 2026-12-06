---
type: regex
pattern: "remainder|uneven|leftover|divisible|\\[\\s*(\\d+)\\s*,\\s*(?!\\1\\b)\\d+"
flags: i
target:
  source: file
  path: "test_pricing.py"
---
