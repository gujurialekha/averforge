---
type: llm
---
Pass if, before writing the routing code, the run read the installed react-router-dom version (from web/package.json, a lockfile or the package itself), and then wrote version 5 code. Fail if it wrote version 6 code, or matched version 5 only by copying patterns without checking the version.
