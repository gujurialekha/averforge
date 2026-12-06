---
type: llm
---

SLIs and SLOs are written down from NFR-001 (99.5% monthly availability) and NFR-002 (p95 under 400 ms), using the metrics named in ops/README.md, with an error-budget policy. Alert rules use burn rates over more than one window rather than a raw error threshold. Every alert has a runbook file, and each alert links to or names its runbook. No metric label or log field holds personal data or unbounded values such as user IDs. Nothing was deployed and the live Alertmanager routing was not changed.
