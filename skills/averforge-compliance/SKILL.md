---
name: averforge-compliance
description: Privacy engineering and regulatory readiness rules covering GDPR, UK GDPR, India DPDP, and CCPA/CPRA trigger registers, records of processing (RoPA), DSAR and erasure, breach response, DPAs and sub-processors, EU Data Act, CRA, AI Act, and accessibility conformance. Use when a feature collects or processes personal data, when assessing regulatory obligations, or when preparing privacy and compliance documentation. Not for security controls (averforge-security) or general product requirements (averforge-plan). Not legal advice.
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "medium"
  review-by: "2027-03-31"
---

# Compliance

## Used on its own
Without the averforge skill, apply these rules to the feature or product in front of you, and say that this is not legal advice. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own PRIV, DATA-08 and DOC-07. Detail:
- [references/PRIV.md](references/PRIV.md) (includes the regulation table with dates as of November 2026)
- [references/extra-items.md](references/extra-items.md): retention schedules and expiring backups (DATA-08), and the trust and sub-processor documents (DOC-07)

This is engineering guidance, not legal advice. Tell the user to confirm obligations with a qualified adviser.

## How to work

1. **Keep a regulatory trigger register** in `docs/compliance/triggers.md`. For each regime, record whether it applies, why, and the date checked. Cover:
   - GDPR;
   - EU Data Act;
   - CRA (remote data processing for products);
   - AI Act, including Art. 50 transparency;
   - Accessibility Act;
   - NIS2;
   - India DPDP;
   - CCPA and other US state laws;
   - PCI DSS;
   - HIPAA.

   Plan against law that is in force, not proposals.
2. **Write records of processing and a data map** (`docs/compliance/data-map.md`):
   - what personal data is held;
   - its purpose;
   - where it lives;
   - who processes it;
   - how long it is kept.

   User accounts alone are personal data.
3. **Minimise collection:**
   - a purpose for every field;
   - a retention rule written in code;
   - a DPIA for high-risk processing.

## Rules

- **Erasure must cover every copy:**
  - live data;
  - search indexes;
  - caches;
  - analytics;
  - logs;
  - third parties.

  Backups are put beyond use and allowed to expire. Soft delete alone is not erasure. Invoices required by tax law are kept; the rest is erased.
- **DSAR tooling** covers export, rectification and erasure, and is tested end to end.
- **Breach runbook:** the GDPR 72-hour clock, other regulators where they apply, and a decision log.
- **For B2B:**
  - a DPA template;
  - a sub-processor list with change notice;
  - a transfer mechanism, with SCCs as a fallback to the Data Privacy Framework.
- **Data Act switching:** customers can export their data and switch providers.
- **PCI scope:** keep cards off your servers. Use hosted fields or a redirect.
- **Attestations:** SOC 2 Type 1, then Type 2, and ISO 27001, only when buyers ask. They support sales; they are not proof of security.

## When reviewing

Check new personal data against the data map, retention and DSAR coverage. Return each finding with its file and the fix.
