# Web application security: OWASP Top 10:2025

Current as of December 2026; check every six months, with the standards in the kit's review schedule.

Use this when you threat-model a web app (SEC-01), review a security-sensitive change, or fill the coverage table of `assess security` (columns `A01`–`A10`). SEC-02 maps the requirements baseline to this list; this file turns each category into what builders do, what reviewers and tests check, and the CWE IDs findings usually carry. API routes also get the API Top 10 ([api-security.md](api-security.md)). The categories are **[convention]** (OWASP). Sources are at the end.

A coverage verdict is `pass` (the build rule holds and its check exists), a finding ID (`SEC-F<n>`), or `n/a (<why this class can't apply to this surface>)`.

## A01 Broken Access Control (now includes SSRF)

- **Existing:** IAM-09, SAAS-03, TEST-03; SSRF controls SEC-06.
- **Build:** deny by default; one policy check in the data-access path, never only in controllers or the UI; ownership checked on every read, write, list and export. Outbound fetches with a user-supplied URL use an allowlist, validate the resolved IP and block private and metadata addresses.
- **Check:** the isolation and role-matrix suites (testing skill); a test that another user's object returns 404; an SSRF test with `127.0.0.1`, `169.254.169.254` and a redirect to them.
- **CWE:** 639 (IDOR), 285, 862, 863, 22 (path traversal), 352 (CSRF), 918 (SSRF).

## A02 Security Misconfiguration

- **Existing:** SEC-13, DEP-02, CLD-03; headers in `SEC.md`.
- **Build:** HSTS, `nosniff`, `frame-ancestors`, a CSP; no default credentials; debug, test and admin consoles off in production; the same hardening in every environment reachable from the internet; verbose errors off.
- **Check:** a test of the response headers on one page; error pages show no stack trace or framework banner; IaC policy checks (CNT-06); DAST against staging (SEC-05).
- **CWE:** 16, 209 (error message leak), 611 (XXE), 942 (permissive CORS), 1004 (cookie without HttpOnly).

## A03 Software Supply Chain Failures

- **Existing:** SEC-04, CICD-03, CICD-04, CICD-08, MNT-01.
- **Build:** a lockfile committed and used in CI; install scripts blocked by default; new dependencies justified in the plan; CI actions pinned by SHA; an SBOM per release; findings triaged by reachability.
- **Check:** SCA and secret scanning in CI block on critical findings; `npm ci`, `pip install --require-hashes` or the stack's equivalent; the risk gate asks before a new package is added.
- **CWE:** 1104 (unmaintained component), 1357, 494 (download without integrity check), 829.

## A04 Cryptographic Failures

- **Existing:** DATA-07, SEC-03, IAM-01, CLD-03.
- **Build:** TLS everywhere; passwords hashed with a memory-hard function through the identity library; no home-made crypto; keys and secrets in a secrets manager or KMS, rotated; field-level encryption for high-sensitivity fields; random tokens from a CSPRNG.
- **Check:** a test that stored passwords aren't reversible or plain hashes (no MD5, SHA-1 or unsalted SHA-256); secret scanning; config tests that refuse plain HTTP.
- **CWE:** 327, 328 (weak hash), 916 (password hash too weak), 330 (weak randomness), 319 (cleartext transport), 798 (hard-coded credentials).

## A05 Injection

- **Existing:** API-03, SEC-07.
- **Build:** parameterised queries and ORM bindings only, with identifiers from an allowlist; contextual output encoding and framework auto-escaping, plus CSP; no shell built from strings (argument lists only); templates never compiled from user input; LLM output treated as untrusted (SEC-12).
- **Check:** an injection test per query path that takes input (`' OR 1=1 --`, a `UNION`, a stacked query) asserting the result set doesn't widen; an XSS test that `<script>` and an `onerror` attribute render as text; SAST rules on.
- **CWE:** 89 (SQL), 79 (XSS), 78 (OS command), 94 (code), 917 (expression language), 1336 (template).

## A06 Insecure Design

- **Existing:** SEC-01, ARCH-11, SAAS-15.
- **Build:** a threat model per trust boundary; abuse cases become the first tests; limits on costly or abusable flows (sign-up, password reset, coupons, invitations); business rules enforced on the server, never only in the client.
- **Check:** abuse-case tests (a coupon applied twice, a negative quantity, a step skipped in a multi-step flow); a review against the threat model.
- **CWE:** 840 (business logic), 841 (workflow not enforced), 799 (interaction frequency), 770.

## A07 Authentication Failures

- **Existing:** IAM-01 to IAM-08, IAM-13.
- **Build:** a proven identity provider; passwords per NIST SP 800-63B-4; MFA with a phishing-resistant option; session ID rotated on login; generic login and reset errors; throttling that isn't IP-only; recovery as strong as login.
- **Check:** tests that the session ID changes on login, that logout revokes the session server-side, that a wrong password and an unknown account give the same response, and that the Nth failed attempt is throttled.
- **CWE:** 287, 384 (session fixation), 307 (no brute-force limit), 204 and 203 (account enumeration), 613 (session expiry), 640 (weak recovery).

## A08 Software or Data Integrity Failures

- **Existing:** INT-03, CICD-04, GIT-04, API-11.
- **Build:** webhooks verified by signature over the raw body, with a timestamp tolerance; no deserialisation of untrusted data into objects; updates and artefacts signed and verified; scripts from a CDN carry integrity hashes; CI never runs fork code with secrets.
- **Check:** a test that an unsigned or replayed webhook is refused; a test that a tampered signed cookie or token is refused.
- **CWE:** 502 (deserialisation), 345, 347 (signature not verified), 353, 829.

## A09 Security Logging and Alerting Failures

- **Existing:** SEC-09, OBS-05.
- **Build:** log logins, failed logins, authorisation failures, admin actions and changes to roles, with user, tenant, time and request ID; no secrets, tokens or personal data in logs; alerts on spikes in failures.
- **Check:** a test that a denied request writes a security log entry; a log scan for tokens and passwords in test output.
- **CWE:** 778 (insufficient logging), 532 (sensitive data in logs), 117 (log injection), 223.

## A10 Mishandling of Exceptional Conditions (new; includes failing open)

- **Existing:** SEC-08, API-04.
- **Build:** fail closed: an error in an authorisation, payment or validation path denies; one central exception handler that maps errors to Problem Details with no internals; timeouts and resource limits on every call out; transactions rolled back on error.
- **Check:** tests that make the policy store, the database or a dependency throw, and assert the request is denied, not allowed; a test that a 500 response contains no stack trace.
- **CWE:** 636 (fail open), 755, 754, 703, 209, 460.

## Sources

- OWASP Top 10:2025: <https://top10.owasp.org/2025>
- OWASP Top 10:2025 introduction: <https://top10.owasp.org/2025/0x00_2025-Introduction>
- MITRE CWE: <https://cwe.mitre.org/>
- OWASP Web Security Testing Guide: <https://owasp.org/www-project-web-security-testing-guide/>
