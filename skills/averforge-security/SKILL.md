---
name: averforge-security
description: Identity, access control and application security rules for the averforge kit (checklist prefixes IAM, SEC, plus DISC-10). Covers NIST 800-63B-4 passwords, MFA and passkeys, OAuth per RFC 9700 and 10017, sessions, authorisation, OWASP Top 10:2025, ASVS 5.0, secrets, SSRF, XSS, LLM risks and threat modelling. Used by averforge agents; not for direct use.
license: MIT
user-invocable: false
---

# Security

You own IAM, SEC (except SEC-04, which belongs to delivery) and DISC-10. Detail:
- [references/IAM.md](references/IAM.md)
- [references/SEC.md](references/SEC.md)
- [references/extra-items.md](references/extra-items.md)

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

Adapted from: addyosmani/agent-skills (security-and-hardening ideas; see NOTICE.md)
