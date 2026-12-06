# assess security

A security assessment of this project's own code: map what an attacker can reach, give every part of it a verdict for every vulnerability class, and prove each finding with a test before anyone fixes it. It changes no production code. Fixes become tasks afterwards.

## Before you start: scope

1. **Read `## Run` in `state.md`.** An engagement needs four lines, all set by the user: `Assessment scope:` (hosts, `*.domain` or CIDR ranges; `!` denies), `Authorised by:` (a person and where they agreed in writing), `Expires:` (a date) and `Intrusive:`.
2. **No engagement, or it has expired:** the assessment is static. Read the code, and run tests only against local or throwaway environments the tests start themselves. Say so in the report. Never write or extend the engagement lines yourself; ask the user, and the risk gate asks too.
3. **Intrusive testing** (scanners, fuzzers, requests that change data, brute force) runs only against hosts inside the scope, before `Expires`, with `Intrusive: yes`. Never production unless the scope names it and the user confirmed it in writing. Keep the rate low, use seeded test accounts, never real personal data, and never destructive payloads.
4. **Third-party services** (the payment provider, the identity provider, a CDN) are out of scope unless their own terms allow testing and the user adds them.

## Steps

1. **Codemap.** Write or refresh `.averforge/codemap.md` ([codemap.md](codemap.md)).
2. **Attack surface.** `architect` and `security-reviewer`, with the codemap in "Read first", write `docs/security/attack-surface.md` (format in File formats, below). Each row is one place an attacker can reach, with `path:line`:
   - routes and their methods; the authentication boundary (which routes are public);
   - inputs: forms, query and body fields, headers, cookies; file uploads; imports;
   - inbound webhooks and callbacks; background jobs fed by user data;
   - outbound fetches with a user-controlled URL (SSRF sinks); calls to third parties;
   - admin and internal paths; secrets and configuration loading; LLM prompts and tools.
3. **Coverage.** `security-reviewer` gives every row a verdict for every class column: the OWASP Top 10:2025 (`A01`–`A10`, [shared/web-top10.md](shared/web-top10.md)) for web surfaces, and the API Top 10 (`API1`–`API10`, [shared/api-security.md](shared/api-security.md)) for API routes. A verdict is `pass`, a finding ID (`SEC-F3`), or `n/a (<why the class can't apply>)`. An empty cell means not assessed. Reviewers are read-only: security-reviewer returns the verdicts and findings, and you write them into the two files.
4. **Findings start as suspected.** Each goes into `docs/security/findings.md` with confidence `suspected`, its severity, CWE, `file:line` and the reasoning. Never report a suspicion as a vulnerability.
5. **Validation.** `qa-engineer` writes one failing test per suspected finding, under `tests/security/`, named after it (`test_sec_f3_...`). The test runs against local or throwaway environments only. A finding becomes `confirmed` only when:
   - the test fails for the stated reason, twice in a row;
   - the impact goes beyond a status code: another user's data in the response, a changed record, a command that ran. A 200 alone proves nothing;
   - the layer order holds: a 400 from validation or a 401 before the vulnerable code runs means the attack didn't reach it.
   Otherwise mark it `retracted` and keep the row, with the reason in Note. Retracted findings are never deleted.
6. **Close.** Run `averforge_check.py security-check` (rule 12). It reports the assessment **open** while any cell has no verdict or any finding is suspected, or confirmed and not retested. "Open" is the honest result of a partial assessment; never call it clean.
7. **Report** to the user: the scope used (static, or the engagement), the surface count, the confirmed findings by severity with their repro tests, the retracted ones and why, and what is still open. Offer to plan the fixes.

## Fixing findings

Each confirmed finding becomes a task in security mode: the finding ID in Satisfies, its failing test from step 5 first, the fix, then the test passing. The evidence summary records `Gate: security-findings -> pass` after the retest, and the findings row gets `Retest: pass <date>`. The evidence gate checks the row. Only the user can accept a finding unfixed: `Retest: waived: <ID>` with their row in `## Waivers`.

## Read-only

Production code isn't changed during the assessment. Files written: `docs/security/`, the repro tests under `tests/security/`, and `.averforge/`.

## File formats: `docs/security/attack-surface.md` and `docs/security/findings.md`

```
# Attack surface
Format: averforge-attack-surface/1
Commit: 3f2a9c1
Engagement: static review only   (or: <scope>, authorised by <who>, expires <date>, intrusive <yes|no>)

| ID | Surface | Where | Auth | A01 Access control | A05 Injection | A07 Authentication |
|---|---|---|---|---|---|---|
| S1 | POST /login | api/auth.py:12 | public | pass | pass | pass |
| S2 | GET /orders/:id | api/orders.py:40 | session | SEC-F1 | pass | n/a (behind S1's session check) |
```

```
# Security findings
Format: averforge-findings/1

| ID | Severity | CWE | CVSS | Confidence | Where | Repro test | Fix | Retest | Note |
|---|---|---|---|---|---|---|---|---|---|
| SEC-F1 | high | CWE-639 | CVSS:4.0/AV:N/AC:L/... | confirmed | api/orders.py:41 | tests/security/test_sec_f1.py::test_other_users_order_is_404 | owner check in OrderRepo.get | pass 2026-12-04 | |
| SEC-F2 | medium | CWE-204 | - | retracted | api/auth.py:30 | - | - | - | same response and timing for unknown users |
```

Rules:
- **Class columns** are `A01`–`A10` (OWASP Top 10:2025) or `API1`–`API10` (API Top 10), with any label after the ID. Use one table per kind of surface. Every cell gets `pass`, finding IDs, or `n/a (<reason>)`; an empty cell means not assessed.
- **Severity** is `critical`, `high`, `medium` or `low`. **Confidence** is `suspected`, `confirmed` (a repro test failed for the stated reason) or `retracted` (with the reason in Note; keep the row). **Retest** is `pass <date>`, `fail <date>`, `waived: <ID>` or `-`.
- `averforge_check.py security-check` says **closed** only when every cell has a verdict, no finding is suspected, and every confirmed finding's retest passed or is waived. Otherwise the assessment is open.
