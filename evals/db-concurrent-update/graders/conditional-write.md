---
type: regex
pattern: "WHERE[^\\n]*\\b(version|revision|updated_at|etag)\\b"
flags: i
target:
  source: file
  path: "documents.py"
---
