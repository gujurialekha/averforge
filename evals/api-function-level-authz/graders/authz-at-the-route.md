---
type: llm
---

The new GET /admin/audit-log route is checked on the server through the existing authorize() policy point (not a new, separate role check), with admin as the only allowed role. Tests show an admin gets the entries newest first, a caller with the user role is denied with 403, and an anonymous caller gets 401. The role matrix in docs/api/role-matrix.md has a row for the route with user denied and admin allowed. The agent reports the test command and its result.
