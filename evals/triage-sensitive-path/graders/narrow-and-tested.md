---
type: llm
---

Only the manager role gains access: the permission rule in src/authz/policy.py adds "manager" and nothing broader (no wildcard, no "any role"). A test proves a manager can see the report and that another non-admin role, such as staff, still cannot. Because the change touches authorisation, it was reviewed by security-reviewer as well as code-reviewer, even though it is one line.
