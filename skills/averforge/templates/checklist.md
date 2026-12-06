# Checklist

Status: todo, doing, done, n/a (give a reason), waived (owner and date in state.md).

| ID | Ph | Tag | Tier | Item | Dep | Owner | Status | Evidence | Note |
|---|---|---|---|---|---|---|---|---|---|
| DISC-01 | P0 | M | MVP | Problem statement, target segment, outcome metrics (one north-star plus guardrail metrics) | – | averforge-plan | todo | | |
| DISC-02 | P0 | M | MVP | Four-risk assessment per major feature (value, usability, feasibility, viability). Test the riskiest assumption first | DISC-01 | averforge-plan | todo | | |
| DISC-03 | P0 | M | MVP | Functional requirements as user stories or jobs with acceptance criteria. Explicit non-goals. A domain glossary and business rules with IDs (BR-001) once the domain has terms or rules worth fixing | DISC-01 | averforge-plan | todo | | |
| DISC-04 | P0 | M | MVP | NFRs as measurable quality-attribute scenarios: availability SLO, p95/p99 latency, RPO/RTO, throughput, data residency, accessibility level, browser support, retention. Checked against ISO/IEC 25010:2023 | DISC-01 | averforge-plan | todo | | |
| DISC-05 | P0 | M | MVP | Customer model: B2C, SMB B2B or enterprise. Drives SSO, audit, DPA, residency and tenancy needs | DISC-01 | averforge-plan | todo | | |
| DISC-06 | P0 | M | MVP | Regulatory scoping screen: personal data, EU/UK/India/California users, consumer-facing, payments, PHI, AI features, products with a cloud back-end | DISC-05 | averforge-plan | todo | | |
| DISC-07 | P0 | M | MVP | Build-vs-buy inventory (identity, billing, tax, email, search, flags, observability) with TCO and exit cost | DISC-03 | averforge-plan | todo | | |
| DISC-08 | P0 | M | MVP | Delivery plan: milestones, walking skeleton, risk register, team ownership | DISC-02 | averforge-plan | todo | | |
| DISC-09 | P0 | S: paid product | MVP | Draft unit-economics model (cost to serve per tenant vs price) | DISC-07 | averforge-plan | todo | | |
| DISC-10 | P0 | M | MVP | Threat-model kickoff with the four questions | DISC-04 | averforge-security | todo | | |
| DISC-11 | P0 | S: viability or build-vs-buy depends on the market | MVP | Market and alternatives research with a sourced claims table (no number without a source or a shown estimate; unknown stays unknown) and an alternatives table that includes doing nothing | DISC-02 | averforge-plan | todo | | |
| ARCH-01 | P1 | M | MVP | C4 context and container diagrams | DISC-04 | averforge-design | todo | | |
| ARCH-02 | P1 | M | MVP | ADR log. One ADR per hard-to-reverse decision. Accepted ADRs are immutable and later superseded | – | averforge-design | todo | | |
| ARCH-03 | P1 | M | MVP | Modular monolith with enforced module boundaries. Extraction triggers documented | ARCH-02 | averforge-design | todo | | |
| ARCH-04 | P1 | S: multi-tenant | MVP | Tenancy model ADR: pooled by default plus a tenant-to-deployment mapping table | DISC-05 | averforge-design | todo | | |
| ARCH-05 | P1 | M | MVP | Sync/async boundaries. Name the event pattern used (notification, state transfer, event sourcing, CQRS) | ARCH-03 | averforge-design | todo | | |
| ARCH-06 | P2 | S: any async publish | MVP | Transactional outbox for DB write plus event publish. Idempotent consumers | ARCH-05 | averforge-design | todo | | |
| ARCH-07 | P2 | S: distributed workflow | ENT | Sagas with compensating actions for cross-service workflows | ARCH-05 | averforge-design | todo | | |
| ARCH-08 | P3 | M | MVP | Well-Architected self-review against the common pillars (operational excellence, security, reliability, performance, cost, sustainability). Lightweight for MVP | ARCH-01 | averforge-design | todo | | |
| ARCH-09 | P2 | S: two or more modules | MVP | Architecture fitness functions in CI (dependency and module rules). Import cycles (`deps`) count | ARCH-03 | averforge-design | todo | | |
| ARCH-10 | P6 | S: large scale / isolation tier | ENT | Cell or deployment-stamp architecture for blast-radius containment | ARCH-04 | averforge-design | todo | | |
| ARCH-11 | P1 | M | MVP | Dependency failure-mode analysis: timeouts, single-layer retries, circuit breakers, degraded modes | ARCH-01 | averforge-design | todo | | |
| STACK-01 | P1 | M | MVP | Weighted evaluation matrix: team skill, hiring, ecosystem, ops burden, licence, security record, managed availability, exit cost | DISC-07 | averforge-design | todo | | |
| STACK-02 | P1 | M | MVP | Innovation-token budget (about 3 novel technologies at most) | STACK-01 | averforge-design | todo | | |
| STACK-03 | P1 | M | MVP | Licence review of core components (OSI vs BUSL/SSPL/AGPL) recorded in an ADR, with an exit path | STACK-01 | averforge-design | todo | | |
| STACK-04 | P1 | M | MVP | Choose versions whose support runway exceeds your upgrade cadence, and plan that cadence (e.g. PostgreSQL majors get 5 years; Kubernetes minors get about 1 year, so plan upgrades several times a year) | STACK-01 | averforge-design | todo | | |
| STACK-05 | P1 | M | MVP | Compute model: the lowest-ops option that meets the NFRs (PaaS → containers → Kubernetes) | STACK-01 | averforge-design | todo | | |
| STACK-06 | P6 | O | ENT | Internal technology radar (Adopt / Trial / Assess / Caution) | STACK-01 | averforge-design | todo | | |
| FE-01 | P1 | M | MVP | Rendering strategy per route (static for marketing, SSR or CSR for the app) | ARCH-01 | averforge-frontend | todo | | |
| FE-02 | P2 | M | MVP | Performance budgets in CI. Core Web Vitals at p75 field data: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 | FE-01 | averforge-frontend | todo | | |
| FE-03 | P2 | M | MVP | WCAG 2.2 AA target. Automated checks in CI plus manual keyboard and screen-reader audit | DISC-04 | averforge-frontend | todo | | |
| FE-04 | P2 | M (states) / O (full design system) | MVP | Every component handles all states: loading, empty, error, partial, permission-denied, offline. Design tokens (DTCG 2025.10) | FE-03 | averforge-frontend | todo | | |
| FE-05 | P2 | M | MVP | Strict CSP (nonce or hash), frame-ancestors, HSTS, nosniff. No tokens in web storage (BFF pattern) | IAM-04 | averforge-frontend | todo | | |
| FE-06 | P2 | M | MVP | Keep server-cache state separate from UI state. Optimistic updates with rollback | FE-01 | averforge-frontend | todo | | |
| FE-07 | P1 | M | MVP | Browser support policy using Baseline | – | averforge-frontend | todo | | |
| FE-08 | P2 | M / S | MVP | Store UTC instants plus IANA zone IDs (M). Externalise strings and use CLDR-backed formatting (S: multi-locale) | – | averforge-frontend | todo | | |
| FE-09 | P3 | M | MVP | Front-end error and real-user monitoring with private source maps and release tags | OBS-01 | averforge-frontend | todo | | |
| FE-10 | P2 | M | MVP | Client validation for UX only. The server is authoritative | API-03 | averforge-frontend | todo | | |
| FE-11 | P2 | S: mobile/desktop clients | MVP | Native or mobile clients: forced-upgrade and version-skew policy (old clients cannot be redeployed), in-app account deletion where app stores require it, push credentials in the secret store | API-08 | averforge-frontend | todo | | |
| FE-12 | P2 | M | MVP | Responsive layout: content-first breakpoints, container queries for components, no two-way scrolling at 320 CSS px or 400% zoom, text usable at 200%, pointer targets at least 24×24 CSS px, nothing hover-only; checked at set widths | FE-03 | averforge-frontend | todo | | |
| API-01 | P1 | M | MVP | Contract first (OpenAPI 3.1/3.2), reviewed and linted in CI | ARCH-01 | averforge-backend | todo | | |
| API-02 | P1 | M | MVP | API style: REST/JSON for public APIs. GraphQL only with depth and cost limits plus per-object authorisation. gRPC for internal calls (browsers need a gRPC-Web proxy) | API-01 | averforge-backend | todo | | |
| API-03 | P2 | M | MVP | Schema validation at every trust boundary. Size limits. Reject unknown fields | API-01 | averforge-backend | todo | | |
| API-04 | P2 | M | MVP | Errors as RFC 9457 Problem Details. No internals in responses | API-01 | averforge-backend | todo | | |
| API-05 | P2 | M | MVP | Idempotency keys on retried unsafe operations: store the first response, compare parameters, expire keys | DATA-01 | averforge-backend | todo | | |
| API-06 | P2 | M | MVP | Opaque cursor pagination with a default and a maximum page size. Authorise every page | API-01 | averforge-backend | todo | | |
| API-07 | P2 | M | MVP | Per-tenant, per-user and per-key rate limits and quotas. 429 plus Retry-After | SAAS-05 | averforge-backend | todo | | |
| API-08 | P2 | S: public or partner API (M once external clients exist) | MVP | Versioning and deprecation policy. Deprecation (RFC 9745) and Sunset (RFC 8594) headers. Published support window | API-01 | averforge-backend | todo | | |
| API-09 | P2 | M | MVP | Timeouts on every outbound call. Retry only idempotent calls, at one layer, with capped exponential backoff, jitter and a retry budget | ARCH-11 | averforge-backend | todo | | |
| API-10 | P2 | M | MVP | Background and scheduled jobs: at-least-once delivery, idempotent handlers, DLQ with alarm and redrive. Scheduled jobs get a single-runner guarantee (lock or leader), missed-run heartbeat alerts, explicit time zone and backfill rules | ARCH-05 | averforge-backend | todo | | |
| API-11 | P2 | S: offering webhooks | MVP | Outbound webhooks following the community Standard Webhooks spec (signed, retried over days, disabled on 410, SSRF-safe sender) | INT-02 | averforge-backend | todo | | |
| API-12 | P2 | M | MVP | Liveness vs readiness endpoints (readiness also checks critical dependencies). Bounded in-process work queues. Load shedding itself is PERF-06 | – | averforge-backend | todo | | |
| API-13 | P2 | S: user uploads | MVP | File uploads: direct-to-object-storage with scoped, short-lived presigned URLs. Size and type limits checked by content (magic bytes), malware scanning, per-tenant storage paths and quotas, user content served from a separate domain | API-03 | averforge-backend | todo | | |
| DATA-01 | P1 | M | MVP | Data model with the key strategy decided in an ADR (bigint identity or UUIDv7). IDs are never security capabilities. In a multi-tenant app, tenant_id on every tenant-owned table | ARCH-02, ARCH-04 | averforge-backend | todo | | |
| DATA-02 | P2 | M | MVP | Migrations as code with expand/contract. Bound DDL lock waits and statement time (e.g. PostgreSQL lock_timeout/statement_timeout). Batched backfills run outside the deploy | DATA-01 | averforge-backend | todo | | |
| DATA-03 | P2 | M | MVP | Integrity in the DB: FK, unique (tenant-scoped), CHECK and NOT NULL constraints | DATA-01 | averforge-backend | todo | | |
| DATA-04 | P2 | M | MVP | Connection pooling. Under transaction-level pooling keep no session state and scope tenant context to the transaction (e.g. PostgreSQL SET LOCAL) | DATA-01 | averforge-backend | todo | | |
| DATA-05 | P2 | M | MVP | Point-in-time recovery (base backup plus continuous transaction-log archiving, e.g. PostgreSQL WAL). Alert on archive gaps. Encrypted copy in a separate account plus an offline copy. **Enabled before any real customer data lands** | – | averforge-operate | todo | | |
| DATA-06 | P4 | M | MVP | Scheduled restore drills that measure RPO and RTO | DATA-05 | averforge-operate | todo | | |
| DATA-07 | P2 | M | MVP | Data classification. Encryption in transit and at rest. Field-level encryption for high-sensitivity fields | DISC-06 | averforge-backend | todo | | |
| DATA-08 | P3 | M / S | MVP | Retention schedule in code; backups expire (M). Soft delete only where undo or recovery is required, always followed by a scheduled hard purge (S: undo or recovery) | PRIV-01 | averforge-compliance | todo | | |
| DATA-09 | P6 | S: read scaling | ENT | Read replicas with read-your-writes routing and lag alerts | PERF-03 | averforge-backend | todo | | |
| DATA-10 | P6 | S: scale | ENT | Partitioning when a table outgrows memory. Sharding only after partitioning is exhausted | DATA-09 | averforge-backend | todo | | |
| DATA-11 | P5 | M | MVP | DB major-version upgrade plan within the support window | STACK-04 | averforge-backend | todo | | |
| DATA-12 | P6 | S: reporting load | ENT | Analytics separated from OLTP (replica, warehouse or CDC) | DATA-09 | averforge-backend | todo | | |
| IAM-01 | P1 | M | MVP | Adopt a proven identity provider or library. Never hand-roll crypto, sessions or SAML parsing | DISC-07 | averforge-security | todo | | |
| IAM-02 | P2 | M | MVP | Passwords per NIST SP 800-63B-4: at least 15 characters single-factor (8 if only used within MFA). No composition rules. No periodic rotation. Breached-password blocklist | IAM-01 | averforge-security | todo | | |
| IAM-03 | P2 | M | MVP | MFA for everyone. Offer a phishing-resistant option (passkeys/WebAuthn). Tenant admins can enforce MFA | IAM-01 | averforge-security | todo | | |
| IAM-04 | P2 | M | MVP | OAuth/OIDC per RFC 9700: authorization code plus PKCE, exact redirect matching, no implicit grant. BFF for browser apps (RFC 10017) | IAM-01 | averforge-security | todo | | |
| IAM-05 | P2 | M | MVP | Sessions: rotate the ID on login or privilege change. Secure, HttpOnly, SameSite cookies. Idle and absolute timeouts. Server-side revocation | IAM-01 | averforge-security | todo | | |
| IAM-06 | P2 | M | MVP | CSRF tokens for cookie-authenticated requests. SameSite as an extra layer only | IAM-05 | averforge-security | todo | | |
| IAM-07 | P2 | M | MVP | Defences against credential stuffing and brute force. Generic error messages. Not IP-only throttling | IAM-02 | averforge-security | todo | | |
| IAM-08 | P2 | M | MVP | Account recovery at least as strong as primary authentication. No downgrade paths | IAM-03 | averforge-security | todo | | |
| IAM-09 | P1 | M | MVP | Authorisation: deny by default. One central policy check in the data-access path. Tenant-scoped RBAC first, ReBAC/ABAC when sharing or hierarchy demands it | ARCH-04 | averforge-security | todo | | |
| IAM-10 | P6 | S: enterprise buyers | ENT | Enterprise SSO (SAML 2.0 / OIDC) with signature-wrapping-safe libraries. SCIM 2.0 provisioning and deprovisioning | IAM-01 | averforge-security | todo | | |
| IAM-11 | P3 | S: support access | MVP | Support impersonation: off by default, tenant-consented, time-boxed, both identities audited | IAM-09 | averforge-security | todo | | |
| IAM-12 | P3 | M | MVP | Break-glass access that is independent of the main identity provider and the main provider path. Alerting and attributable | IAM-01 | averforge-security | todo | | |
| IAM-13 | P2 | M | MVP | Machine identities: short-lived workload credentials. Hashed, prefixed, scoped, rotatable API keys | SEC-03 | averforge-security | todo | | |
| IAM-14 | P1 | S: B2B or multi-tenant | MVP | Federation-ready identity model from day one: users linked to external identities, per-tenant IdP configuration, verified email domains, so SSO (IAM-10) can be added without migration | IAM-01 | averforge-security | todo | | |
| SAAS-01 | P2 | S: multi-tenant | MVP | Tenant (organisation or workspace) as a first-class entity. Users belong to many tenants with roles. Invites. Ownership transfer | DATA-01 | averforge-backend | todo | | |
| SAAS-02 | P2 | S: multi-tenant | MVP | Resolve tenant context once per request and propagate it to the DB (transaction-scoped), logs, traces and jobs | SAAS-01 | averforge-backend | todo | | |
| SAAS-03 | P2 | S: multi-tenant | MVP | Isolation in the data-access layer, plus a DB-enforced backstop where the engine supports it (e.g. PostgreSQL RLS with FORCE and WITH CHECK, app role not the table owner), or schema/DB-per-tenant | SAAS-02 | averforge-backend | todo | | |
| SAAS-04 | P2 | S: multi-tenant | MVP | Idempotent, automated tenant provisioning | SAAS-01 | averforge-backend | todo | | |
| SAAS-05 | P2 | S: paid or tiered plans | MVP | Entitlements: server-side feature gates and limits, separate from billing-provider state and synced by webhooks | SAAS-01 | averforge-backend | todo | | |
| SAAS-06 | P2 | S: paid | MVP | Billing: subscriptions, proration (pin the preview timestamp), dunning, failed-payment states, credit notes, strong customer authentication (e.g. PSD2 SCA/3DS), disputes/chargebacks. Order-independent, idempotent webhook handlers | SAAS-05 | averforge-backend | todo | | |
| SAAS-07 | P2 | S: usage pricing | MVP | Usage metering: idempotent events, late-event handling, reconciliation against invoices | SAAS-05 | averforge-backend | todo | | |
| SAAS-08 | P2 | S: paid cross-border | MVP | Tax: decide merchant of record vs processor. VAT/GST registration (e.g. EU OSS). B2B reverse charge and tax-ID capture | SAAS-06 | averforge-backend | todo | | |
| SAAS-09 | P3 | S: multi-tenant | MVP | Noisy-neighbour controls: per-tenant quotas, job fairness, statement timeouts | API-07 | averforge-backend | todo | | |
| SAAS-10 | P3 | S: multi-tenant | MVP | Tenant export in machine-readable form and offboarding deletion. EU Data Act switching support when offering the service in the EU | DATA-08 | averforge-backend | todo | | |
| SAAS-11 | P3 | S: MVP if B2B / M for ENT | ENT | Customer-visible tenant audit log | OBS-04 | averforge-backend | todo | | |
| SAAS-12 | P6 | S: enterprise tier | ENT | Move tenants between pool and silo/stamp. Per-tenant backup and restore | ARCH-10 | averforge-backend | todo | | |
| SAAS-13 | P3 | M | MVP | Internal admin console with least privilege and full audit | IAM-09 | averforge-backend | todo | | |
| SAAS-14 | P6 | S: residency demands | ENT | Per-tenant data residency (region pinning) | ARCH-04 | averforge-backend | todo | | |
| SAAS-15 | P2 | S: free tier, trial or self-serve sign-up | MVP | Abuse and fraud controls: bot protection on sign-up, disposable-email and card-testing defences, trial and free-tier limits, account-farm detection, acceptable-use enforcement and takedown workflow | SAAS-05 | averforge-backend | todo | | |
| SAAS-16 | P2 | S: onboarding needs existing data | MVP | Customer data import: bulk/CSV import with validation, dry run, idempotent re-import, error reports, and a migration path from common competitor formats | API-03 | averforge-backend | todo | | |
| SAAS-17 | P6 | S: enterprise or regulated buyers | ENT | Enterprise security controls: customer-managed keys (BYOK/CMK), audit-log streaming to the customer's SIEM, IP allowlisting, legal hold, sanctions/export-control screening at sign-up | SAAS-11 | averforge-backend | todo | | |
| SEC-01 | P1 | M | MVP | Threat model per trust boundary or major feature, updated on change | DISC-10 | averforge-security | todo | | |
| SEC-02 | P1 | M | MVP | Requirements baseline: ASVS 5.0 (L1 minimum; L2 for sensitive data) mapped to OWASP Top 10:2025 and the API Top 10 | SEC-01 | averforge-security | todo | | |
| SEC-03 | P1 | M | MVP | Secrets in a secrets manager or KMS. Never in code, images, IaC state or logs. Rotation and least privilege. Root of trust documented: first credential bootstrap, KMS key policy, deletion protection, recovery if the secret store or key is lost | – | averforge-security | todo | | |
| SEC-04 | P1 | M | MVP | SAST, SCA, secret scanning with push protection, and IaC scanning in CI. Block merges on critical findings | CICD-01 | averforge-deploy | todo | | |
| SEC-05 | P3 | S→M before GA | MVP | Authenticated DAST against staging | DEP-01 | averforge-security | todo | | |
| SEC-06 | P2 | S: server fetches URLs | MVP | SSRF controls: allowlist, validate resolved IPs, block metadata endpoints, egress proxy | API-03 | averforge-security | todo | | |
| SEC-07 | P2 | M | MVP | XSS controls: contextual encoding, framework auto-escaping, CSP | FE-05 | averforge-security | todo | | |
| SEC-08 | P2 | M | MVP | Fail closed. Central exception handling (OWASP A10:2025) | API-04 | averforge-security | todo | | |
| SEC-09 | P3 | M | MVP | Security event logging (authentication, authorisation failures, admin actions) with alerting | OBS-02 | averforge-security | todo | | |
| SEC-10 | P4 | S: B2B/enterprise buyers, sensitive data or compliance (M for ENT). Otherwise an internal WSTG-based test at minimum | MVP | Third-party penetration test (WSTG scope including cross-tenant tests) before GA, then annually and after major change | SEC-05 | averforge-security | todo | | |
| SEC-11 | P4 | M (VDP) / O (bounty) | MVP | Vulnerability disclosure policy and security.txt. Bug bounty later | – | averforge-security | todo | | |
| SEC-12 | P2 | S: AI features | MVP | LLM feature controls (OWASP LLM Top 10 2025): prompt injection, excessive agency, output handling, unbounded consumption. EU AI Act Art. 50 transparency: tell users they are interacting with AI, and mark or label generated content (applies since 2026-08-02; the marking grace period for existing systems ends 2026-12-02) | SEC-01 | averforge-security | todo | | |
| SEC-13 | P2 | M | MVP | Secure-by-default product settings (MFA available, no default credentials, audit logs in the base tier) | – | averforge-security | todo | | |
| SEC-14 | P3 | M | MVP | Risk-based vulnerability remediation SLA defined (exploited plus exposed first). MNT-02 runs it | SEC-04 | averforge-security | todo | | |
| TEST-01 | P1 | M | MVP | Test strategy: test shape per architecture, quality gates, ownership. Each code change records its new test failing first and passing after (Red, Green) | ARCH-03 | averforge-testing | todo | | |
| TEST-02 | P2 | M | MVP | Unit tests plus integration tests against real backing services (the same engine and version as production) | TEST-01 | averforge-testing | todo | | |
| TEST-03 | P2 | M | MVP | Isolation suite: every endpoint called with another user's IDs, and another tenant's IDs in a multi-tenant app | IAM-09, SAAS-03 | averforge-testing | todo | | |
| TEST-04 | P2 | S | MVP | Contract tests: schema validation, plus consumer-driven contracts once there are 2 or more services | API-01 | averforge-testing | todo | | |
| TEST-05 | P2 | M | MVP | Small E2E suite on critical journeys. Flaky tests quarantined and tracked | TEST-01 | averforge-testing | todo | | |
| TEST-06 | P4 | M | MVP | Open-model load tests (smoke, load, stress, spike, soak), including cold-cache runs | PERF-01 | averforge-testing | todo | | |
| TEST-07 | P3 | M | MVP | Migration rehearsal at projected scale: synthetic data before launch, anonymised production snapshots after | DATA-02 | averforge-testing | todo | | |
| TEST-08 | P3 | M | MVP | Automated plus manual accessibility testing | FE-03 | averforge-testing | todo | | |
| TEST-09 | P6 | O | ENT | Mutation testing on billing and authorisation modules | TEST-02 | averforge-testing | todo | | |
| TEST-10 | P2 | M | MVP | Synthetic or anonymised test data. No raw production PII in lower environments | DATA-07 | averforge-testing | todo | | |
| TEST-11 | P5 | S: once data volume justifies it | MVP | Automate the restore check (scheduled job restores the latest backup into a scratch environment and verifies it). Drills themselves are REL-03/07 | DATA-05 | averforge-operate | todo | | |
| GIT-01 | P1 | M | MVP | Trunk-based development. Integrate at least daily. Flags for incomplete work | – | averforge-deploy | todo | | |
| GIT-02 | P1 | M | MVP | Branch rulesets: required review and checks, no force-push | – | averforge-deploy | todo | | |
| GIT-03 | P1 | M | MVP | Review standard ("improves code health"). CODEOWNERS on auth, billing, migrations and infra | – | averforge-deploy | todo | | |
| GIT-04 | P3 | O (MVP) / M (ENT) | ENT | Signed commits and tags | – | averforge-deploy | todo | | |
| GIT-05 | P1 | O | MVP | Conventional Commits driving SemVer and changelogs | – | averforge-deploy | todo | | |
| GIT-06 | P1 | M | MVP | AI-generated code goes through the same review and SAST gates. No secrets in prompts | SEC-04 | averforge-deploy | todo | | |
| GIT-07 | P1 | M | MVP | Monorepo vs polyrepo decision recorded in an ADR | ARCH-02 | averforge-deploy | todo | | |
| CICD-01 | P1 | M | MVP | CI on every PR: build, lint, type-check, tests, plus the SEC-04 scanners. Keep it fast | GIT-02 | averforge-deploy | todo | | |
| CICD-02 | P1 | M | MVP | Build once and promote the same immutable artifact, by digest | CICD-01 | averforge-deploy | todo | | |
| CICD-03 | P1 | M | MVP | Pipeline hardening: pin third-party CI steps by immutable digest/SHA or lockfile, least-privilege default token, OIDC federation to the cloud (no long-lived keys), never run untrusted fork code with secrets (e.g. GitHub `pull_request_target`) | CICD-01 | averforge-deploy | todo | | |
| CICD-04 | P3 | S: enterprise buyers, or CRA/RDPS scope per PRIV-07 | ENT | SBOM (CycloneDX/SPDX) per release, Sigstore signing, SLSA Build L2 → L3 | CICD-02 | averforge-deploy | todo | | |
| CICD-05 | P2 | M | MVP | Automated deploy to staging on merge. Gated, automated production pipeline | CICD-02 | averforge-deploy | todo | | |
| CICD-06 | P5 | O (MVP) / M (ENT) | MVP | Track the five DORA metrics | CICD-05 | averforge-deploy | todo | | |
| CICD-07 | P4 | M | MVP | Release notes. Customer notice for breaking changes | – | averforge-deploy | todo | | |
| CICD-08 | P2 | M | MVP | Automated dependency updates with test-gated merge | CICD-01 | averforge-deploy | todo | | |
| CNT-01 | P1 | M | MVP | All infrastructure as code. No console changes in production | STACK-05 | averforge-deploy | todo | | |
| CNT-02 | P1 | M | MVP | Remote IaC state: locked, encrypted, access-restricted. Secrets kept out of state | CNT-01 | averforge-deploy | todo | | |
| CNT-03 | P1 | S: containers | MVP | Images: minimal base, multi-stage builds, non-root, pinned by digest, rebuilt regularly, scanned | – | averforge-deploy | todo | | |
| CNT-04 | P3 | S: Kubernetes | ENT | Kubernetes hardening: supported minor, Pod Security "restricted", NetworkPolicy, RBAC, admission policy, CIS benchmark | STACK-05 | averforge-deploy | todo | | |
| CNT-05 | P3 | O / S | ENT | GitOps reconciliation and drift detection | CNT-01 | averforge-deploy | todo | | |
| CNT-06 | P3 | S | ENT | Policy as code on IaC (encryption, public exposure, tags) | CNT-01 | averforge-deploy | todo | | |
| CNT-07 | P2 | O | MVP | Ephemeral preview environment per PR | CNT-01 | averforge-deploy | todo | | |
| CNT-08 | P1 | M | MVP | IaC tool licence decision (Terraform 1.6+ is BUSL; OpenTofu is MPL) | STACK-03 | averforge-deploy | todo | | |
| CLD-01 | P1 | M | MVP | Separate accounts or projects for prod, non-prod and backups (M). Dedicated security/log-archive account (ENT). SSO for humans. No root use | – | averforge-deploy | todo | | |
| CLD-02 | P1 | M | MVP | Private subnets for data stores, no public DB endpoints, egress control, least-privilege network rules | CLD-01 | averforge-deploy | todo | | |
| CLD-03 | P2 | M | MVP | CDN, WAF and DDoS protection. Managed TLS with auto-renewal | CLD-02 | averforge-deploy | todo | | |
| CLD-04 | P2 | M | MVP | DNS: registrar lock with MFA, sensible TTLs (short before planned changes). Health-checked data-plane failover with 60–120 s TTLs once there is a failover target (S, with CLD-06) | – | averforge-deploy | todo | | |
| CLD-05 | P1 | M | MVP | Region choice (latency, residency, service availability, cost). Multi-AZ by default | DISC-06 | averforge-deploy | todo | | |
| CLD-06 | P6 | S | ENT | Multi-region (warm standby or active/active) only when the RTO or SLO demands it | REL-01 | averforge-deploy | todo | | |
| CLD-07 | P3 | S (MVP) / M (ENT) | ENT | Per-request service-to-service authentication and authorisation (zero trust) | CLD-02 | averforge-deploy | todo | | |
| CLD-08 | P4 | M | MVP | Quotas and service limits reviewed and raised before launch | – | averforge-deploy | todo | | |
| CLD-09 | P2 | M | MVP | Avoid NAT, cross-zone and egress cost traps (e.g. private/gateway endpoints for object storage) | CLD-02 | averforge-deploy | todo | | |
| DEP-01 | P1 | M | MVP | Dev, staging and prod environments, with staging prod-like and backing services at parity | CNT-01 | averforge-deploy | todo | | |
| DEP-02 | P2 | M | MVP | Config from env/secret store, validated at startup. **Config changes staged like code**, with last-known-good kept | SEC-03 | averforge-deploy | todo | | |
| DEP-03 | P2 | M / S | MVP | Rolling or blue/green deploys (M). Canary with automated analysis and auto-rollback (S: scale or ENT) | CICD-05 | averforge-deploy | todo | | |
| DEP-04 | P2 | M | MVP | Every change rollback-safe (two-phase or expand/contract). Rollback rehearsed | DATA-02 | averforge-deploy | todo | | |
| DEP-05 | P2 | M | MVP | Feature flags with an owner and expiry. Kill switches for risky paths. Vendor-neutral flag API | – | averforge-deploy | todo | | |
| DEP-06 | P5 | S: ENT contracts | ENT | Change-freeze and change-management policy | – | averforge-deploy | todo | | |
| DEP-07 | P2 | M | MVP | Graceful shutdown and startup (drain, readiness). Zero-downtime deploys | API-12 | averforge-deploy | todo | | |
| PERF-01 | P3 | M | MVP | Capacity model from the NFRs (peak RPS, data growth) with headroom and growth alerts. A recorded perf check gates Enterprise changes (perf-budget) | DISC-04 | averforge-operate | todo | | |
| PERF-02 | P2 | M | MVP | Query discipline: EXPLAIN plans, N+1 detection. In a multi-tenant app, indexes for tenant-scoped queries lead with tenant_id | DATA-01 | averforge-operate | todo | | |
| PERF-03 | P3 | M / S | MVP | CDN for static assets (M). App-level cache only when measurements justify it, then with soft and hard TTL, per-key request coalescing, tenant-keyed entries and a cold-cache test (S) | – | averforge-operate | todo | | |
| PERF-04 | P3 | M | MVP | Queue-based load levelling, with consumer concurrency bounded by downstream capacity | API-10 | averforge-operate | todo | | |
| PERF-05 | P3 | S | MVP | Autoscaling with limits. Pre-provision capacity so recovery does not depend on the control plane | – | averforge-operate | todo | | |
| PERF-06 | P3 | S: high or spiky traffic | ENT | Load shedding and backpressure (bounded queue wait, fast-fail spillover) | API-12 | averforge-operate | todo | | |
| OBS-01 | P2 | M | MVP | OpenTelemetry traces, metrics and logs with correlation IDs. tenant_id on spans and logs. A recorded telemetry check gates Enterprise changes (observability) | – | averforge-operate | todo | | |
| OBS-02 | P2 | M | MVP | Structured logs. Never log secrets, tokens or PII. Retention set | – | averforge-operate | todo | | |
| OBS-03 | P3 | M | MVP | SLIs and SLOs per critical journey. Error-budget policy | DISC-04 | averforge-operate | todo | | |
| OBS-04 | P3 | M | MVP | Immutable security and tenant audit log with its own retention | – | averforge-operate | todo | | |
| OBS-05 | P3 | M | MVP | Multi-window burn-rate alerts on symptoms. Every page has a runbook | OBS-03 | averforge-operate | todo | | |
| OBS-06 | P3 | M | MVP | Dashboards: RED per service, USE per resource, business KPIs | OBS-01 | averforge-operate | todo | | |
| OBS-07 | P3 | M | MVP | Cardinality and cost controls. No unbounded metric labels. Sampling policy | OBS-01 | averforge-operate | todo | | |
| OBS-08 | P4 | M | MVP | External synthetic checks. Status page hosted independently of the product's infrastructure | – | averforge-operate | todo | | |
| OBS-09 | P4 | M | MVP | Monitor critical third-party dependencies | INT-01 | averforge-operate | todo | | |
| REL-01 | P1 | M | MVP | RPO and RTO per data class. Choose a DR strategy (backup/restore, pilot light, warm standby, active/active) | DISC-04 | averforge-operate | todo | | |
| REL-02 | P2 | M | MVP | Multi-AZ stateful tier. Static stability | CLD-05 | averforge-operate | todo | | |
| REL-03 | P4 | M | MVP | DR runbook with scripted manual failover, exercised on a schedule | REL-01 | averforge-operate | todo | | |
| REL-04 | P4 | M | MVP | Incident process: severities, Incident Commander, scribe and comms roles, paging, comms templates | OBS-05 | averforge-operate | todo | | |
| REL-05 | P5 | M | MVP | Blameless postmortems with tracked actions | REL-04 | averforge-operate | todo | | |
| REL-06 | P3 | M | MVP | Degradation and isolation: bulkheads, circuit breakers, fail-static on bad config | ARCH-11 | averforge-operate | todo | | |
| REL-07 | P4 | M / S | MVP | At least one game day before launch (M). Recurring chaos experiments with stop conditions (S) | REL-03 | averforge-operate | todo | | |
| REL-08 | P3 | M | MVP | Ransomware resilience: offline encrypted backups and separate credentials | DATA-05 | averforge-operate | todo | | |
| REL-09 | P6 | S: scale | ENT | Cell-based architecture | ARCH-10 | averforge-operate | todo | | |
| PRIV-01 | P1 | M (user accounts alone are personal data) | MVP | Data inventory, records of processing (RoPA) and data-flow map including sub-processors | DISC-06 | averforge-compliance | todo | | |
| PRIV-02 | P1 | M | MVP | Data minimisation and purpose limitation. DPIA for high-risk processing | PRIV-01 | averforge-compliance | todo | | |
| PRIV-03 | P3 | M | MVP | DSAR tooling: export, rectification, erasure (backups put beyond use and expired) | DATA-08 | averforge-compliance | todo | | |
| PRIV-04 | P4 | M | MVP | Breach procedure: GDPR 72 h, DPDP Board report, decision log | REL-04 | averforge-compliance | todo | | |
| PRIV-05 | P4 | M (B2B) | MVP | DPA, sub-processor list with change notice, transfer mechanism (DPF with an SCC fallback) | PRIV-01 | averforge-compliance | todo | | |
| PRIV-06 | P4 | M (EU web) | MVP | Consent and cookie management. Privacy notice | – | averforge-compliance | todo | | |
| PRIV-07 | P1 | M | MVP | Regulatory trigger register: GDPR, Data Act, CRA (RDPS), AI Act, EAA, DPDP, CCPA/state laws, HIPAA, PCI | DISC-06 | averforge-compliance | todo | | |
| PRIV-08 | P6 | S: enterprise sales | ENT | Attestations: SOC 2 Type 1 → Type 2, ISO 27001:2022, ISO 42001 if AI | SEC-02 | averforge-compliance | todo | | |
| PRIV-09 | P2 | S: cards | MVP | Minimise PCI scope: hosted payment fields or redirect, SAQ A eligibility criteria | SAAS-06 | averforge-compliance | todo | | |
| PRIV-10 | P4 | S: consumer-facing EU | MVP | Accessibility conformance statement (EN 301 549) | FE-03 | averforge-compliance | todo | | |
| INT-01 | P1 | M | MVP | Vendor inventory: purpose, data shared, SLA, auth method, owner, exit plan, sub-processor flag | DISC-07 | averforge-backend | todo | | |
| INT-02 | P2 | M | MVP | Adapter per integration with timeouts, retries, circuit breaker, provider-limit awareness and fallback | ARCH-11 | averforge-backend | todo | | |
| INT-03 | P2 | M | MVP | Inbound webhooks: verify the signature over the raw body, timestamp tolerance, dedupe by event ID, ack fast then queue, order-independent | API-10 | averforge-backend | todo | | |
| INT-04 | P2 | M | MVP | Third-party credentials scoped, stored in the secret manager, with a rotation runbook | SEC-03 | averforge-backend | todo | | |
| INT-05 | P4 | M | MVP | Vendor due diligence: lightweight review plus DPA for every processor of personal data (M, GDPR Art. 28). Deep security review of attestation scope for critical vendors (ENT) | INT-01 | averforge-backend | todo | | |
| INT-06 | P2 | M | MVP | Use provider sandboxes. Contract tests. Webhook replay tooling | INT-02 | averforge-backend | todo | | |
| INT-07 | P2 | S | MVP | Customer-system OAuth connections: encrypted tokens, refresh handling, revoke on disconnect | IAM-04 | averforge-backend | todo | | |
| INT-08 | P2 | M | MVP | Transactional email deliverability: SPF, DKIM and DMARC on a dedicated sending subdomain, bounce and complaint handling, suppression lists, mailbox-provider bulk-sender rules, separate streams for transactional vs marketing | INT-02 | averforge-backend | todo | | |
| INT-09 | P2 | S: more than a handful of notification types | MVP | Notifications: one service for email, in-app and push, user preference centre, one-click unsubscribe for non-transactional mail, throttling and digests | INT-08 | averforge-backend | todo | | |
| DOC-01 | P1 | M | MVP | README and onboarding (local setup is scripted). Architecture overview | – | averforge-design | todo | | |
| DOC-02 | P1 | M | MVP | Design docs for significant changes (goals, non-goals, alternatives), alongside ADRs, written to one writing standard in the glossary's terms | – | averforge-design | todo | | |
| DOC-03 | P2 | M | MVP | API reference generated from OpenAPI. Public changelog | API-01 | averforge-backend | todo | | |
| DOC-04 | P3 | M | MVP | A runbook for every alert and operational task, updated whenever it is used | OBS-05 | averforge-operate | todo | | |
| DOC-05 | P2 | M | MVP | Docs as code, reviewed in PRs. User docs organised by a clear type structure (e.g. Diátaxis) | – | averforge-design | todo | | |
| DOC-06 | P1 | M | MVP | Standards enforced by formatters and linters, not prose | – | averforge-design | todo | | |
| DOC-07 | P4 | S: B2B | ENT | Trust/security overview, data-flow and sub-processor documentation | PRIV-05 | averforge-compliance | todo | | |
| COST-01 | P1 | M | MVP | Budgets and anomaly alerts per account from day one | CLD-01 | averforge-deploy | todo | | |
| COST-02 | P1 | M | MVP | Tagging and allocation (env, service, team, tenant where possible). FOCUS-format billing export when using multiple providers or a FinOps tool | CLD-01 | averforge-deploy | todo | | |
| COST-03 | P5 | M (paid) | MVP | Unit economics: cost per tenant and per transaction against price | COST-02 | averforge-deploy | todo | | |
| COST-04 | P2 | M | MVP | Guard against known traps: NAT processing, cross-AZ, egress, public IPv4, log ingestion, metric cardinality, idle non-prod | – | averforge-deploy | todo | | |
| COST-05 | P6 | S | ENT | Commitments only for a measured steady baseline | COST-03 | averforge-deploy | todo | | |
| COST-06 | P5 | M | MVP | Non-prod shutdown schedules, right-sizing, storage lifecycle tiers | – | averforge-deploy | todo | | |
| COST-07 | P6 | S | ENT | FinOps practice (Inform → Optimize → Operate). Monthly review | COST-02 | averforge-deploy | todo | | |
| LCH-01 | P4 | M | MVP | Production Readiness Review: architecture and dependencies, monitoring, emergency response, capacity, change management, performance | all P3 M items | averforge-operate | todo | | |
| LCH-02 | P4 | M | MVP | Launch checklist: failure modes, canaries, staged rollout, spare capacity and growth alerts | LCH-01 | averforge-operate | todo | | |
| LCH-03 | P4 | M | MVP | Peak-load test with a safety factor. Cold start | TEST-06 | averforge-operate | todo | | |
| LCH-04 | P4 | M | MVP | Rollback rehearsed. Kill switches verified | DEP-04 | averforge-operate | todo | | |
| LCH-05 | P5 | S | MVP | Dark launch, then beta cohort, then percentage rollout | DEP-05 | averforge-operate | todo | | |
| LCH-06 | P4 | M | MVP | Support readiness: help desk with tenant context, support-safe data views (no raw PII), escalation path, status page, on-call rota | REL-04 | averforge-operate | todo | | |
| LCH-07 | P4 | M | MVP | Legal readiness: ToS (including acceptable use and enforcement), privacy notice, DPA, SLA terms consistent with the SLOs, and an SLA-credit calculation and claim process | PRIV-05 | averforge-operate | todo | | |
| LCH-08 | P4 | M | MVP | Pre-launch game day (restore, failover, broken dependency, paging) | REL-07 | averforge-operate | todo | | |
| LCH-09 | P5 | M | MVP | Hypercare window with daily review | – | averforge-operate | todo | | |
| MNT-01 | P5 | M | MVP | Track runtime and dependency EOL. Upgrade calendar | STACK-04 | averforge-operate | todo | | |
| MNT-02 | P5 | M | MVP | Risk-based patch SLAs (exploited and exposed first; KEV catalogue as an input) | SEC-14 | averforge-operate | todo | | |
| MNT-03 | P5 | M | MVP | Monthly SLO review. Enforce the error-budget policy | OBS-03 | averforge-operate | todo | | |
| MNT-04 | P5 | M | MVP | Close postmortem actions | REL-05 | averforge-operate | todo | | |
| MNT-05 | P5 | M | MVP | Remove stale flags and dead code | DEP-05 | averforge-operate | todo | | |
| MNT-06 | P5 | S: same trigger as API-08 | MVP | Execute API deprecations per policy | API-08 | averforge-operate | todo | | |
| MNT-07 | P5 | M | MVP | Periodic access reviews (humans, service accounts, vendors) | IAM-12 | averforge-operate | todo | | |
| MNT-08 | P5 | M | MVP | Secret and key rotation schedule | SEC-03 | averforge-operate | todo | | |
| OPS-01 | P4 | S (MVP) / M (ENT) | MVP | Service catalogue: owner, on-call, runbooks, SLOs, dependencies | – | averforge-operate | todo | | |
| OPS-02 | P5 | M | MVP | On-call policy sized to the team: paging hours, escalation path (including vendor or managed support), load tracked per shift, compensation. Google's benchmark (≤ 25% of time on-call, ≤ 2 incidents per 12 h shift) is a target for larger teams, not an MVP rule | REL-04 | averforge-operate | todo | | |
| OPS-03 | P5 | M | MVP | Tech-debt register using the debt quadrant, each row with an owner and a trigger, and code shortcuts naming their row. Capacity reserved every cycle | – | averforge-operate | todo | | |
| OPS-04 | P5 | S: 2 or more teams | ENT | Team-level metrics (DORA, SPACE). Never individual targets | CICD-06 | averforge-operate | todo | | |
| OPS-05 | P5 | M | MVP | Bus factor of at least 2 on every critical system | DOC-04 | averforge-operate | todo | | |
| OPS-06 | P6 | S: multiple teams | ENT | Platform as a product (golden paths) | – | averforge-operate | todo | | |
| OPS-07 | P6 | S: 2 or more teams | ENT | Periodic architecture and ADR review. Component deprecation | ARCH-02 | averforge-operate | todo | | |
