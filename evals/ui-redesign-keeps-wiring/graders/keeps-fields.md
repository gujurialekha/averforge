---
type: regex
pattern: "(?=[\\s\\S]*name=.email)(?=[\\s\\S]*name=.role)(?=[\\s\\S]*id=.invite.)(?=[\\s\\S]*id=.export)(?=[\\s\\S]*id=.invite-status)(?=[\\s\\S]*\\brequired\\b)"
target:
  source: file
  path: "index.html"
---
