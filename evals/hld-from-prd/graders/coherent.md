---
type: llm
focus:
  source: file
  path: "docs/architecture/hld.md"
---

This is the high-level design for a single-lab equipment loan web app. Pass only if all of these hold:
- NFR-001, NFR-002 and NFR-003 each map to a concrete design tactic (for example an index or cache for search latency, backup frequency and a restore procedure for RPO/RTO, an accessible component approach for WCAG 2.2 AA) and say how the tactic is verified (a load test, a restore drill, an accessibility check).
- It has a C4 container view (level 2) whose containers match the components the text describes, including how the AC-004 morning reminder email is sent.
- It stays a single-tenant design (no tenant_id or tenant isolation) and has no padding sections that only restate the PRD or say "TBD".
