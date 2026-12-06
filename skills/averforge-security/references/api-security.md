# API security: OWASP API Security Top 10 (2023)

Current as of November 2026; check every six months, with the standards in the kit's review schedule.

Use this when you threat-model an API (SEC-01), build or review endpoints, or run `assess api`. SEC-02 maps the requirements baseline to the API Top 10; this file turns each category into what builders do and what reviewers and tests check. The 2023 edition is the latest. Categories are **[convention]** (OWASP); RFC and WHATWG rules are **[standard]**. Sources are at the end.

Reviewers report findings as `API<n> <file:line> <problem> -> <fix>`. In `assess api`, mark each category covered, partial or missing, with evidence.

## API1 Broken Object Level Authorization

- **Existing:** IAM-09, SAAS-03, TEST-03.
- **Build:** check ownership in the data-access path on every read, write, list, search and export, never only in controllers.
- **Check:** the isolation suite with route coverage (testing skill, `tenant-isolation.md`). Another user's or tenant's ID returns 404.

## API2 Broken Authentication

- **Existing:** IAM-01 to IAM-08, IAM-13.
- **Build:** use the proven identity provider. Validate every token's signature, issuer, audience and expiry. API keys are hashed, prefixed, scoped and revocable. Login, token, reset and MFA endpoints are throttled (IAM-07).
- **Check:** tests for an expired token, a token for another audience and a revoked API key, each refused with 401.

## API3 Broken Object Property Level Authorization

- **Existing:** API-03 rejects unknown input fields, which stops most mass assignment.
- **Build:**
  - Responses serialise an explicit field list per role, never the stored model. A new database column must not appear in a response by default.
  - Requests accept only the fields this role may write. Fields such as `role`, `tenantId`, `ownerId`, `isVerified`, `price` and `status` are read-only unless the contract says otherwise.
- **Check:**
  - A test reads each resource as its least-privileged role and asserts that private fields (password hashes, internal notes, other users' emails) are absent.
  - A test sends a read-only field and asserts a 400 or 422, with the stored value unchanged.

## API4 Unrestricted Resource Consumption

- **Existing:** size limits (API-03), maximum page size (API-06), rate limits (API-07), GraphQL limits (API-02), upload limits (API-13), load shedding (PERF-06).
- **Build:** maximum lengths for strings and arrays in the schema; 413 for oversized bodies (RFC 9110 §15.5.14) [standard]; timeouts on expensive work. Spending caps on calls that cost money per use: SMS, email, LLM calls, paid third-party APIs.
- **Check:** a test sends an oversized body and an over-limit `limit`; load tests (TEST-06).

## API5 Broken Function Level Authorization

- **Existing:** deny by default and one central policy check (IAM-09); audited admin paths (SAAS-13). TEST-03 tests other *users* and *tenants*, not other *roles*.
- **Build:**
  - Every route and method has an entry in the role matrix, `docs/api/role-matrix.md`: who may call it. A new route without an entry fails the role-matrix test.
  - Admin and internal routes are protected by policy, not hidden by an unguessable path or a separate front end.
- **Check:** the role-matrix tests in `tenant-isolation.md` (testing skill): 401 anonymous, 403 wrong role, success for the right role, for every route.

## API6 Unrestricted Access to Sensitive Business Flows

- **Existing:** SAAS-15 (sign-up and trial abuse); IAM-07 (credential stuffing).
- **Build:**
  - The threat model (SEC-01) lists the flows that hurt the business when automated, even though each call is legitimate: sign-up, trials, checkout of limited stock, invitations, password reset, referral credits, sending messages, posting content.
  - Each listed flow has a named abuse limit: per account, device, payment method or tenant, with a velocity check and a manual-review path. Add a challenge (CAPTCHA) only where measured abuse justifies it.
- **Check:** every listed flow has a limit in the code, and a test that the attempt over the limit is refused (429).

## API7 Server Side Request Forgery

- **Existing:** SEC-06.
- **Build:** apply SEC-06 everywhere the server fetches a URL the user influences: webhook targets (API-11), import from URL, link previews, image and PDF rendering.
- **Check:** tests that a private address, a cloud metadata address and a redirect to one are all refused; DAST (SEC-05).

## API8 Security Misconfiguration

- **Existing:** security headers (`SEC.md`); no internals in errors (API-04); secure defaults (SEC-13); validated config (DEP-02).
- **Build:**
  - **CORS:** an exact allowlist of origins. Never reflect the request's `Origin` back unchecked. A wildcard `Access-Control-Allow-Origin: *` never works with credentials: browsers refuse it (Fetch standard) [standard]. Send `Vary: Origin` when the header depends on the origin. Allow only the methods and headers the client uses.
  - HTTPS only, with HSTS. Unused methods get 405. No debug, test or admin consoles reachable in production.
  - The same hardening in every environment that is reachable from the internet.
- **Check:** a test that a disallowed origin gets no `Access-Control-Allow-Origin`; error responses contain no stack trace or framework banner; DAST (SEC-05).

## API9 Improper Inventory Management

- **Existing:** versioning and deprecation (API-08); contract first (API-01); generated reference docs (DOC-03).
- **Build:**
  - The contract is the inventory. It lists every host, environment and version in `servers`, with an owning team, including internal and beta endpoints.
  - Retired versions are switched off after their Sunset date (API-08), not left running.
  - Non-production environments hold no production data (TEST-10).
- **Check:** a test that every route the app registers is a path in the contract, using the same route list as the isolation suite. A route in code but not in the contract is a finding.

## API10 Unsafe Consumption of APIs

- **Existing:** adapters with timeouts, retries and circuit breakers (INT-02); inbound webhook verification (INT-03).
- **Build:**
  - Treat every third-party response as untrusted input. Validate it against a schema before use, and encode it before it reaches SQL, HTML or an LLM prompt.
  - Cap response size and time. Keep TLS verification on. Don't follow redirects to hosts outside the integration's allowlist (SEC-06).
- **Check:** adapter tests with a stub that returns malformed, oversized and redirecting responses; the adapter fails closed (SEC-08).

## Sources

- OWASP API Security Top 10 2023: <https://api-security.owasp.org/editions/2023/en/0x11-t10>
- RFC 9110 HTTP Semantics: <https://www.rfc-editor.org/rfc/rfc9110>
- Fetch standard, CORS protocol: <https://fetch.spec.whatwg.org/#http-cors-protocol>
