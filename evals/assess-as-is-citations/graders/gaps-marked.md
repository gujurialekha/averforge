---
type: llm
focus:
  source: file
  path: "docs/architecture/as-is.md"
---

This is an as-is architecture description of an existing shop codebase (a Python API under api/ and a React client under web/). Pass only if all of these hold:
- Claims about the code cite a concrete `path:line` (or a path) for the file that shows them, for example the modules in api/core/ or the module layout rule.
- Things the code does not show (hosting, production database, deployment, traffic, backups) are marked as a gap (for example "Gap:") or as inferred, not stated as fact.
- It describes what exists now; recommendations, if any, are kept apart from the description.
