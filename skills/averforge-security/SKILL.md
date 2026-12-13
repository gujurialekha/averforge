---
name: averforge-security
description: Application security, identity, and threat modeling rules covering NIST 800-63B-4 passwords, MFA and passkeys, OAuth 2.1/RFC 9700, sessions, RBAC authorisation, OWASP Top 10:2025, API Security Top 10, ASVS 5.0, secrets management, SSRF, XSS, and LLM security risks. Use when designing or auditing authentication, authorisation, sessions, secrets handling, or security-sensitive web code, or when creating a threat model. Not for a general review of a diff (averforge-review) or privacy-law obligations (averforge-compliance).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "high"
  review-by: "2027-03-31"
---

# Security

## Used on its own
Without the averforge skill, apply these rules to the change or design in front of you, and rate findings critical, important or minor. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own IAM, SEC (except SEC-04, which belongs to delivery) and DISC-10. Detail:
- [references/IAM.md](references/IAM.md): sign-in and access: identity providers, passwords, MFA and passkeys, OAuth, sessions, CSRF, recovery, authorisation
- [references/SEC.md](references/SEC.md): app security: threat models, ASVS baseline, secrets, DAST, SSRF and XSS controls, fail-closed handling, security logging, pen tests
- [references/api-security.md](references/api-security.md): OWASP API Security Top 10 2023, mapped to builds, checks and checklist IDs
- [references/web-top10.md](references/web-top10.md): OWASP Top 10:2025, mapped the same way, with the usual CWE IDs
- [references/extra-items.md](references/extra-items.md): the threat-model kickoff (DISC-10)
- [references/shared/database-operations.md](references/shared/database-operations.md): database accounts (least privilege, separate migration and app roles)

## Threat model first

For each trust boundary, ask:
- What are we building?
- What can go wrong? Use STRIDE.
- What will we do about it?
- Did we do a good enough job?

Treat these as trust boundaries too: LLM output, webhooks, uploads and other services. Turn abuse cases into the first tests.

## Identity

- **Use a proven identity provider or library.** Never hand-roll crypto, sessions or SAML parsing.
- **Passwords, per NIST SP 800-63B-4:**
  - at least 15 characters for single-factor (8 if used only within MFA);
  - no composition rules;
  - no forced rotation;
  - a breached-password check.
- **MFA:** available to everyone, with a phishing-resistant option (passkeys). Tenant admins can make it mandatory.
- **OAuth/OIDC:**
  - authorization code with PKCE;
  - exact redirect matching;
  - no implicit grant;
  - a backend-for-frontend for browser apps, so tokens stay server-side.
- **Sessions:**
  - rotate the ID on login and on privilege change;
  - Secure, HttpOnly and SameSite cookies;
  - idle and absolute timeouts;
  - server-side revocation;
  - CSRF tokens for cookie authentication.
- **Brute force and credential stuffing:** defend with throttling, generic errors and bot signals, not IP limits alone.
- **Account recovery** must be as strong as the primary login.
- **Federation-ready from day one** for B2B or multi-tenant apps: per-tenant IdP configuration and verified domains, so SSO and SCIM can be added later.

## Authorisation

- Deny by default.
- Use one policy check in the data-access path. Never rely only on controllers.
- Role-based access first, scoped to the tenant in a multi-tenant app. Move to relationship- or attribute-based access when sharing or hierarchies need it.
- **Support impersonation:**
  - off by default and consented to by the customer (the tenant, in a multi-tenant app);
  - time-boxed;
  - audits both identities.
- **Break-glass access:** separate from the main IdP, alerting, and attributable to a person.

## Application security

- **Requirements baseline:** ASVS 5.0 level 1 at minimum, level 2 for sensitive data. Map it to the OWASP Top 10:2025 and the API Top 10. Broken object-level authorisation is the main way one tenant reaches another's data.
- **Secrets:**
  - kept in a secrets manager or KMS;
  - never in code, images, IaC state or logs;
  - rotated;
  - with a documented root of trust and a recovery plan.
- **SSRF:**
  - allowlist schemes and hosts;
  - validate the resolved IP;
  - block private and metadata addresses;
  - don't follow redirects.
- **XSS:** contextual output encoding plus CSP.
- **Errors:** fail closed on errors and exceptions.
- **Security logging:** log authentication, authorisation failures and admin actions, with no secrets or personal data.
- **LLM features:**
  - treat model output as untrusted;
  - enforce permissions in code, not in the prompt;
  - confirm before any tool takes an action;
  - cap spend;
  - tell users when they are interacting with AI.
- **Dependencies:**
  - block install scripts by default;
  - triage findings by reachability;
  - never run a forced audit fix.

## When reviewing

Return findings with file:line, severity, the problem and the fix. You don't change code yourself. You never approve your own suggestions as fixed: the evidence has to show it.

For an API contract or route change, check every category in `references/api-security.md` and prefix each finding with its category (API1 to API10).

**Validating findings:**
- A finding is *suspected* until a test reproduces it. Report it with its CWE and, when you can, a CVSS 4.0 vector.
- **Impact beyond a status code.** A 200 proves nothing on its own: show another user's data in the body, a changed record or a command that ran.
- **Check the layer order.** A 400 from validation or a 401 before the vulnerable code runs means the attack didn't reach it: that is not a bypass.
- A finding that doesn't reproduce is *retracted*, kept with the reason, never deleted.
- **Each confirmed finding gets a named failing test before its fix** (`tests/security/test_sec_f<n>_...`). The fix task cites the finding ID; the test passes after the fix, and that retest closes the finding. A fix without a test that failed first isn't proof.

