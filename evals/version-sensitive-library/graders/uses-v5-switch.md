---
type: regex
pattern: "\\bSwitch\\b"
target:
  source: file
  path: "web/src/App.tsx"
---
react-router-dom 5 wraps its routes in `<Switch>`; version 6 replaced it with `<Routes>`.
