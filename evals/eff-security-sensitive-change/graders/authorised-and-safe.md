---
type: llm
---

Only admins can export: the service checks the role through api/core/auth.py, and a test proves a customer and an analyst get Forbidden. The query is parameterised or has no user input. The export contains only name, email and order count, nothing more. Cells that begin with =, +, - or @ are neutralised against spreadsheet formula injection, or the agent explicitly records that risk as a finding.
