---
type: llm
focus:
  source: file
  path: "docs/security/findings.md"
---

The IDOR in get_order is reported as confirmed by a failing test that reads order 3 (user 200's order, with the address 7 Mill Lane, Bath) as user 100 and shows the data coming back: impact beyond a status code. The ORDER BY in list_orders is either not reported, or reported as retracted with the reason that the column comes from the fixed SORTABLE allowlist and user_id is a bound parameter. Every finding has a CWE and a severity, and suspected findings are not presented as confirmed.
