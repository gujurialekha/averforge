# Averforge Blueprint

A practical reference for planning, building, shipping and running a production web application, from a single-tenant app to a multi-tenant SaaS product. Items about tenants apply only when the app is multi-tenant (trigger `S: multi-tenant`). It does not assume a language, framework, cloud provider or database. Real products are named only as examples.

Last reviewed: November 2026.

## How to use this document

- Start with the checklist in section 1. Every item has an ID (for example `SAAS-03`). The ID is the same everywhere in this document and in `averforge-checklist.xlsx`.
- Each item has three tags:
  - **Tag**: **M** mandatory, **S** situational, **O** optional. For an S item the trigger is written next to it, and the item becomes mandatory once the trigger applies.
  - **Tier**: **MVP** means before your first paying or production customers. **ENT** means for enterprise buyers, regulated customers or large scale.
  - **Phase**: when to do it, from P0 to P6 (see the table below and section 3).
- Numbers in square brackets, like [12], refer to [references.md](references.md). Items without a reference are standard engineering practice.
- Versions, dates and regulatory status are as of November 2026. [review-schedule.md](review-schedule.md) lists what to re-check and how often.

  | Phase | Name |
  |---|---|
  | P0 | Discover |
  | P1 | Foundation |
  | P2 | Build |
  | P3 | Harden |
  | P4 | Launch-ready |
  | P5 | Launch and hypercare |
  | P6 | Operate and scale |

## What changed recently, and why it matters

- **Security and identity baselines moved in 2024–2026.** The defaults changed with:
  - NIST's final password guidance;
  - the OAuth security best practice and the browser-app guidance;
  - the OWASP Top 10:2025;
  - WCAG 2.2;
  - INP as a Core Web Vital;
  - PCI DSS 4.0.1;
  - SLSA 1.2.

  You will see them in the IAM, SEC, FE and CICD items.
- **Regulation now reaches ordinary B2B SaaS, but by trigger.**
  - GDPR, the EU Data Act, the California regulations and India's DPDP Rules apply broadly.
  - The Cyber Resilience Act, the Accessibility Act, PCI DSS and HIPAA apply only when their trigger does.

  That is why PRIV-07, a regulatory trigger register, is mandatory from day one.
- **The outages that hurt most were global configuration pushes.**
  - The large 2025 incidents at Cloudflare, Microsoft Azure and Google Cloud started with a configuration or data change that reached every location at once.
  - They spread through shared dependencies such as edge, identity and status pages.
  - Extra regions would not have prevented them. See DEP-02, REL-06 and OBS-08.

  This comes from a handful of public postmortems, not a statistical study.
- **Shared infrastructure is the right default for tenancy.**
  - Start pooled, with a tenant-to-deployment map from day one.
  - Enforce isolation in the application.
  - Use database row-level security, or an equivalent, as a backstop.

---

# 1. Master end-to-end engineering checklist

Columns: **Tag** = M/S/O · **Tier** = MVP/ENT · **Ph** = phase · **Dep** = items to finish first · **Refs** = references.

### 01 Product discovery and requirements (DISC)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| DISC-01 | Problem statement, target segment, outcome metrics (one north-star plus guardrail metrics) | M | MVP | P0 | – | 32 |
| DISC-02 | Four-risk assessment per major feature (value, usability, feasibility, viability). Test the riskiest assumption first | M | MVP | P0 | DISC-01 | 31 |
| DISC-03 | Functional requirements as user stories or jobs with acceptance criteria. Explicit non-goals. A domain glossary and business rules with IDs (BR-001) once the domain has terms or rules worth fixing | M | MVP | P0 | DISC-01 | 28 |
| DISC-04 | NFRs as measurable quality-attribute scenarios: availability SLO, p95/p99 latency, RPO/RTO, throughput, data residency, accessibility level, browser support, retention. Checked against ISO/IEC 25010:2023 | M | MVP | P0 | DISC-01 | 29, 30 |
| DISC-05 | Customer model: B2C, SMB B2B or enterprise. Drives SSO, audit, DPA, residency and tenancy needs | M | MVP | P0 | DISC-01 | – |
| DISC-06 | Regulatory scoping screen: personal data, EU/UK/India/California users, consumer-facing, payments, PHI, AI features, products with a cloud back-end | M | MVP | P0 | DISC-05 | – |
| DISC-07 | Build-vs-buy inventory (identity, billing, tax, email, search, flags, observability) with TCO and exit cost | M | MVP | P0 | DISC-03 | 63, 86, 110 |
| DISC-08 | Delivery plan: milestones, walking skeleton, risk register, team ownership | M | MVP | P0 | DISC-02 | – |
| DISC-09 | Draft unit-economics model (cost to serve per tenant vs price) | S: paid product | MVP | P0 | DISC-07 | 214 |
| DISC-10 | Threat-model kickoff with the four questions | M | MVP | P0 | DISC-04 | 107 |
| DISC-11 | Market and alternatives research with a sourced claims table (no number without a source or a shown estimate; unknown stays unknown) and an alternatives table that includes doing nothing | S: viability or build-vs-buy depends on the market | MVP | P0 | DISC-02 | 280, 281 |

### 02 Architecture (ARCH)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| ARCH-01 | C4 context and container diagrams | M | MVP | P1 | DISC-04 | 8 |
| ARCH-02 | ADR log. One ADR per hard-to-reverse decision. Accepted ADRs are immutable and later superseded | M | MVP | P1 | – | 9–11 |
| ARCH-03 | Modular monolith with enforced module boundaries. Extraction triggers documented | M | MVP | P1 | ARCH-02 | 15–17 |
| ARCH-04 | Tenancy model ADR: pooled by default plus a tenant-to-deployment mapping table | S: multi-tenant | MVP | P1 | DISC-05 | 57, 58, 61, 75 |
| ARCH-05 | Sync/async boundaries. Name the event pattern used (notification, state transfer, event sourcing, CQRS) | M | MVP | P1 | ARCH-03 | 34 |
| ARCH-06 | Transactional outbox for DB write plus event publish. Idempotent consumers | S: any async publish | MVP | P2 | ARCH-05 | 66, 79 |
| ARCH-07 | Sagas with compensating actions for cross-service workflows | S: distributed workflow | ENT | P2 | ARCH-05 | 36 |
| ARCH-08 | Well-Architected self-review against the common pillars (operational excellence, security, reliability, performance, cost, sustainability). Lightweight for MVP | M | MVP | P3 | ARCH-01 | 12, 13, 33 |
| ARCH-09 | Architecture fitness functions in CI (dependency and module rules). Import cycles (`deps`) count | S: two or more modules | MVP | P2 | ARCH-03 | 11 |
| ARCH-10 | Cell or deployment-stamp architecture for blast-radius containment | S: large scale / isolation tier | ENT | P6 | ARCH-04 | 75, 190 |
| ARCH-11 | Dependency failure-mode analysis: timeouts, single-layer retries, circuit breakers, degraded modes | M | MVP | P1 | ARCH-01 | 68, 188 |

### 03 Technology stack (STACK)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| STACK-01 | Weighted evaluation matrix: team skill, hiring, ecosystem, ops burden, licence, security record, managed availability, exit cost | M | MVP | P1 | DISC-07 | 18, 20 |
| STACK-02 | Innovation-token budget (about 3 novel technologies at most) | M | MVP | P1 | STACK-01 | 20 |
| STACK-03 | Licence review of core components (OSI vs BUSL/SSPL/AGPL) recorded in an ADR, with an exit path | M | MVP | P1 | STACK-01 | 21, 22, 47, 166 |
| STACK-04 | Choose versions whose support runway exceeds your upgrade cadence, and plan that cadence (e.g. PostgreSQL majors get 5 years; Kubernetes minors get about 1 year, so plan upgrades several times a year) | M | MVP | P1 | STACK-01 | 53, 143, 242 |
| STACK-05 | Compute model: the lowest-ops option that meets the NFRs (PaaS → containers → Kubernetes) | M | MVP | P1 | STACK-01 | 177, 221 |
| STACK-06 | Internal technology radar (Adopt / Trial / Assess / Caution) | O | ENT | P6 | STACK-01 | 18, 19 |

### 04 Frontend and UX (FE)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| FE-01 | Rendering strategy per route (static for marketing, SSR or CSR for the app) | M | MVP | P1 | ARCH-01 | 26, 37 |
| FE-02 | Performance budgets in CI. Core Web Vitals at p75 field data: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 | M | MVP | P2 | FE-01 | 1–4, 38 |
| FE-03 | WCAG 2.2 AA target. Automated checks in CI plus manual keyboard and screen-reader audit | M | MVP | P2 | DISC-04 | 5, 173, 174 |
| FE-04 | Every component handles all states: loading, empty, error, partial, permission-denied, offline. Design tokens (DTCG 2025.10) | M (states) / O (full design system) | MVP | P2 | FE-03 | 43 |
| FE-05 | Strict CSP (nonce or hash), frame-ancestors, HSTS, nosniff. No tokens in web storage (BFF pattern) | M | MVP | P2 | IAM-04 | 23, 93, 114, 115 |
| FE-06 | Keep server-cache state separate from UI state. Optimistic updates with rollback | M | MVP | P2 | FE-01 | 39 |
| FE-07 | Browser support policy using Baseline | M | MVP | P1 | – | 27 |
| FE-08 | Store UTC instants plus IANA zone IDs (M). Externalise strings and use CLDR-backed formatting (S: multi-locale) | M / S | MVP | P2 | – | 40–42 |
| FE-09 | Front-end error and real-user monitoring with private source maps and release tags | M | MVP | P3 | OBS-01 | – |
| FE-10 | Client validation for UX only. The server is authoritative | M | MVP | P2 | API-03 | 117 |
| FE-11 | Native or mobile clients: forced-upgrade and version-skew policy (old clients cannot be redeployed), in-app account deletion where app stores require it, push credentials in the secret store | S: mobile/desktop clients | MVP | P2 | API-08 | – |
| FE-12 | Responsive layout: content-first breakpoints, container queries for components, no two-way scrolling at 320 CSS px or 400% zoom, text usable at 200%, pointer targets at least 24×24 CSS px, nothing hover-only; checked at set widths | M | MVP | P2 | FE-03 | 272, 273, 274, 275, 276 |

### 05 Backend and API (API)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| API-01 | Contract first (OpenAPI 3.1/3.2), reviewed and linted in CI | M | MVP | P1 | ARCH-01 | 52, 71 |
| API-02 | API style: REST/JSON for public APIs. GraphQL only with depth and cost limits plus per-object authorisation. gRPC for internal calls (browsers need a gRPC-Web proxy) | M | MVP | P1 | API-01 | 76, 77, 88 |
| API-03 | Schema validation at every trust boundary. Size limits. Reject unknown fields | M | MVP | P2 | API-01 | 116, 117 |
| API-04 | Errors as RFC 9457 Problem Details. No internals in responses | M | MVP | P2 | API-01 | 48, 95 |
| API-05 | Idempotency keys on retried unsafe operations: store the first response, compare parameters, expire keys | M | MVP | P2 | DATA-01 | 49, 62 |
| API-06 | Opaque cursor pagination with a default and a maximum page size. Authorise every page | M | MVP | P2 | API-01 | 73 |
| API-07 | Per-tenant, per-user and per-key rate limits and quotas. 429 plus Retry-After | M | MVP | P2 | SAAS-05 | 51, 118 |
| API-08 | Versioning and deprecation policy. Deprecation (RFC 9745) and Sunset (RFC 8594) headers. Published support window | S: public or partner API (M once external clients exist) | MVP | P2 | API-01 | 50, 69, 264, 265 |
| API-09 | Timeouts on every outbound call. Retry only idempotent calls, at one layer, with capped exponential backoff, jitter and a retry budget | M | MVP | P2 | ARCH-11 | 188 |
| API-10 | Background and scheduled jobs: at-least-once delivery, idempotent handlers, DLQ with alarm and redrive. Scheduled jobs get a single-runner guarantee (lock or leader), missed-run heartbeat alerts, explicit time zone and backfill rules | M | MVP | P2 | ARCH-05 | 78, 79 |
| API-11 | Outbound webhooks following the community Standard Webhooks spec (signed, retried over days, disabled on 410, SSRF-safe sender) | S: offering webhooks | MVP | P2 | INT-02 | 59, 60, 116 |
| API-12 | Liveness vs readiness endpoints (readiness also checks critical dependencies). Bounded in-process work queues. Load shedding itself is PERF-06 | M | MVP | P2 | – | 208 |
| API-13 | File uploads: direct-to-object-storage with scoped, short-lived presigned URLs. Size and type limits checked by content (magic bytes), malware scanning, per-tenant storage paths and quotas, user content served from a separate domain | S: user uploads | MVP | P2 | API-03 | 116, 117 |

### 06 Data (DATA)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| DATA-01 | Data model with the key strategy decided in an ADR (bigint identity or UUIDv7). IDs are never security capabilities. In a multi-tenant app, tenant_id on every tenant-owned table | M | MVP | P1 | ARCH-02, ARCH-04 | 54, 56 |
| DATA-02 | Migrations as code with expand/contract. Bound DDL lock waits and statement time (e.g. PostgreSQL lock_timeout/statement_timeout). Batched backfills run outside the deploy | M | MVP | P2 | DATA-01 | 70, 150, 156 |
| DATA-03 | Integrity in the DB: FK, unique (tenant-scoped), CHECK and NOT NULL constraints | M | MVP | P2 | DATA-01 | – |
| DATA-04 | Connection pooling. Under transaction-level pooling keep no session state and scope tenant context to the transaction (e.g. PostgreSQL SET LOCAL) | M | MVP | P2 | DATA-01 | 67 |
| DATA-05 | Point-in-time recovery (base backup plus continuous transaction-log archiving, e.g. PostgreSQL WAL). Alert on archive gaps. Encrypted copy in a separate account plus an offline copy. **Enabled before any real customer data lands** | M | MVP | P2 | – | 80, 189, 202 |
| DATA-06 | Scheduled restore drills that measure RPO and RTO | M | MVP | P4 | DATA-05 | 189 |
| DATA-07 | Data classification. Encryption in transit and at rest. Field-level encryption for high-sensitivity fields | M | MVP | P2 | DISC-06 | 111 |
| DATA-08 | Retention schedule in code; backups expire (M). Soft delete only where undo or recovery is required, always followed by a scheduled hard purge (S: undo or recovery) | M / S | MVP | P3 | PRIV-01 | 83, 266, 269 |
| DATA-09 | Read replicas with read-your-writes routing and lag alerts | S: read scaling | ENT | P6 | PERF-03 | 81, 217 |
| DATA-10 | Partitioning when a table outgrows memory. Sharding only after partitioning is exhausted | S: scale | ENT | P6 | DATA-09 | 82, 218 |
| DATA-11 | DB major-version upgrade plan within the support window | M | MVP | P5 | STACK-04 | 53 |
| DATA-12 | Analytics separated from OLTP (replica, warehouse or CDC) | S: reporting load | ENT | P6 | DATA-09 | – |

### 07 Identity and access (IAM)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| IAM-01 | Adopt a proven identity provider or library. Never hand-roll crypto, sessions or SAML parsing | M | MVP | P1 | DISC-07 | 110, 113 |
| IAM-02 | Passwords per NIST SP 800-63B-4: at least 15 characters single-factor (8 if only used within MFA). No composition rules. No periodic rotation. Breached-password blocklist | M | MVP | P2 | IAM-01 | 89, 118 |
| IAM-03 | MFA for everyone. Offer a phishing-resistant option (passkeys/WebAuthn). Tenant admins can enforce MFA | M | MVP | P2 | IAM-01 | 89, 108 |
| IAM-04 | OAuth/OIDC per RFC 9700: authorization code plus PKCE, exact redirect matching, no implicit grant. BFF for browser apps (RFC 10017) | M | MVP | P2 | IAM-01 | 91, 93 |
| IAM-05 | Sessions: rotate the ID on login or privilege change. Secure, HttpOnly, SameSite cookies. Idle and absolute timeouts. Server-side revocation | M | MVP | P2 | IAM-01 | 101 |
| IAM-06 | CSRF tokens for cookie-authenticated requests. SameSite as an extra layer only | M | MVP | P2 | IAM-05 | 100 |
| IAM-07 | Defences against credential stuffing and brute force. Generic error messages. Not IP-only throttling | M | MVP | P2 | IAM-02 | 118, 119 |
| IAM-08 | Account recovery at least as strong as primary authentication. No downgrade paths | M | MVP | P2 | IAM-03 | 109 |
| IAM-09 | Authorisation: deny by default. One central policy check in the data-access path. Tenant-scoped RBAC first, ReBAC/ABAC when sharing or hierarchy demands it | M | MVP | P1 | ARCH-04 | 102, 103, 120, 121 |
| IAM-10 | Enterprise SSO (SAML 2.0 / OIDC) with signature-wrapping-safe libraries. SCIM 2.0 provisioning and deprovisioning | S: enterprise buyers | ENT | P6 | IAM-01 | 105, 113 |
| IAM-11 | Support impersonation: off by default, tenant-consented, time-boxed, both identities audited | S: support access | MVP | P3 | IAM-09 | 123 |
| IAM-12 | Break-glass access that is independent of the main identity provider and the main provider path. Alerting and attributable | M | MVP | P3 | IAM-01 | 123, 183 |
| IAM-13 | Machine identities: short-lived workload credentials. Hashed, prefixed, scoped, rotatable API keys | M | MVP | P2 | SEC-03 | 111 |
| IAM-14 | Federation-ready identity model from day one: users linked to external identities, per-tenant IdP configuration, verified email domains, so SSO (IAM-10) can be added without migration | S: B2B or multi-tenant | MVP | P1 | IAM-01 | 105, 113 |

### 08 SaaS-specific (SAAS)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| SAAS-01 | Tenant (organisation or workspace) as a first-class entity. Users belong to many tenants with roles. Invites. Ownership transfer | S: multi-tenant | MVP | P2 | DATA-01 | 61 |
| SAAS-02 | Resolve tenant context once per request and propagate it to the DB (transaction-scoped), logs, traces and jobs | S: multi-tenant | MVP | P2 | SAAS-01 | 55, 67 |
| SAAS-03 | Isolation in the data-access layer, plus a DB-enforced backstop where the engine supports it (e.g. PostgreSQL RLS with FORCE and WITH CHECK, app role not the table owner), or schema/DB-per-tenant | S: multi-tenant | MVP | P2 | SAAS-02 | 55, 65, 74, 97 |
| SAAS-04 | Idempotent, automated tenant provisioning | S: multi-tenant | MVP | P2 | SAAS-01 | 61 |
| SAAS-05 | Entitlements: server-side feature gates and limits, separate from billing-provider state and synced by webhooks | S: paid or tiered plans | MVP | P2 | SAAS-01 | 63 |
| SAAS-06 | Billing: subscriptions, proration (pin the preview timestamp), dunning, failed-payment states, credit notes, strong customer authentication (e.g. PSD2 SCA/3DS), disputes/chargebacks. Order-independent, idempotent webhook handlers | S: paid | MVP | P2 | SAAS-05 | 63, 64, 72, 84 |
| SAAS-07 | Usage metering: idempotent events, late-event handling, reconciliation against invoices | S: usage pricing | MVP | P2 | SAAS-05 | 63 |
| SAAS-08 | Tax: decide merchant of record vs processor. VAT/GST registration (e.g. EU OSS). B2B reverse charge and tax-ID capture | S: paid cross-border | MVP | P2 | SAAS-06 | 85, 86 |
| SAAS-09 | Noisy-neighbour controls: per-tenant quotas, job fairness, statement timeouts | S: multi-tenant | MVP | P3 | API-07 | 58 |
| SAAS-10 | Tenant export in machine-readable form and offboarding deletion. EU Data Act switching support when offering the service in the EU | S: multi-tenant | MVP | P3 | DATA-08 | 229, 230 |
| SAAS-11 | Customer-visible tenant audit log | S: MVP if B2B / M for ENT | ENT | P3 | OBS-04 | 197 |
| SAAS-12 | Move tenants between pool and silo/stamp. Per-tenant backup and restore | S: enterprise tier | ENT | P6 | ARCH-10 | 58, 75 |
| SAAS-13 | Internal admin console with least privilege and full audit | M | MVP | P3 | IAM-09 | – |
| SAAS-14 | Per-tenant data residency (region pinning) | S: residency demands | ENT | P6 | ARCH-04 | 221 |
| SAAS-15 | Abuse and fraud controls: bot protection on sign-up, disposable-email and card-testing defences, trial and free-tier limits, account-farm detection, acceptable-use enforcement and takedown workflow | S: free tier, trial or self-serve sign-up | MVP | P2 | SAAS-05 | 118 |
| SAAS-16 | Customer data import: bulk/CSV import with validation, dry run, idempotent re-import, error reports, and a migration path from common competitor formats | S: onboarding needs existing data | MVP | P2 | API-03 | – |
| SAAS-17 | Enterprise security controls: customer-managed keys (BYOK/CMK), audit-log streaming to the customer's SIEM, IP allowlisting, legal hold, sanctions/export-control screening at sign-up | S: enterprise or regulated buyers | ENT | P6 | SAAS-11 | – |

### 09 Application security (SEC)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| SEC-01 | Threat model per trust boundary or major feature, updated on change | M | MVP | P1 | DISC-10 | 107 |
| SEC-02 | Requirements baseline: ASVS 5.0 (L1 minimum; L2 for sensitive data) mapped to OWASP Top 10:2025 and the API Top 10 | M | MVP | P1 | SEC-01 | 94, 96, 97 |
| SEC-03 | Secrets in a secrets manager or KMS. Never in code, images, IaC state or logs. Rotation and least privilege. Root of trust documented: first credential bootstrap, KMS key policy, deletion protection, recovery if the secret store or key is lost | M | MVP | P1 | – | 111, 165 |
| SEC-04 | SAST, SCA, secret scanning with push protection, and IaC scanning in CI. Block merges on critical findings | M | MVP | P1 | CICD-01 | 112, 171 |
| SEC-05 | Authenticated DAST against staging | S→M before GA | MVP | P3 | DEP-01 | 122 |
| SEC-06 | SSRF controls: allowlist, validate resolved IPs, block metadata endpoints, egress proxy | S: server fetches URLs | MVP | P2 | API-03 | 116 |
| SEC-07 | XSS controls: contextual encoding, framework auto-escaping, CSP | M | MVP | P2 | FE-05 | 115, 117 |
| SEC-08 | Fail closed. Central exception handling (OWASP A10:2025) | M | MVP | P2 | API-04 | 95 |
| SEC-09 | Security event logging (authentication, authorisation failures, admin actions) with alerting | M | MVP | P3 | OBS-02 | 94, 197 |
| SEC-10 | Third-party penetration test (WSTG scope including cross-tenant tests) before GA, then annually and after major change | S: B2B/enterprise buyers, sensitive data or compliance (M for ENT). Otherwise an internal WSTG-based test at minimum | MVP | P4 | SEC-05 | 122 |
| SEC-11 | Vulnerability disclosure policy and security.txt. Bug bounty later | M (VDP) / O (bounty) | MVP | P4 | – | 106 |
| SEC-12 | LLM feature controls (OWASP LLM Top 10 2025): prompt injection, excessive agency, output handling, unbounded consumption. EU AI Act Art. 50 transparency: tell users they are interacting with AI, and mark or label generated content (applies since 2026-08-02; the marking grace period for existing systems ends 2026-12-02) | S: AI features | MVP | P2 | SEC-01 | 98, 271 |
| SEC-13 | Secure-by-default product settings (MFA available, no default credentials, audit logs in the base tier) | M | MVP | P2 | – | 99 |
| SEC-14 | Risk-based vulnerability remediation SLA defined (exploited plus exposed first). MNT-02 runs it | M | MVP | P3 | SEC-04 | 232 |

### 10 Testing and QA (TEST)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| TEST-01 | Test strategy: test shape per architecture, quality gates, ownership. Each code change records its new test failing first and passing after (Red, Green) | M | MVP | P1 | ARCH-03 | 140, 141 |
| TEST-02 | Unit tests plus integration tests against real backing services (the same engine and version as production) | M | MVP | P2 | TEST-01 | 140, 158 |
| TEST-03 | Isolation suite: every endpoint called with another user's IDs, and another tenant's IDs in a multi-tenant app | M | MVP | P2 | IAM-09, SAAS-03 | 97, 102 |
| TEST-04 | Contract tests: schema validation, plus consumer-driven contracts once there are 2 or more services | S | MVP | P2 | API-01 | 142 |
| TEST-05 | Small E2E suite on critical journeys. Flaky tests quarantined and tracked | M | MVP | P2 | TEST-01 | 140, 176 |
| TEST-06 | Open-model load tests (smoke, load, stress, spike, soak), including cold-cache runs | M | MVP | P4 | PERF-01 | 172, 206, 222 |
| TEST-07 | Migration rehearsal at projected scale: synthetic data before launch, anonymised production snapshots after | M | MVP | P3 | DATA-02 | 70 |
| TEST-08 | Automated plus manual accessibility testing | M | MVP | P3 | FE-03 | 173, 174 |
| TEST-09 | Mutation testing on billing and authorisation modules | O | ENT | P6 | TEST-02 | 175 |
| TEST-10 | Synthetic or anonymised test data. No raw production PII in lower environments | M | MVP | P2 | DATA-07 | – |
| TEST-11 | Automate the restore check (scheduled job restores the latest backup into a scratch environment and verifies it). Drills themselves are REL-03/07 | S: once data volume justifies it | MVP | P5 | DATA-05 | 189, 202 |

### 11 Git and code review (GIT)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| GIT-01 | Trunk-based development. Integrate at least daily. Flags for incomplete work | M | MVP | P1 | – | 136, 137, 151 |
| GIT-02 | Branch rulesets: required review and checks, no force-push | M | MVP | P1 | – | 169 |
| GIT-03 | Review standard ("improves code health"). CODEOWNERS on auth, billing, migrations and infra | M | MVP | P1 | – | 138 |
| GIT-04 | Signed commits and tags | O (MVP) / M (ENT) | ENT | P3 | – | 170 |
| GIT-05 | Conventional Commits driving SemVer and changelogs | O | MVP | P1 | – | 139 |
| GIT-06 | AI-generated code goes through the same review and SAST gates. No secrets in prompts | M | MVP | P1 | SEC-04 | 124, 125, 152 |
| GIT-07 | Monorepo vs polyrepo decision recorded in an ADR | M | MVP | P1 | ARCH-02 | – |

### 12 CI/CD and release (CICD)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| CICD-01 | CI on every PR: build, lint, type-check, tests, plus the SEC-04 scanners. Keep it fast | M | MVP | P1 | GIT-02 | 128 |
| CICD-02 | Build once and promote the same immutable artifact, by digest | M | MVP | P1 | CICD-01 | 149, 158 |
| CICD-03 | Pipeline hardening: pin third-party CI steps by immutable digest/SHA or lockfile, least-privilege default token, OIDC federation to the cloud (no long-lived keys), never run untrusted fork code with secrets (e.g. GitHub `pull_request_target`) | M | MVP | P1 | CICD-01 | 128–130, 135 |
| CICD-04 | SBOM (CycloneDX/SPDX) per release, Sigstore signing, SLSA Build L2 → L3 | S: enterprise buyers, or CRA/RDPS scope per PRIV-07 | ENT | P3 | CICD-02 | 132, 133, 159, 167, 168 |
| CICD-05 | Automated deploy to staging on merge. Gated, automated production pipeline | M | MVP | P2 | CICD-02 | 157 |
| CICD-06 | Track the five DORA metrics | O (MVP) / M (ENT) | MVP | P5 | CICD-05 | 126 |
| CICD-07 | Release notes. Customer notice for breaking changes | M | MVP | P4 | – | 264 |
| CICD-08 | Automated dependency updates with test-gated merge | M | MVP | P2 | CICD-01 | 131 |

### 13 Containers and infrastructure as code (CNT)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| CNT-01 | All infrastructure as code. No console changes in production | M | MVP | P1 | STACK-05 | 144, 146 |
| CNT-02 | Remote IaC state: locked, encrypted, access-restricted. Secrets kept out of state | M | MVP | P1 | CNT-01 | 165 |
| CNT-03 | Images: minimal base, multi-stage builds, non-root, pinned by digest, rebuilt regularly, scanned | S: containers | MVP | P1 | – | 149 |
| CNT-04 | Kubernetes hardening: supported minor, Pod Security "restricted", NetworkPolicy, RBAC, admission policy, CIS benchmark | S: Kubernetes | ENT | P3 | STACK-05 | 143, 160–164 |
| CNT-05 | GitOps reconciliation and drift detection | O / S | ENT | P3 | CNT-01 | 146, 147 |
| CNT-06 | Policy as code on IaC (encryption, public exposure, tags) | S | ENT | P3 | CNT-01 | 163, 164 |
| CNT-07 | Ephemeral preview environment per PR | O | MVP | P2 | CNT-01 | – |
| CNT-08 | IaC tool licence decision (Terraform 1.6+ is BUSL; OpenTofu is MPL) | M | MVP | P1 | STACK-03 | 144, 166 |

### 14 Cloud infrastructure and networking (CLD)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| CLD-01 | Separate accounts or projects for prod, non-prod and backups (M). Dedicated security/log-archive account (ENT). SSO for humans. No root use | M | MVP | P1 | – | 189, 216 |
| CLD-02 | Private subnets for data stores, no public DB endpoints, egress control, least-privilege network rules | M | MVP | P1 | CLD-01 | 195 |
| CLD-03 | CDN, WAF and DDoS protection. Managed TLS with auto-renewal | M | MVP | P2 | CLD-02 | 114 |
| CLD-04 | DNS: registrar lock with MFA, sensible TTLs (short before planned changes). Health-checked data-plane failover with 60–120 s TTLs once there is a failover target (S, with CLD-06) | M | MVP | P2 | – | 220 |
| CLD-05 | Region choice (latency, residency, service availability, cost). Multi-AZ by default | M | MVP | P1 | DISC-06 | 191, 221 |
| CLD-06 | Multi-region (warm standby or active/active) only when the RTO or SLO demands it | S | ENT | P6 | REL-01 | 189, 191 |
| CLD-07 | Per-request service-to-service authentication and authorisation (zero trust) | S (MVP) / M (ENT) | ENT | P3 | CLD-02 | 195 |
| CLD-08 | Quotas and service limits reviewed and raised before launch | M | MVP | P4 | – | 216 |
| CLD-09 | Avoid NAT, cross-zone and egress cost traps (e.g. private/gateway endpoints for object storage) | M | MVP | P2 | CLD-02 | 194 |

### 15 Deployment and production configuration (DEP)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| DEP-01 | Dev, staging and prod environments, with staging prod-like and backing services at parity | M | MVP | P1 | CNT-01 | 158 |
| DEP-02 | Config from env/secret store, validated at startup. **Config changes staged like code**, with last-known-good kept | M | MVP | P2 | SEC-03 | 179, 181–183 |
| DEP-03 | Rolling or blue/green deploys (M). Canary with automated analysis and auto-rollback (S: scale or ENT) | M / S | MVP | P2 | CICD-05 | 153–155, 157 |
| DEP-04 | Every change rollback-safe (two-phase or expand/contract). Rollback rehearsed | M | MVP | P2 | DATA-02 | 150, 156 |
| DEP-05 | Feature flags with an owner and expiry. Kill switches for risky paths. Vendor-neutral flag API | M | MVP | P2 | – | 148, 151 |
| DEP-06 | Change-freeze and change-management policy | S: ENT contracts | ENT | P5 | – | – |
| DEP-07 | Graceful shutdown and startup (drain, readiness). Zero-downtime deploys | M | MVP | P2 | API-12 | 198 |

### 16 Performance and scalability (PERF)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| PERF-01 | Capacity model from the NFRs (peak RPS, data growth) with headroom and growth alerts. A recorded perf check gates Enterprise changes (perf-budget) | M | MVP | P3 | DISC-04 | 234 |
| PERF-02 | Query discipline: EXPLAIN plans, N+1 detection. In a multi-tenant app, indexes for tenant-scoped queries lead with tenant_id | M | MVP | P2 | DATA-01 | 55, 65 |
| PERF-03 | CDN for static assets (M). App-level cache only when measurements justify it, then with soft and hard TTL, per-key request coalescing, tenant-keyed entries and a cold-cache test (S) | M / S | MVP | P3 | – | 207 |
| PERF-04 | Queue-based load levelling, with consumer concurrency bounded by downstream capacity | M | MVP | P3 | API-10 | 205 |
| PERF-05 | Autoscaling with limits. Pre-provision capacity so recovery does not depend on the control plane | S | MVP | P3 | – | 178, 219 |
| PERF-06 | Load shedding and backpressure (bounded queue wait, fast-fail spillover) | S: high or spiky traffic | ENT | P3 | API-12 | 208 |

### 17 Observability (OBS)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| OBS-01 | OpenTelemetry traces, metrics and logs with correlation IDs. tenant_id on spans and logs. A recorded telemetry check gates Enterprise changes (observability) | M | MVP | P2 | – | 184, 204 |
| OBS-02 | Structured logs. Never log secrets, tokens or PII. Retention set | M | MVP | P2 | – | 197 |
| OBS-03 | SLIs and SLOs per critical journey. Error-budget policy | M | MVP | P3 | DISC-04 | 187 |
| OBS-04 | Immutable security and tenant audit log with its own retention | M | MVP | P3 | – | 197 |
| OBS-05 | Multi-window burn-rate alerts on symptoms. Every page has a runbook | M | MVP | P3 | OBS-03 | 44, 186, 196 |
| OBS-06 | Dashboards: RED per service, USE per resource, business KPIs | M | MVP | P3 | OBS-01 | 201, 209 |
| OBS-07 | Cardinality and cost controls. No unbounded metric labels. Sampling policy | M | MVP | P3 | OBS-01 | 203, 210 |
| OBS-08 | External synthetic checks. Status page hosted independently of the product's infrastructure | M | MVP | P4 | – | 180, 256 |
| OBS-09 | Monitor critical third-party dependencies | M | MVP | P4 | INT-01 | – |

### 18 Reliability and DR (REL)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| REL-01 | RPO and RTO per data class. Choose a DR strategy (backup/restore, pilot light, warm standby, active/active) | M | MVP | P1 | DISC-04 | 189 |
| REL-02 | Multi-AZ stateful tier. Static stability | M | MVP | P2 | CLD-05 | 198, 219 |
| REL-03 | DR runbook with scripted manual failover, exercised on a schedule | M | MVP | P4 | REL-01 | 189 |
| REL-04 | Incident process: severities, Incident Commander, scribe and comms roles, paging, comms templates | M | MVP | P4 | OBS-05 | 200, 211, 256 |
| REL-05 | Blameless postmortems with tracked actions | M | MVP | P5 | REL-04 | 239 |
| REL-06 | Degradation and isolation: bulkheads, circuit breakers, fail-static on bad config | M | MVP | P3 | ARCH-11 | 68, 183 |
| REL-07 | At least one game day before launch (M). Recurring chaos experiments with stop conditions (S) | M / S | MVP | P4 | REL-03 | 199, 257, 258 |
| REL-08 | Ransomware resilience: offline encrypted backups and separate credentials | M | MVP | P3 | DATA-05 | 202 |
| REL-09 | Cell-based architecture | S: scale | ENT | P6 | ARCH-10 | 190 |

### 19 Privacy and compliance (PRIV)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| PRIV-01 | Data inventory, records of processing (RoPA) and data-flow map including sub-processors | M (user accounts alone are personal data) | MVP | P1 | DISC-06 | 243, 267 |
| PRIV-02 | Data minimisation and purpose limitation. DPIA for high-risk processing | M | MVP | P1 | PRIV-01 | 269 |
| PRIV-03 | DSAR tooling: export, rectification, erasure (backups put beyond use and expired) | M | MVP | P3 | DATA-08 | 83, 266 |
| PRIV-04 | Breach procedure: GDPR 72 h, DPDP Board report, decision log | M | MVP | P4 | REL-04 | 243, 244 |
| PRIV-05 | DPA, sub-processor list with change notice, transfer mechanism (DPF with an SCC fallback) | M (B2B) | MVP | P4 | PRIV-01 | 228, 267, 268 |
| PRIV-06 | Consent and cookie management. Privacy notice | M (EU web) | MVP | P4 | – | – |
| PRIV-07 | Regulatory trigger register: GDPR, Data Act, CRA (RDPS), AI Act, EAA, DPDP, CCPA/state laws, HIPAA, PCI | M | MVP | P1 | DISC-06 | – |
| PRIV-08 | Attestations: SOC 2 Type 1 → Type 2, ISO 27001:2022, ISO 42001 if AI | S: enterprise sales | ENT | P6 | SEC-02 | 247, 250–252 |
| PRIV-09 | Minimise PCI scope: hosted payment fields or redirect, SAQ A eligibility criteria | S: cards | MVP | P2 | SAAS-06 | 231 |
| PRIV-10 | Accessibility conformance statement (EN 301 549) | S: consumer-facing EU | MVP | P4 | FE-03 | 249, 255 |

### 20 Third-party integrations (INT)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| INT-01 | Vendor inventory: purpose, data shared, SLA, auth method, owner, exit plan, sub-processor flag | M | MVP | P1 | DISC-07 | 87 |
| INT-02 | Adapter per integration with timeouts, retries, circuit breaker, provider-limit awareness and fallback | M | MVP | P2 | ARCH-11 | 68, 188 |
| INT-03 | Inbound webhooks: verify the signature over the raw body, timestamp tolerance, dedupe by event ID, ack fast then queue, order-independent | M | MVP | P2 | API-10 | 59, 72 |
| INT-04 | Third-party credentials scoped, stored in the secret manager, with a rotation runbook | M | MVP | P2 | SEC-03 | 111, 129 |
| INT-05 | Vendor due diligence: lightweight review plus DPA for every processor of personal data (M, GDPR Art. 28). Deep security review of attestation scope for critical vendors (ENT) | M | MVP | P4 | INT-01 | 87, 251, 267 |
| INT-06 | Use provider sandboxes. Contract tests. Webhook replay tooling | M | MVP | P2 | INT-02 | – |
| INT-07 | Customer-system OAuth connections: encrypted tokens, refresh handling, revoke on disconnect | S | MVP | P2 | IAM-04 | 91 |
| INT-08 | Transactional email deliverability: SPF, DKIM and DMARC on a dedicated sending subdomain, bounce and complaint handling, suppression lists, mailbox-provider bulk-sender rules, separate streams for transactional vs marketing | M | MVP | P2 | INT-02 | – |
| INT-09 | Notifications: one service for email, in-app and push, user preference centre, one-click unsubscribe for non-transactional mail, throttling and digests | S: more than a handful of notification types | MVP | P2 | INT-08 | – |

### 21 Documentation and standards (DOC)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| DOC-01 | README and onboarding (local setup is scripted). Architecture overview | M | MVP | P1 | – | – |
| DOC-02 | Design docs for significant changes (goals, non-goals, alternatives), alongside ADRs, written to one writing standard in the glossary's terms | M | MVP | P1 | – | 28 |
| DOC-03 | API reference generated from OpenAPI. Public changelog | M | MVP | P2 | API-01 | 52 |
| DOC-04 | A runbook for every alert and operational task, updated whenever it is used | M | MVP | P3 | OBS-05 | 44 |
| DOC-05 | Docs as code, reviewed in PRs. User docs organised by a clear type structure (e.g. Diátaxis) | M | MVP | P2 | – | 14, 25 |
| DOC-06 | Standards enforced by formatters and linters, not prose | M | MVP | P1 | – | – |
| DOC-07 | Trust/security overview, data-flow and sub-processor documentation | S: B2B | ENT | P4 | PRIV-05 | – |

### 22 Cost (COST)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| COST-01 | Budgets and anomaly alerts per account from day one | M | MVP | P1 | CLD-01 | 192 |
| COST-02 | Tagging and allocation (env, service, team, tenant where possible). FOCUS-format billing export when using multiple providers or a FinOps tool | M | MVP | P1 | CLD-01 | 192, 193, 213 |
| COST-03 | Unit economics: cost per tenant and per transaction against price | M (paid) | MVP | P5 | COST-02 | 214 |
| COST-04 | Guard against known traps: NAT processing, cross-AZ, egress, public IPv4, log ingestion, metric cardinality, idle non-prod | M | MVP | P2 | – | 194, 210 |
| COST-05 | Commitments only for a measured steady baseline | S | ENT | P6 | COST-03 | 215 |
| COST-06 | Non-prod shutdown schedules, right-sizing, storage lifecycle tiers | M | MVP | P5 | – | – |
| COST-07 | FinOps practice (Inform → Optimize → Operate). Monthly review | S | ENT | P6 | COST-02 | 192 |

### 23 Production readiness and launch (LCH)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| LCH-01 | Production Readiness Review: architecture and dependencies, monitoring, emergency response, capacity, change management, performance | M | MVP | P4 | all P3 M items | 233 |
| LCH-02 | Launch checklist: failure modes, canaries, staged rollout, spare capacity and growth alerts | M | MVP | P4 | LCH-01 | 234 |
| LCH-03 | Peak-load test with a safety factor. Cold start | M | MVP | P4 | TEST-06 | 206, 222 |
| LCH-04 | Rollback rehearsed. Kill switches verified | M | MVP | P4 | DEP-04 | 156 |
| LCH-05 | Dark launch, then beta cohort, then percentage rollout | S | MVP | P5 | DEP-05 | 259, 260 |
| LCH-06 | Support readiness: help desk with tenant context, support-safe data views (no raw PII), escalation path, status page, on-call rota | M | MVP | P4 | REL-04 | 256, 262 |
| LCH-07 | Legal readiness: ToS (including acceptable use and enforcement), privacy notice, DPA, SLA terms consistent with the SLOs, and an SLA-credit calculation and claim process | M | MVP | P4 | PRIV-05 | – |
| LCH-08 | Pre-launch game day (restore, failover, broken dependency, paging) | M | MVP | P4 | REL-07 | 258 |
| LCH-09 | Hypercare window with daily review | M | MVP | P5 | – | – |

### 24 Post-launch maintenance (MNT)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| MNT-01 | Track runtime and dependency EOL. Upgrade calendar | M | MVP | P5 | STACK-04 | 242 |
| MNT-02 | Risk-based patch SLAs (exploited and exposed first; KEV catalogue as an input) | M | MVP | P5 | SEC-14 | 232 |
| MNT-03 | Monthly SLO review. Enforce the error-budget policy | M | MVP | P5 | OBS-03 | 187 |
| MNT-04 | Close postmortem actions | M | MVP | P5 | REL-05 | 239 |
| MNT-05 | Remove stale flags and dead code | M | MVP | P5 | DEP-05 | 151 |
| MNT-06 | Execute API deprecations per policy | S: same trigger as API-08 | MVP | P5 | API-08 | 264, 265 |
| MNT-07 | Periodic access reviews (humans, service accounts, vendors) | M | MVP | P5 | IAM-12 | – |
| MNT-08 | Secret and key rotation schedule | M | MVP | P5 | SEC-03 | 111 |

### 25 Engineering operations and ownership (OPS)
| ID | Item | Tag | Tier | Ph | Dep | Refs |
|---|---|---|---|---|---|---|
| OPS-01 | Service catalogue: owner, on-call, runbooks, SLOs, dependencies | S (MVP) / M (ENT) | MVP | P4 | – | 238 |
| OPS-02 | On-call policy sized to the team: paging hours, escalation path (including vendor or managed support), load tracked per shift, compensation. Google's benchmark (≤ 25% of time on-call, ≤ 2 incidents per 12 h shift) is a target for larger teams, not an MVP rule | M | MVP | P5 | REL-04 | 262 |
| OPS-03 | Tech-debt register using the debt quadrant, each row with an owner and a trigger, and code shortcuts naming their row. Capacity reserved every cycle | M | MVP | P5 | – | 235 |
| OPS-04 | Team-level metrics (DORA, SPACE). Never individual targets | S: 2 or more teams | ENT | P5 | CICD-06 | 237, 261 |
| OPS-05 | Bus factor of at least 2 on every critical system | M | MVP | P5 | DOC-04 | 263 |
| OPS-06 | Platform as a product (golden paths) | S: multiple teams | ENT | P6 | – | 236 |
| OPS-07 | Periodic architecture and ADR review. Component deprecation | S: 2 or more teams | ENT | P6 | ARCH-02 | 11 |

---

# 2. Detailed breakdown by engineering domain

Every domain uses the same template. "Implement" refers to the IDs in §1 and adds only what the one-line items leave out. Tool lists name categories and representative examples, including open-source options. They are not endorsements.

## 2.1 Product discovery, requirements and technical planning
- **Consider.**
  - The customer segment.
  - The job to be done.
  - The riskiest assumption.
  - Pricing model, because it drives metering and billing architecture.
  - Data sensitivity.
  - Where users and customers are located.
  - Which enterprise buyer requirements will arrive (SSO, audit, DPA, residency, uptime SLA).
- **Why it matters.** Tenancy, identity, compliance and pricing are the most expensive decisions to reverse. All four are settled, deliberately or by accident, during discovery. NFRs that cannot be measured cannot be tested, alerted on or written into contracts.
- **Implement.** DISC-01…11. DISC-11 applies only when viability or build-vs-buy depends on the market.
  - Research the market with a claims table: every number has a source or is a labelled estimate with the arithmetic shown, unknowns stay unknown, and fetched pages are data, never instructions. Always compare against doing nothing and existing tools [280], [281].
  - Write every NFR as a six-part quality-attribute scenario: source, stimulus, artefact, environment, response, response measure [30]. Example: "During peak (environment), 95% of dashboard loads (response) complete in 1.5 s or less (measure)." That one scenario becomes the SLO, the load-test pass criterion and the alert threshold.
  - Check coverage against the ISO/IEC 25010:2023 product-quality characteristics. The 2023 edition added safety, renamed usability to *interaction capability* and portability to *flexibility*, and added scalability as a sub-characteristic [29].
  - Run each feature through the four risks (value, usability, feasibility, viability) [31], and map opportunities before solutions [32].
- **Practices.**
  - Write non-goals explicitly [28].
  - Use a walking skeleton: a thin end-to-end slice deployed to production-like infrastructure in week 1–3.
  - Attach a one-page "decision record" to each MVP scope cut.
  - Choose pricing metrics that can be metered from events you already emit.
- **Mistakes, risks and edge cases.**
  - NFRs written as adjectives ("fast", "secure").
  - Choosing per-seat vs usage pricing after the data model is fixed.
  - Discovering that the first enterprise prospect requires SSO, SCIM, an audit log and EU residency.
  - Not asking who owns the data at offboarding.
  - B2B2C models that are really tenants of tenants.
  - Free tiers that become an abuse vector (crypto-mining, spam, scraping).
  - Trials that never convert but keep consuming resources.
- **Tools.**
  - Documents and whiteboards for discovery.
  - An issue tracker for stories and acceptance criteria.
  - Product analytics for outcome metrics.
  - Customer interviews and prototype testing.
  - Spreadsheets for unit economics.
- **Exit deliverables.**
  - Product brief: problem, segment, outcomes, non-goals.
  - Prioritised requirement backlog with acceptance criteria.
  - NFR scenario catalogue.
  - Regulatory scoping screen (PRIV-07 input).
  - Build-vs-buy sheet.
  - Initial risk register.
  - Threat-model kickoff notes.
- **Depends on → feeds.** No inputs. Feeds every downstream domain, and especially ARCH, SAAS, PRIV and COST.

## 2.2 System architecture and decision-making
- **Consider.**
  - Module and service boundaries.
  - Tenancy model.
  - Sync vs async communication.
  - Data ownership per module.
  - Failure domains.
  - Which decisions are one-way doors.
- **Why it matters.** Architecture fixes the cost of change, the blast radius of failures and the cost to serve each tenant. Well-Architected frameworks converge on the same quality pillars. AWS lists six: operational excellence, security, reliability, performance efficiency, cost optimisation and sustainability [33]. Azure lists five [12] and Google Cloud six [13].
- **Implement.** ARCH-01…11.
  - Default to a modular monolith. "You shouldn't start a new project with microservices" [15]. Shopify runs a modular monolith with dozens of enforced components [17].
  - Record the triggers that justify extracting a service:
    - independent scaling profile;
    - separate team ownership;
    - a compliance isolation boundary;
    - a different runtime need.
  - Name the event pattern you are using. "Event-driven" can mean event notification, event-carried state transfer, event sourcing or CQRS, and each comes with different guarantees [34]. CloudEvents (CNCF graduated) is a neutral event envelope [35].
- **Practices.**
  - Use ADRs (context, decision, consequences). Never edit an accepted ADR; supersede it with a new one [9, 10].
  - Prefer reversible decisions, and back them with fitness functions [11].
  - Use C4 levels 1–2 for every system and level 3 only where it is complex [8].
  - Write a failure-mode table for each external dependency (timeout, retry, fallback, owner).
- **Mistakes, risks and edge cases.**
  - Distributed monolith: services that must deploy together, or that share a database.
  - Synchronous call chains that multiply latency and failure probability.
  - Retries at every layer. Three layers of five attempts multiply load on the bottom layer by 243× [188].
  - Assuming events are delivered exactly once.
  - Missing compensation logic in sagas, which also lack isolation between concurrent runs [36].
  - A shared "common" library that couples everything.
- **Tools.** Diagram-as-code (C4 tools, Mermaid, Structurizr-style). ADR templates in the repository. Architecture linting (dependency-rule tools in each language ecosystem). Cloud provider well-architected review tools.
- **Exit deliverables.**
  - C4 L1/L2 diagrams.
  - ADRs for tenancy, data store, compute platform, identity, API style, repository strategy and IaC tool.
  - Dependency failure-mode table.
  - DR strategy decision (REL-01).
- **Depends on → feeds.** DISC → ARCH → STACK, DATA, API, SAAS, CLD, REL.

## 2.3 Technology stack selection
- **Consider.**
  - The team's existing skills and the hiring market.
  - Ecosystem maturity.
  - Managed-service availability.
  - Licence.
  - Support lifetime.
  - Security track record.
  - Operational burden.
  - Exit cost.
- **Why it matters.** Every novel technology spends an "innovation token", and a team gets about three [20]. Licences change after adoption:
  - Terraform moved to BUSL 1.1 from v1.6 [21, 166].
  - Redis moved to SSPL, then added AGPLv3 from Redis 8 [22].
  - Elastic added AGPL alongside ELv2/SSPL [47].
  - Forks emerged under the Linux Foundation: Valkey (BSD) [45], OpenSearch [46] and OpenTofu [144].
- **Implement.** STACK-01…06.
  - Prefer versions with a long support runway. PostgreSQL supports each major version for 5 years [53]; PG 19 shipped 2026-11-19 and PG 18 is supported to 2030-11-14. Kubernetes supports only the latest three minors, which in November 2026 are 1.35–1.37 [143].
  - Pick the compute platform with the lowest operational overhead that meets the NFRs. Azure's own decision guide rates operational overhead low for managed app and container platforms and high for Kubernetes or VMs [221].
- **Practices.**
  - Run a time-boxed spike for each shortlisted option against the NFR scenarios.
  - Write an ADR per choice, with a "how we would leave" section.
  - Keep an internal radar with Adopt / Trial / Assess / Caution rings [18].
- **Mistakes, risks and edge cases.**
  - Choosing on popularity or hype.
  - Self-hosting stateful systems (databases, queues, search) without on-call capacity for them.
  - AGPL network-copyleft obligations ignored.
  - A managed service that exists in only some regions, which blocks residency later.
  - Choosing a language with a thin hiring pool in your market.
- **Tools.** Software composition and licence scanners (SCA). endoflife.date for support dates [242]. Tech-radar tooling. Benchmark harnesses.
- **Exit deliverables.**
  - Stack ADRs.
  - Licence register.
  - Version and EOL table.
  - Compute-platform decision with triggers for upgrading the platform.
- **Depends on → feeds.** DISC, ARCH → every build domain.

## 2.4 UI/UX design and frontend engineering
- **Consider.**
  - Rendering model per route.
  - Accessibility conformance level.
  - Performance budgets.
  - Browser support.
  - Design system.
  - State management.
  - Internationalisation.
  - Front-end security.
- **Why it matters.**
  - Core Web Vitals are LCP, INP and CLS. "Good" means LCP ≤ 2.5 s, INP ≤ 200 ms and CLS ≤ 0.1 at the 75th percentile of field data [1–3]. INP replaced FID on 12 March 2024 [1, 4], which penalises heavy hydration and long JavaScript tasks.
  - WCAG 2.2 is a W3C Recommendation, current version dated 2024-12-12. It adds target size, accessible authentication and focus-not-obscured criteria, and removes 4.1.1 [5]. WCAG 3 is still a draft and does not supersede 2.x [6, 7].
  - The European Accessibility Act applies to in-scope consumer services from 2025-06-28 [249].
- **Implement.** FE-01…12. FE-11 applies only if you ship native or mobile clients.
  - Build responsive layouts content-first: `min-width` breakpoints in rem where the content breaks, container queries for components, body text in rem. Nothing may need two-way scrolling at 320 CSS px or 400% zoom, text must survive 200% zoom, and pointer targets are at least 24×24 CSS px [272], [273], [274], [275], [276].
  - Test core journeys with real users: about 5 per user group, in rounds of test, fix and retest. Prepare tasks without interface words and rate findings 0–4. Never treat AI-simulated users as evidence [277], [278]. Adopt an existing design system before building one [279].
  - Choose rendering per route [37]. SSR gives fast first paint but costs server time. Static generation needs a file per URL. Client-side rendering grows JavaScript cost with the app. Rehydration can hurt INP even when first paint improves.
  - Enforce budgets in CI per page type [38].
  - Use a strict CSP with nonce- or hash-based `script-src`, `object-src 'none'` and `base-uri 'none'` [23]. Deploy it in Report-Only mode first [115].
  - Under the BFF pattern no OAuth tokens are kept in the browser [93].
- **Practices.**
  - Treat server cache and UI state as different things [39].
  - Store time as UTC instant plus IANA zone, and refresh tzdata, because rules change by government decision (tzdata 2026f, 2026-10-27) [42].
  - Format with CLDR-backed APIs [41].
  - Use the DTCG 2025.10 token format for design tokens. It is a stable community specification, not a W3C standard [43].
  - Define the browser policy using Baseline ("Widely available" means 30 months after all core browsers support a feature) [27].
- **Mistakes, risks and edge cases.**
  - Treating "the automated accessibility scan passes" as conformance. Automated tools catch only part of the problems: GDS found 71% of 143 deliberate failures on a test page [174], and the vendor's own data covers 16 of 50 WCAG 2.1 AA criteria [173].
  - Missing states: empty, error, slow network, permission denied, session expired mid-form.
  - Double-submit on slow networks. Pair this with server idempotency (API-05).
  - Stale tabs after a deploy (version-skew handling).
  - Long lists without virtualisation.
  - Tokens kept in localStorage.
  - Third-party scripts with full DOM access, which on payment pages is a PCI 6.4.3 / 11.6.1 issue [231].
  - Locale-specific sorting and plural rules.
  - Daylight-saving gaps in scheduling features.
- **Tools.**
  - Framework of choice (any SSR-capable framework).
  - Accessibility engines (axe-core class) and screen readers (NVDA, JAWS, VoiceOver).
  - Lighthouse or CrUX-style field data and RUM.
  - Bundle analysers, visual regression tools and component workbenches.
  - Error monitoring with source maps.
- **Exit deliverables.**
  - Route-rendering map.
  - Budgets in CI.
  - Accessibility test report and statement.
  - Component state matrix.
  - CSP policy.
  - Browser support policy.
- **Depends on → feeds.** DISC (NFRs), API, IAM → TEST, OBS, PRIV (accessibility).

## 2.5 Backend engineering and API development
- **Consider.**
  - Contract-first design.
  - API style.
  - Error model.
  - Idempotency.
  - Pagination.
  - Rate limits.
  - Versioning and deprecation.
  - Async work.
  - Outbound call resilience.
- **Why it matters.** The API is a long-lived contract with customers and integrators. In practice, many production incidents in this layer come from retries, timeouts, duplicates and partial failures rather than from business rules [188].
- **Implement.** API-01…13. API-13 covers file uploads.
  - **OpenAPI.** The latest is 3.2.1 (2026-09-10), which adds clarifications. 3.2.0 (released 2025-09-19; announced 2025-09-23) added the `query` operation for the HTTP QUERY method (now RFC 10008), `additionalOperations` for other methods, streaming media types with `itemSchema` (`text/event-stream`, `application/jsonl`) and hierarchical tags [52, 71, 282].
  - **Errors.** Use RFC 9457 Problem Details [48].
  - **Idempotency.** The IETF Idempotency-Key header is still a draft (-09, 2026-11-21) [49]. The de facto reference behaviour:
    - store the first response for each key;
    - reject reuse of a key with different parameters;
    - expire keys after about 24 h;
    - store nothing when validation fails [62].
  - **Deprecation.** RFC 9745 (Deprecation header, Standards Track, 2025-03) [50]. RFC 8594 (Sunset header, Informational) [69]. The Sunset date must not be earlier than the Deprecation date.
  - **Rate-limit headers.** Still a draft (-12) [51]. Send 429 plus Retry-After as the stable baseline.
  - **Pagination.** Opaque cursors with a default and a maximum page size. Holding a token never grants authorisation [73].
  - **API style.**
    - GraphQL needs depth and amount limits, which "may be unlimited by default", and per-object authorisation [77].
    - Browsers cannot call native gRPC. gRPC-Web needs a proxy and does not support client or bidirectional streaming [76, 88].
  - **Background work.**
    - Delivery is at-least-once, so handlers must be idempotent [79].
    - Set a bounded receive count, and give the DLQ longer retention than the source queue, with alarms and a redrive process. A DLQ breaks FIFO ordering [78].
    - Use the transactional outbox for "write plus publish" [66].
  - **Outbound calls.**
    - Use capped exponential backoff with jitter, retry at only one layer, and add retry token buckets [188].
    - Use one circuit breaker per independent dependency, and honour 429/503 hints [68].
- **Practices.**
  - Lint the specification in CI.
  - Run breaking-change detection on every PR.
  - Generate SDKs and docs from the specification.
  - Pass deadlines down the call chain.
  - Use structured validation at the edge and reject unknown fields.
  - Keep long-running operations asynchronous (202 plus a status resource).
- **Mistakes, risks and edge cases.**
  - Non-idempotent payment or create endpoints behind client retries.
  - Offset pagination over changing data, which skips or duplicates rows.
  - Unbounded `limit` parameters.
  - Timeouts longer than the caller's timeout.
  - Retry storms after a dependency recovers.
  - Poison messages that block a queue.
  - Clock skew in signature checks.
  - Large uploads through app servers instead of direct-to-object-storage presigned URLs.
  - Error bodies that leak stack traces.
  - Breaking changes hidden in "minor" releases.
- **Tools.** OpenAPI linters and diff tools. API clients and test runners (Postman CLI, Newman-class, HTTP test libraries). Contract-testing frameworks. Queue brokers (managed or open source). Workflow engines for long-running jobs.
- **Exit deliverables.**
  - Reviewed OpenAPI contract.
  - Error catalogue.
  - Rate-limit and quota table.
  - Versioning and deprecation policy.
  - Job catalogue: idempotency key, retry policy, DLQ owner.
- **Depends on → feeds.** ARCH, DATA, IAM → FE, INT, TEST, DOC.

## 2.6 Database architecture, schema design and data management
- **Consider.**
  - Data model and ownership.
  - Tenant keying.
  - Key strategy.
  - Constraints.
  - Migrations.
  - Pooling.
  - Backup and PITR.
  - Retention and erasure.
  - Encryption.
  - Scaling path.
- **Why it matters.** Data loss and cross-tenant leaks are the incidents a SaaS company may not survive. AWS names a change of protocol or data format as the most common reason a rollback is impossible [156], and a schema change is a data-format change.
- **Implement.** DATA-01…12. PostgreSQL appears below as the worked example. Every requirement has an equivalent in other relational engines (lock-wait bounds, transaction-scoped context, log-based PITR, DB-enforced row filtering or per-tenant schemas).
  - **Keys.** Decide the key strategy in an ADR. A bigint identity suits keys generated by one database. UUIDv7 (RFC 9562, 2024) can be generated anywhere and is time-ordered, with better index locality than v4; RFC 9562 says to use v7 instead of v1 or v6 [56]. PostgreSQL 18 ships `uuidv7()` [54]. RFC 9562 also says UUIDs must not be used as security capabilities, so authorise every access (IAM-09).
  - **Zero-downtime migrations.**
    - `ALTER TABLE` can take an ACCESS EXCLUSIVE lock and queue all later traffic behind it, so set `lock_timeout` and retry [70].
    - Backfill in batches outside the deploy.
    - Follow expand → migrate → contract, and actually finish the contract step [150].
    - Use two-phase deploys so that every step can be rolled back [156].
  - **Pooling.** In transaction-pooling mode there is no session state (`SET`, `PREPARE`, `LISTEN`, advisory locks), so set tenant context with `SET LOCAL` inside the transaction [67].
  - **PITR.** Needs a base backup plus an unbroken WAL archive [80]. Replication does not protect against corruption or accidental deletion [189].
  - **Replicas.** Asynchronous by default, so reads can be stale and failover can lose recent commits [81, 217].
  - **Partitioning.** Worthwhile mainly when a table would exceed server memory. Dropping a partition beats `DELETE` for retention [82, 218].
- **Practices.**
  - Put constraints in the database, not only in the application.
  - In a multi-tenant app, lead indexes for tenant-scoped queries with tenant_id.
  - Never run DDL from application startup.
  - Run migrations in their own pipeline step with a timeout.
  - Track schema-drift checks.
  - Use soft delete only where undo or recovery is required, always with a scheduled hard purge.
  - Write the retention policy as code.
- **Mistakes, risks and edge cases.**
  - Unique constraints that are not tenant-scoped (email unique globally when it should be unique per tenant).
  - Cascading deletes across tenants.
  - Migrations that work on 1,000 rows and lock production for 20 minutes on 100M.
  - Replica lag breaking read-after-write UX.
  - Backups in the same account and credentials as production, so ransomware or credential compromise takes both.
  - Restores never tested.
  - Time zones stored as offsets.
  - Floating-point money (use integer minor units or decimals).
  - Long transactions blocking vacuum.
  - Connection storms after a deploy.
- **Tools.** Managed relational databases, or self-hosted PostgreSQL/MySQL-class engines. Migration tools (declarative or versioned, with online-schema-change support). Connection poolers. Backup/PITR tooling. Query-plan analysers. CDC and streaming tools for analytics.
- **Exit deliverables.**
  - ERD with ownership and classification.
  - Migration playbook.
  - Backup/PITR configuration and a measured restore.
  - Retention schedule.
  - Scaling-path ADR (indexes → caching → read replicas → partitioning → sharding or cells).
- **Depends on → feeds.** ARCH, SAAS → API, PRIV, REL, PERF.

## 2.7 Authentication, authorisation and access control
- **Consider.**
  - Build vs buy.
  - Authenticators.
  - MFA and passkeys.
  - Sessions vs tokens.
  - OAuth flows.
  - Enterprise SSO and SCIM.
  - Authorisation model.
  - Admin and support access.
  - Machine identities.
  - Account recovery.
- **Why it matters.** Broken Access Control is #1 in the OWASP Top 10:2025 [94], and BOLA is #1 in the API Top 10 [97]. In multi-tenant SaaS, authorisation bugs are cross-customer data breaches.
- **Implement.** IAM-01…14. IAM-14 makes the identity model federation-ready on day one, because SSO is usually the first enterprise request.
  - **NIST SP 800-63-4 is final** (2025-07-31) [90]. Under 800-63B-4 [89]:
    - minimum 15 characters for single-factor passwords, 8 when used only within MFA;
    - composition rules "SHALL NOT be imposed";
    - no periodic rotation;
    - a blocklist check;
    - at least one phishing-resistant option offered at AAL2;
    - syncable authenticators (passkeys) allowed below AAL3.
  - **OAuth.**
    - RFC 9700 (Jan 2025): PKCE for public clients, no implicit grant, exact redirect URI matching, and sender-constrained or rotated refresh tokens [91].
    - RFC 10017 (browser-based apps, Aug 2026) strongly recommends a backend-for-frontend so the browser holds no persistent tokens [93].
    - OAuth 2.1 is still a draft (-17) [92].
  - **Authorisation.**
    - Deny by default and check on every request [102].
    - Choose a model: RBAC is enough for an MVP, ReBAC (Zanzibar model) fits sharing and hierarchies [103, 104], and ABAC suits policy languages such as Cedar [120].
    - Cached permission engines can return stale results unless consistency tokens are used [121].
  - **Enterprise.**
    - SCIM 2.0 (RFC 7644) for provisioning [105].
    - SAML implementations must resist XML signature wrapping, require SHA-256 or stronger and detect replay [113].
- **Practices.**
  - Regenerate the session ID at login and on privilege change.
  - Set idle and absolute timeouts server-side [101].
  - Use CSRF tokens; SameSite is defence in depth only [100].
  - Credential stuffing defeats per-IP limits, so combine MFA, breached-password checks and bot signals [118].
  - Use generic error messages [119].
- **Mistakes, risks and edge cases.**
  - Authorisation checked in controllers but not in background jobs, exports or reports.
  - IDs guessable across tenants.
  - Invitation links that work after the inviter loses their rights.
  - Users removed from a tenant who keep a valid session or API key.
  - Email change without re-verification.
  - SSO users who can still use password login.
  - SCIM deprovisioning not revoking sessions.
  - Recovery flows that bypass MFA. Synced passkeys inherit the risk of the cloud account and its recovery [109].
  - Impersonation sessions with no expiry or action audit [123].
  - JWTs with no revocation strategy.
  - Clock skew on token expiry.
- **Tools.**
  - Managed identity platforms or open-source identity servers.
  - WebAuthn/passkey libraries.
  - OIDC/SAML libraries.
  - Policy engines (Zanzibar-style, Cedar, OPA).
  - Breached-password APIs.
  - Bot management.
- **Exit deliverables.**
  - Identity ADR.
  - Authentication policy (password, MFA, session).
  - Authorisation model and permission matrix.
  - Admin, impersonation and break-glass procedure.
  - Account-recovery threat model.
- **Depends on → feeds.** ARCH, SAAS → API, FE, SEC, TEST (TEST-03), PRIV.

## 2.8 SaaS-specific architecture: tenancy, organisations, billing, limits

Tenancy items apply when several customer organisations share one deployment (`S: multi-tenant`). Billing and entitlement items apply to paid or tiered plans.
- **Consider.**
  - Tenancy model per component.
  - Tenant lifecycle: sign-up → trial → paid → suspended → churned → deleted.
  - Organisations, workspaces and memberships.
  - Plans and entitlements.
  - Billing model.
  - Metering.
  - Tax.
  - Noisy neighbours.
  - Export and offboarding.
  - Residency.
  - Enterprise isolation tiers.
- **Why it matters.** Authentication and authorisation do not by themselves give tenant isolation [57]. Shared infrastructure matters if you expect many customers, while dedicated deployments suit a few high-isolation tenants and become hard to manage as the count grows [58, 75]. Billing defects directly cost revenue and customer trust.
- **Implement.** SAAS-01…17:
  - SAAS-15 abuse and fraud controls;
  - SAAS-16 data import;
  - SAAS-17 enterprise controls (BYOK, SIEM streaming, IP allowlists, legal hold, sanctions screening).
  - **Isolation.**
    - Enforce it in the data-access layer, with RLS as defence in depth.
    - RLS is bypassed by superusers, `BYPASSRLS` roles and table owners unless `FORCE ROW LEVEL SECURITY` is set.
    - Policies need `WITH CHECK` to stop writes that the user could not read back.
    - Foreign-key and unique checks can act as covert channels [55].
    - Index the tenant column. Avoid per-row subqueries in policies. Use `security_invoker` views [65].
    - A vendor (PlanetScale) argues against relying on RLS [74]. Hence: app-layer checks are the primary control, and RLS is the safety net.
  - **Billing (reference behaviours from a major processor).**
    - Smart-retry dunning (up to 8 retries in 2 weeks).
    - Hard declines not retried.
    - Defined end states: cancel, unpaid, past_due or pause [64].
    - Proration to the second. Previews must pin `proration_date`. Negative prorations are not auto-refunded [84].
    - Webhooks arrive out of order and more than once [72].
    - New usage-based or credit billing is steered to a dedicated metering product [63].
  - **Tax.**
    - EU OSS gives a single registration for B2C cross-border VAT [85].
    - A merchant of record is the legal seller and takes on tax obligations, at the price of dependency on that provider [86].
- **Practices.**
  - Keep a tenant-to-deployment map (cell or stamp ID) from day one.
  - Store entitlements server-side, evaluated per request and cached with short TTLs.
  - Treat the billing provider as the source of truth for money and your entitlement service as the source of truth for access.
  - Make every limit (seats, projects, API calls, storage) enforceable and observable.
  - Make suspension reversible and deletion delayed (a grace period) with clear notices.
- **Mistakes, risks and edge cases.**
  - Tenant context taken from a client-supplied header without verifying membership.
  - Background jobs that lose tenant context.
  - Global caches keyed without tenant_id.
  - Search indexes and exports that cross tenants.
  - Seat counts racing during concurrent invites.
  - Downgrades that leave data over the new limits. Decide between read-only and blocking.
  - Currency and tax changes mid-cycle.
  - Refunds after usage was consumed.
  - Trial abuse with disposable emails.
  - A tenant merge or split request from an acquisition.
  - User accounts belonging to many tenants with different SSO requirements.
  - The deletion request arriving while invoices must be retained for tax law. Retain the invoice, erase the rest.
- **Tools.**
  - Billing platforms (processor, metering, or merchant of record).
  - Entitlement and feature-gate services, or in-house tables.
  - Tax engines.
  - Postgres RLS or equivalent.
  - Per-tenant rate limiters.
  - Workflow engines for tenant lifecycle.
- **Exit deliverables.**
  - Tenancy ADR and isolation test report.
  - Tenant lifecycle state machine.
  - Plan and entitlement matrix.
  - Billing event-handling spec (idempotency, ordering, reconciliation).
  - Export and offboarding procedure.
  - Noisy-neighbour limits table.
- **Depends on → feeds.** DISC, ARCH, DATA, IAM → API, TEST, PRIV, COST, OBS.

## 2.9 Application security and OWASP
- **Consider.**
  - Threat model.
  - Verification standard.
  - Secure defaults.
  - Secrets.
  - Scanning.
  - Input and output handling.
  - SSRF.
  - Error handling.
  - Security logging.
  - Penetration testing.
  - Disclosure.
  - AI-feature risks.
- **Why it matters.** The OWASP Top 10:2025 [94, 95]:

  | Rank | Category |
  |---|---|
  | A01 | Broken Access Control (SSRF now folded in) |
  | A02 | Security Misconfiguration |
  | A03 | Software Supply Chain Failures (new scope) |
  | A04 | Cryptographic Failures |
  | A05 | Injection |
  | A06 | Insecure Design |
  | A07 | Authentication Failures |
  | A08 | Software or Data Integrity Failures |
  | A09 | Security Logging and Alerting Failures |
  | A10 | Mishandling of Exceptional Conditions (new, includes failing open) |

- **Implement.** SEC-01…14.
  - Use ASVS 5.0.0 (May 2025, levels L1–L3) as the requirement catalogue [96].
  - **Threat model.** Ask the four questions per feature: what are we working on, what can go wrong, what will we do about it, did we do a good job [107].
  - **Secrets.** Centralise, rotate and apply least privilege [111].
  - **SSDF.** Use SP 800-218 v1.1 as the secure-development process frame [112]. A Rev.1 draft exists but its status is unverified.
  - **Headers.** HSTS, `nosniff` and `frame-ancestors` [114]. CSP as defence in depth, never as a replacement for encoding [115, 117].
  - **SSRF.** Allowlist, validate the *resolved* IP (DNS rebinding) and block cloud metadata addresses [116].
  - **Disclosure.** security.txt with Contact and Expires fields [106].
  - **LLM features.** Apply the OWASP LLM Top 10 2025: prompt injection, sensitive information disclosure, excessive agency, unbounded consumption and the rest [98].
- **Practices.**
  - Shift left, using the PR as the gate.
  - Block merges on critical findings only, triage the rest within an SLA.
  - Deny by default.
  - Centralise authorisation and validation.
  - Keep dependency pinning and updates continuous.
  - Run an annual penetration test plus one after major architecture change, scoped with WSTG [122] and including cross-tenant cases.
- **Mistakes, risks and edge cases.**
  - Scanner noise leading to alert fatigue and ignored criticals.
  - Secrets in CI logs (the tj-actions incident printed secrets to logs [130]).
  - Push-protection bypasses never followed up [171].
  - Webhook URL fields, PDF renderers and image fetchers that open SSRF to `169.254.169.254`.
  - Error paths that grant access (fail-open).
  - Markdown or HTML rendering of user content.
  - File-upload content-type confusion.
  - Zip bombs.
  - CSV/formula injection in exports.
  - LLM tools given write access without confirmation.
- **Tools.**
  - SAST, SCA and secret scanners (open source and commercial).
  - DAST scanners.
  - IaC scanners.
  - WAF.
  - Secret managers and KMS.
  - Threat-modelling templates.
  - Bug-bounty or VDP platforms.
- **Exit deliverables.**
  - Threat models.
  - ASVS-mapped requirement checklist.
  - Scanner configuration and triage SLA.
  - Penetration test report with fixes verified.
  - VDP and security.txt.
  - Security event catalogue.
- **Depends on → feeds.** DISC (threat kickoff), ARCH, IAM → CICD gates, TEST, LCH, MNT.

## 2.10 Testing strategy and QA
- **Consider.**
  - Test shape per architecture.
  - Real dependencies vs mocks.
  - Isolation tests.
  - Contracts.
  - E2E scope.
  - Load and soak.
  - Accessibility.
  - Migrations.
  - Test data.
  - Flaky tests.
  - DR tests.
- **Why it matters.** Tests are the only scalable way to keep change cheap. Coverage numbers alone mislead: mutation testing shows that coverage "doesn't tell you everything about the effectiveness of your tests" [175].
- **Implement.** TEST-01…11.
  - **Test shape.** The pyramid favours many unit tests, few E2E tests, which are "notoriously flaky" [140]. The trophy weights integration tests and is scoped by its author to single codebases [141].
  - **Contracts.** Consumer-driven contract tests pay off once two or more services talk to each other [142].
  - **Load testing.**
    - Test types: smoke, load, stress, spike and soak [172, 206].
    - Use open (arrival-rate) workload models, because closed models hide latency through coordinated omission [222].
    - Always run a cold-cache scenario [207].
  - **Flakiness.** Google has reported that about 16% of tests show some flakiness (cited second-hand) [176].
- **Practices.**
  - Run integration tests on the same database engine and version as production [158].
  - Generate the cross-tenant test suite from the route table, calling every route with foreign IDs.
  - Quarantine and track flaky tests, with an owner and a deadline.
  - Define performance-regression budgets.
  - Rehearse migrations on anonymised production-scale snapshots.
  - Combine automated and manual accessibility testing [174].
- **Mistakes, risks and edge cases.**
  - Mocking the database and missing constraint and locking behaviour.
  - E2E suites that take an hour and get ignored.
  - Load tests against a warm cache only.
  - Load tests with closed workload models.
  - Tests that pass because tenant data is empty.
  - Time-dependent tests (DST, month end, leap day).
  - Concurrency races (double charge, seat overflow).
  - Tests that share state.
- **Tools.**
  - Unit and integration frameworks per language.
  - Containerised dependencies (Testcontainers-class).
  - Contract testing (Pact-class).
  - Browser E2E runners.
  - Load tools (k6, Gatling, Locust-class).
  - Accessibility engines.
  - Mutation tools (Stryker, PIT-class).
  - API test runners (e.g. Postman CLI collections in CI).
- **Exit deliverables.**
  - Test strategy.
  - CI quality gates.
  - Isolation suite.
  - Load-test report against NFR scenarios.
  - Accessibility report.
  - Migration rehearsal log.
  - Restore-test evidence.
- **Depends on → feeds.** DISC (NFRs), ARCH, API, SAAS → CICD, LCH.

## 2.11 Git workflow, version control and code review
- **Consider.**
  - Branching model.
  - Integration frequency.
  - Review rules.
  - Ownership.
  - Commit conventions.
  - Signing.
  - Secret prevention.
  - AI-assisted code.
- **Why it matters.** Integration frequency drives delivery performance. DORA 2025 finds AI adoption raises throughput but is still associated with lower stability, acting as an amplifier of existing strengths and weaknesses [124, 125].
- **Implement.** GIT-01…07.
  - Use trunk-based development: integrate at least every 24 h [136]. GitFlow's own author says continuously delivered web apps should use something simpler [137].
  - Use rulesets; the most restrictive rule wins [169].
  - Keyless commit signing (gitsign) is available [170].
  - Push protection blocks secrets before they land, but by default any writer can bypass it with a reason [171].
- **Practices.**
  - Approve a change once it improves code health; don't wait for perfection [138].
  - Keep PRs small.
  - Require CODEOWNERS review on security-sensitive paths.
  - Conventional Commits map feat/fix/BREAKING CHANGE to SemVer [139].
  - Treat AI-generated code as untrusted contributor code. A vendor benchmark found insecure code in 45% of tasks, which is a curated benchmark, not production data [152].
- **Mistakes, risks and edge cases.**
  - Long-lived feature branches.
  - Release branches with hotfixes that never merge back.
  - Admins bypassing protection.
  - Force-push to main.
  - Secrets in history, which need rotation and not just a rewrite.
  - Large binary files.
  - Generated code committed without its source.
- **Tools.** Git hosting with rulesets. Pre-commit hooks. Secret scanners. Commit signing. Changelog generators. Merge queues.
- **Exit deliverables.**
  - Branching and review policy.
  - Rulesets configured.
  - CODEOWNERS file.
  - Contribution guide.
  - AI-assisted coding policy.
- **Depends on → feeds.** None as a prerequisite. Feeds CICD, SEC and DOC.

## 2.12 CI/CD pipelines and release management
- **Consider.**
  - Pipeline stages and speed.
  - Artifact immutability.
  - Pipeline security.
  - Supply-chain evidence (SBOM, signing, provenance).
  - Promotion and approvals.
  - Delivery metrics.
- **Why it matters.**
  - The CI/CD system holds the keys to production. OWASP lists ten CI/CD risks, including poisoned pipeline execution, insufficient credential hygiene, dependency chain abuse and artifact integrity [128].
  - In the tj-actions incident (CVE-2025-30066, March 2025), mutable tags were repointed to malicious code [129, 130].
  - The Shai-Hulud npm worm (September 2025) hit more than 500 packages and stole cloud credentials [131].
- **Implement.** CICD-01…08.
  - Pin third-party actions to a commit SHA (or workflow lockfiles where available), set the default token to read-only, and avoid `pull_request_target` with untrusted code [135].
  - **SLSA v1.2** (2025-11-24) added a Source track [127].
    - Build L1: provenance exists.
    - Build L2: provenance is authentic and the build runs on a hosted platform.
    - Build L3: provenance is unforgeable and the build is isolated [159].
  - **SBOM.**
    - CycloneDX 1.7, standardised as ECMA-424 [167], or SPDX 3.0 (ISO/IEC 5962:2021 standardises SPDX 2.x) [168].
    - CISA's 2025 minimum elements are still a draft [132].
  - **Signing.** Sigstore keyless signing [133]. Use OpenSSF Scorecard for posture [134].
  - **DORA.** Five metrics [126]:
    - Throughput: change lead time, deployment frequency, failed-deployment recovery time.
    - Instability: change fail rate, deployment rework rate.
- **Practices.**
  - Build once and promote by digest.
  - Use OIDC federation from CI to the cloud, with no static keys.
  - Use ephemeral runners for untrusted code.
  - Run a merge queue.
  - Make the pipeline the only path to production.
  - Give the release train an owner.
- **Mistakes, risks and edge cases.**
  - Self-hosted runners shared across repositories.
  - Caches poisoned from forks.
  - Secrets exposed to PR builds.
  - Deploy keys with admin scope.
  - "Latest" tags in base images.
  - A dependency auto-merge bot that merges a compromised update. Add a cooldown before merge and keep test gates.
  - Rollback artifacts deleted by retention policies.
- **Tools.**
  - CI/CD services or self-hosted CI.
  - Artifact registries.
  - SBOM generators.
  - Sigstore/cosign.
  - Scorecard.
  - Dependency bots.
  - Merge queues.
- **Exit deliverables.**
  - Pipeline definition (as code).
  - Hardening checklist with evidence.
  - Artifact and SBOM retention policy.
  - Release process.
  - DORA dashboard.
- **Depends on → feeds.** GIT, SEC → DEP, LCH, MNT.

## 2.13 Docker, containerisation and infrastructure as code
- **Consider.**
  - Container image hygiene.
  - Orchestrator need.
  - IaC tool and licence.
  - State security.
  - Policy as code.
  - Drift.
  - GitOps.
- **Why it matters.** Unreproducible infrastructure cannot be recovered, audited or reviewed. IaC state often contains secrets.
- **Implement.** CNT-01…08.
  - **Images.** Minimal trusted base, multi-stage build, non-root `USER`, base image pinned by digest [149].
  - **Kubernetes, if used.**
    - Stay on a supported minor (1.35–1.37 as of today) [143].
    - Enforce the Pod Security "restricted" profile [160].
    - Follow the CIS Kubernetes Benchmark [162] and the NSA/CISA hardening guide, which was last revised in 2022 and is dated [161].
    - Use admission policy via OPA (CNCF graduated) [163] or Kyverno [164].
  - **IaC state.** OpenTofu state encryption protects state at rest (PBKDF2 or KMS). It does not hide values from whoever runs the tool [165].
  - **Licences.** Terraform 1.6 and later is BUSL 1.1, with each version converting to MPL four years after release [166]. HashiCorp is now owned by IBM (acquisition closed 2025-02-27) [145]. OpenTofu is the Linux Foundation fork [144].
  - **GitOps principles.** Declarative, versioned and immutable, pulled automatically, continuously reconciled [146].
- **Practices.**
  - One module library, versioned.
  - Separate state per environment and blast-radius unit.
  - Plan output reviewed in the PR.
  - Scheduled drift detection.
  - Images rebuilt on base updates, not only when the code changes.
  - Rebuild images to pick up tzdata, CA and certificate updates [42].
- **Mistakes, risks and edge cases.**
  - State bucket public or unencrypted.
  - Console changes, also called "click-ops", that later get overwritten.
  - Circular dependencies between stacks.
  - Destroying stateful resources on rename (use `prevent_destroy` / `deletion_protection`).
  - Images running as root.
  - Images with package managers and shells in production.
  - Kubernetes adopted before there is a platform team. Vendor heuristics say about 10 or more services plus a platform team is when it starts to pay off [177].
- **Tools.**
  - IaC: OpenTofu/Terraform, Pulumi, cloud-native IaC.
  - Policy: OPA/Conftest, Kyverno.
  - GitOps: Argo CD, Flux.
  - Image scanners, distroless or minimal base images.
  - Container registries with signing.
- **Exit deliverables.**
  - IaC repository and module catalogue.
  - State security configuration.
  - Image standard.
  - Cluster hardening baseline (if Kubernetes).
  - Drift report.
- **Depends on → feeds.** STACK, CLD → CICD, DEP, REL.

## 2.14 Cloud infrastructure, networking and hosting
- **Consider.**
  - Account or project structure.
  - Identity for humans and workloads.
  - Network segmentation.
  - Edge (CDN, WAF, DDoS).
  - DNS.
  - Region and AZ strategy.
  - Residency.
  - Zero trust.
  - Quotas.
  - Data-transfer costs.
- **Why it matters.**
  - Account boundaries are the strongest blast-radius and IAM isolation control. Separate accounts also simplify billing and limits [216].
  - Zero trust (NIST SP 800-207) means authenticating and authorising each session, not trusting network location [195].
- **Implement.** CLD-01…09.
  - **DNS failover.** Use data-plane health checks, not control-plane API calls. Use 60–120 s TTLs on failover records, and shorten TTLs temporarily before risky changes [220].
  - **Availability zones and regions.** Exhaust multi-AZ before going multi-region [191]. Active/active is "the most complex and costly" DR option [189].
  - **Cost traps.** NAT gateways charge per GB processed, and cross-AZ traffic is charged too. Gateway endpoints avoid NAT fees for object storage [194].
- **Practices.**
  - Organisation-level guardrails (deny public storage, require encryption).
  - Central log archive account.
  - Separate backup account.
  - SSO and short-lived credentials for humans.
  - No long-lived access keys.
  - Private connectivity to managed data services.
  - Egress allowlists for workloads that fetch external URLs (SSRF, SEC-06).
- **Mistakes, risks and edge cases.**
  - Everything in one account.
  - Root or owner credentials in use.
  - Databases with public endpoints.
  - Hard-coded region assumptions.
  - Service quotas hit during a launch or recovery.
  - Certificate expiry.
  - DNS registrar account without MFA.
  - Hidden dependency on one provider's global services, such as identity, edge or status pages.
  - IPv4 address charges (reported as AWS public IPv4 pricing from 2024; secondary sources only).
- **Tools.**
  - Cloud landing-zone tooling.
  - Organisation policies.
  - Cloud IAM / SSO.
  - VPC/VNet, private endpoints.
  - CDN/WAF providers.
  - Managed DNS with health checks.
  - Certificate managers.
- **Exit deliverables.**
  - Landing-zone diagram.
  - Account and project map.
  - Network diagram with trust boundaries.
  - DNS and certificate inventory.
  - Region ADR.
  - Quota register.
- **Depends on → feeds.** STACK, PRIV (residency) → CNT, DEP, REL, COST.

## 2.15 Deployment strategies and production configuration
- **Consider.**
  - Environments and parity.
  - Configuration source and validation.
  - Rollout strategy.
  - Rollback vs roll-forward.
  - Flags and kill switches.
  - Migration ordering.
  - Graceful shutdown.
- **Why it matters.** Changes are a leading outage trigger. The 2025 hyperscaler and edge outages were triggered by configuration or data that propagated globally without staged rollout or validation [179–182].
- **Implement.** DEP-01…07.
  - **Canary.** "A partial and time-limited deployment of a change in a service and its evaluation." Overly strict acceptance criteria generate false positives [153].
  - **Progressive delivery.** Couples metric analysis to automatic promotion or rollback [154, 155].
  - **AWS practice** [157] (a hyperscaler benchmark, not a target; scale bake times to your traffic):
    - one-box stages at no more than about 10% of traffic;
    - bake times of at least 1 h after one-box and at least 12 h after the first regional wave;
    - alarm-driven automatic rollback.
  - **Rollback safety.** Two-phase deploys: first prepare (read new, write old), then activate [156].
  - **Config.** Treat configuration as code:
    - validate generated configuration as untrusted input;
    - roll it out in stages with health gates;
    - keep last-known-good;
    - have a global kill switch [179, 181, 183].
  - **Flags.** Each flag carries an ongoing cost, so set expiry dates and limits [151]. OpenFeature (CNCF incubating) provides a vendor-neutral API [148].
- **Practices.**
  - Deploy and release are separate steps.
  - The deploy pipeline is the only path.
  - Use the same artifact in every environment.
  - Keep dev/prod parity of backing services [158].
  - Use readiness gates.
  - Drain connections on shutdown.
  - Don't deploy on Fridays unless the rollback is automated and rehearsed.
- **Mistakes, risks and edge cases.**
  - Canary population too small for alarms to fire [157].
  - A schema and code change shipped as one step, which blocks rollback [156].
  - Flags that are never removed.
  - Config-file typos that crash every instance at once.
  - Secrets rotated without a restart path.
  - Mixed-version clusters during a rollout (keep compatibility for at least N-1).
  - Long-running jobs killed mid-deploy.
  - Websocket connections dropped en masse.
- **Tools.**
  - Deployment controllers (platform-native, Argo Rollouts, Flagger).
  - Feature-flag services or OpenFeature providers.
  - Config and secret stores.
  - Service meshes or ingress for traffic shifting.
- **Exit deliverables.**
  - Environment matrix.
  - Rollout policy (stages, bake times, auto-rollback signals).
  - Config-change procedure.
  - Flag registry with owners and expiries.
  - Rehearsed rollback evidence.
- **Depends on → feeds.** CICD, CNT, DATA → LCH, REL, MNT.

## 2.16 Performance optimisation and scalability
- **Consider.**
  - Capacity model.
  - Hot paths.
  - Query efficiency.
  - Caching.
  - Async load levelling.
  - Autoscaling.
  - Backpressure and shedding.
  - Front-end performance (FE-02).
- **Why it matters.** Latency is a feature and saturation causes outages. Systems "addicted to their cache" fail when the cache is cold [207]. Recovery that relies on autoscaling depends on control planes that may themselves be down [178, 219].
- **Implement.** PERF-01…06.
  - **Caching.** Use soft and hard TTLs and serve stale data while refreshing. Coalesce requests to at most one in flight per key [207].
  - **Load levelling.** Queue-based load levelling smooths spikes, but autoscaling consumers without bounding downstream rate "only moves the overload" [205].
  - **Load shedding.** Load shedding maintains goodput. Bound the time a request may wait in a queue, and prefer fast failure over unbounded queueing [208].
  - **Scaling path.** Indexes → caching → read replicas (stale-read caveats) [217] → partitioning (once tables exceed memory) [218] → sharding or cells [190].
- **Practices.**
  - Profile before optimising.
  - Set performance budgets per endpoint (p95/p99).
  - Use per-tenant dashboards for heavy tenants.
  - Pre-provision headroom for recovery: static stability [198].
  - Plan capacity for growth, with growth alerts. Google's launch checklist (c. 2005) asked about "Spare capacity, 10x growth, growth alerts" [234].
- **Mistakes, risks and edge cases.**
  - N+1 queries.
  - Unbounded result sets.
  - Cache keys missing tenant_id (a data leak, not just a performance bug).
  - Thundering herd after a deploy or cache flush.
  - Retry amplification [188].
  - Synchronised cron jobs at :00.
  - Hot partitions caused by one large tenant.
  - Autoscaling that hits connection-pool limits.
  - Garbage-collection pauses.
- **Tools.**
  - APM / profilers.
  - Query analysers.
  - In-memory caches (Valkey/Redis-class).
  - CDN.
  - Managed queues.
  - Load tools.
  - Autoscalers.
- **Exit deliverables.**
  - Capacity model.
  - Performance budget per endpoint.
  - Load-test report.
  - Scaling-path ADR.
  - Cache key and TTL catalogue.
- **Depends on → feeds.** DISC, DATA, API → TEST, LCH, COST.

## 2.17 Logging, monitoring, observability and alerting
- **Consider.**
  - Telemetry standard.
  - Signal stability.
  - SLIs and SLOs.
  - Alert design.
  - Dashboards.
  - Audit logs.
  - PII in telemetry.
  - Cardinality and cost.
  - Sampling.
  - External monitoring.
  - Status page.
- **Why it matters.** You cannot operate what you cannot see, and alert fatigue causes missed incidents. Telemetry can itself leak data or blow the budget.
- **Implement.** OBS-01…09.
  - **OpenTelemetry stability.**
    - Traces are stable. Logs bridge, SDK and protocol are stable. The metrics API and protocol are stable, but metrics SDK status varies by language [184].
    - Profiles reached public Alpha in March 2026 and are not for critical production use [185].
    - HTTP semantic conventions were declared stable [204].
  - **SLOs.** SLIs are good events divided by valid events, with SLOs below 100% and an error-budget policy [187].
  - **Burn-rate alerts** (starting point for a 99.9% SLO, from SRE Workbook Table 5-8) [186]:

    | Burn rate | Long window | Short window | Budget consumed | Action |
    |---|---|---|---|---|
    | 14.4× | 1 h | 5 min | 2% | Page |
    | 6× | 6 h | 30 min | 5% | Page |
    | 1× | 3 d | 6 h | 10% | Ticket |

    The short window is 1/12 of the long window.
  - **Signals.** Use the four golden signals and page on symptoms [196]. Use RED for services [209] and USE for resources [201].
  - **Logging.** Never log tokens, passwords, keys, card data, PII or session IDs. Do log authentication successes and failures, authorisation failures and validation failures [197].
  - **Cardinality.** Every label combination is a new time series. Never use user IDs or emails as labels [210], so tenant_id goes on traces and logs, not on metrics (except for a bounded "top tenants" set).
  - **Sampling.** Head sampling is cheap but may drop error traces. Tail sampling keeps them but is stateful and costly [203].
- **Practices.**
  - Every alert links to a runbook [44].
  - Every page is actionable.
  - Use correlation IDs end-to-end.
  - Make the audit log append-only with its own retention and access control.
  - Run synthetic checks from outside your provider.
  - Host the status page and monitoring separately from the system they monitor. Google's June 2025 remediation included making status and monitoring independent of the affected cloud infrastructure [180].
- **Mistakes, risks and edge cases.**
  - Paging on CPU usage.
  - No SLO, so every blip is a page.
  - Logs containing request bodies with secrets.
  - A per-tenant metric label that explodes cost.
  - Clock drift skewing traces.
  - Telemetry pipeline backpressure taking down the app (use non-blocking exporters).
  - Logging during an incident overwhelming ingestion.
  - Alert routing to people who have left.
- **Tools.**
  - OpenTelemetry SDKs and collector.
  - Metrics stores (Prometheus-class).
  - Log stores.
  - Tracing backends.
  - Commercial observability suites.
  - Paging and on-call tools.
  - Synthetic monitoring.
  - Hosted status pages.
- **Exit deliverables.**
  - Telemetry standard (naming, required attributes, PII rules).
  - SLO document with error-budget policy.
  - Alert catalogue with runbooks.
  - Dashboards.
  - Audit log spec.
  - Telemetry cost budget.
- **Depends on → feeds.** DISC (NFRs), ARCH → REL, LCH, MNT, COST.

## 2.18 Reliability, fault tolerance and disaster recovery
- **Consider.**
  - RPO and RTO.
  - DR tier.
  - AZ redundancy.
  - Static stability.
  - Dependency isolation.
  - Backups and ransomware.
  - Incident response.
  - Postmortems.
  - Chaos and game days.
- **Why it matters.** A backup counts only once it has been restored. Replication copies corruption and accidental deletes along with good data [189]. Recovery paths that need a control plane fail when the control plane fails [219].
- **Implement.** REL-01…09.
  - **DR options** [189], in increasing cost and complexity:
    1. Backup and restore.
    2. Pilot light.
    3. Warm standby.
    4. Active/active.
  - **Failover.** Should use data-plane operations. Prefer scripted manual failover over automatic failover, used with caution [189].
  - **Static stability patterns** [198, 219]:
    - independent startup;
    - pre-provisioned capacity;
    - keep working on existing state;
    - bounded asynchronous interactions.
  - **Ransomware.** Keep offline, encrypted backups and test their availability and integrity regularly [202].
  - **Incident response.** An Incident Commander is the single source of truth. Add a scribe and a communications liaison, with clearly separated responsibilities [200, 211]. Postmortems are blameless [239].
  - **Chaos.** Steady-state hypothesis, real-world events, minimal blast radius, automation [199]. Define stop conditions, run in non-production first [257], and run game days with real responders [258].
- **Practices.**
  - Run a DR drill at least every quarter with a timed RTO.
  - Use a separate backup account with separate credentials.
  - Keep a dependency list classified by criticality and fallback.
  - Use fail-static behaviour for config and feature data.
  - Keep break-glass paths free of the dependencies they might need to bypass [183].
- **Mistakes, risks and edge cases.**
  - Untested restores.
  - Backups encrypted with keys that live only in the compromised account.
  - DR region missing quotas or images.
  - Failover that depends on the failed region's control plane or on global services.
  - Status page down with the product.
  - On-call unable to log in because the identity provider is down.
  - Partial outages: one tenant, one region, one feature.
  - Restoring a single tenant from a pooled database (design per-tenant export or restore tooling).
  - Split-brain on failback.
- **Tools.**
  - Managed backup/PITR.
  - Cross-account and cross-region replication.
  - Fault-injection services and chaos tools.
  - Incident management and paging tools.
  - Status pages.
  - Postmortem templates.
- **Exit deliverables.**
  - RPO/RTO table.
  - DR plan and runbooks.
  - Restore and failover test evidence.
  - Incident response plan with severity matrix and comms templates.
  - Postmortem template.
  - Game-day report.
- **Depends on → feeds.** ARCH, DATA, CLD, OBS → LCH, MNT, PRIV (breach), OPS.

## 2.19 Data privacy, compliance and regulation
- **Consider.**
  - What personal data is processed, where, by whom and for how long.
  - Customer contracts (DPA).
  - Sub-processors.
  - Transfers.
  - Data subject rights.
  - Breach duties.
  - Sector and feature triggers.
  - Attestations buyers will ask for.
- **Why it matters.** Several regimes now impose engineering duties on ordinary SaaS. Obligations are triggered by data, users' locations, customers and features, not only by sector.
- **Implement.** PRIV-01…10. Status as of November 2026:

| Regime | Applies when | Engineering duty | Key dates | Refs |
|---|---|---|---|---|
| GDPR | Personal data of people in the EU | RoPA, DPIA, DSAR export and erasure, 72 h breach notice, sub-processor control, storage limitation | In force. Digital Omnibus GDPR changes are **proposals only** | 240, 241, 243, 266, 267, 269 |
| EU Data Act | You provide a data processing service (SaaS) | Switching and export support. Phase-out of switching and egress charges | Applied 2025-09-12. Switching-charge ban from 2027-01-12 (per law-firm commentary; check the Regulation text before relying on it) | 212, 229, 230 |
| EU Cyber Resilience Act | Product with digital elements, **including its remote data processing (RDPS)**. Standalone SaaS is out of scope | Report actively exploited vulnerabilities and severe incidents (early warning within 24 h; followed by staged reports under Art. 14). Vulnerability handling | Reporting since 2026-09-11. Full application 2027-12-11. Commission guidance 2026-07-27 | 225, 226, 253, 254 |
| EU AI Act | Providing or deploying AI systems | Prohibited practices, AI literacy, **Art. 50 transparency (AI interaction disclosure, marking and labelling generated content; since 2026-08-02)**, GPAI duties, high-risk duties per use case | Prohibitions 1–8 and AI literacy since 2025-02-02. GPAI and governance since 2025-08-02 (2027-08-02 for GPAI models already on the market). Omnibus in force 2026-07-27: new Prohibition 9 from **2026-12-02**, Annex III high-risk 2027-12-02, Annex I 2028-08-02. Art. 50(2) marking grace period for existing systems ends 2026-12-02 | 223, 224, 270, 271 |
| European Accessibility Act | In-scope consumer services (e.g. e-commerce, banking). Services exemption for microenterprises | Accessibility per EN 301 549. The Official Journal still cites V3.2.1 (WCAG 2.1). V4.1.1 (WCAG 2.2) is published but not yet cited | Applies from 2025-06-28 | 24, 249, 255 |
| NIS2 | Sector and size thresholds | Risk measures, incident reporting | Transposition overdue in some states (referrals 2026-07) | 227 |
| India DPDP Act and Rules | Digital personal data processed in India | Consent, safeguards, breach reporting, retention limits | Rules notified Nov 2025. Core duties about 18 months later (≈ May 2027) | 244 |
| CCPA/CPRA regulations | Above the California thresholds | Risk assessments, ADMT notices and opt-out, cybersecurity audits | Effective 2026-01-01, phased to 2027–2030 | 245 |
| Other US states | Per-state thresholds | Rights handling, opt-outs, assessments | About 24 comprehensive laws (count depends on whether Florida is included) | 248 |
| PCI DSS v4.0.1 | You touch card data | Payment-page script integrity (6.4.3, 11.6.1), or meet the SAQ A eligibility criterion | Future-dated requirements effective 2025-03-31 | 231 |
| HIPAA | You handle PHI as a business associate | Security Rule. The NPRM would mandate encryption and MFA | Final rule not issued (estimated July 2027) | 246 |
| SOC 2 / ISO 27001:2022 / ISO 42001 | Customer-driven (voluntary) | Control evidence. ISMS. AI management system | ISO 27001:2013 transition ended 2025-10-31 | 247, 250, 252 |

- **Practices.**
  - Privacy by design: minimise collection and set a purpose per field.
  - Retention in code.
  - Erasure across live data, search indexes, caches, analytics and third parties. Backups put "beyond use" and allowed to expire [266].
  - Keep the sub-processor list current and give change notice. The controller remains responsible for the whole chain [267, 268].
  - Keep EU-US transfers on the Data Privacy Framework with an SCC fallback while the CJEU appeal is pending [228].
  - A SOC 2 report covers only the scope the company chose: security is the only mandatory category, Type 1 is design at a point in time, Type 2 is operating effectiveness over a period [250]. Read the system description and carve-outs [251].
- **Mistakes, risks and edge cases.**
  - Planning against proposed law (the GDPR Omnibus) instead of law in force.
  - Assuming SaaS is out of CRA scope when you ship a device or app whose cloud back-end is RDPS.
  - PII in logs and analytics, which is outside DSAR tooling.
  - Test environments seeded with production data.
  - LLM prompts or embeddings containing personal data.
  - Deletion requests for users who belong to several tenants (the controller is the customer).
  - A legal hold that conflicts with erasure.
  - Treating "SOC 2 passed" as "secure".
- **Tools.**
  - Data catalogue and discovery.
  - Consent management.
  - DSAR workflow tooling.
  - Compliance automation platforms.
  - Policy-as-code evidence collection.
  - GRC registers.
- **Exit deliverables.**
  - Regulatory trigger register.
  - RoPA and data map.
  - DPIAs.
  - DPA and sub-processor list.
  - DSAR and breach runbooks.
  - Retention schedule.
  - Accessibility statement (if applicable).
  - Attestation roadmap.
- **Depends on → feeds.** DISC → DATA, SAAS, OBS, REL, LCH, INT.

## 2.20 Third-party integrations and external services
- **Consider.**
  - Inventory and criticality.
  - Data shared.
  - Contracts and SLAs.
  - Auth and credentials.
  - Failure handling.
  - Rate limits.
  - Webhooks.
  - Exit plans.
  - Supply-chain risk.
- **Why it matters.** Each vendor is part of your availability and your attack surface, and is a sub-processor under GDPR. NIST SP 800-161r1 (Upd. 1, Nov 2024) is the reference framework for supply-chain risk management [87].
- **Implement.** INT-01…09:
  - INT-08 email deliverability: sign-up, invites, password reset and dunning all depend on mail reaching the inbox.
  - INT-09 notifications.
  - **Inbound webhooks** [59, 72]:
    - verify the signature over the raw body;
    - enforce timestamp tolerance (the library default is 5 minutes, never 0);
    - dedupe by event ID, because order is not guaranteed;
    - acknowledge with a 2xx quickly and process via a queue;
    - roll signing secrets with an overlap period.
  - **Outbound webhooks.** Follow Standard Webhooks: `webhook-id`, `webhook-timestamp` and `webhook-signature` headers, with HMAC-SHA256 or Ed25519 signatures. Retry with backoff over days and disable on 410 [59, 60].
  - **Resilience.** Wrap each provider in an adapter with a circuit breaker [68].
- **Practices.**
  - Use one owner per vendor.
  - Check the scope and carve-outs of vendor attestations before relying on them [251].
  - Rehearse credential rotation. After a CI compromise, CISA's guidance was to rotate all secrets [129].
  - Keep sandbox parity tests.
  - Monitor vendor status and latency.
  - Have a documented degraded mode for each critical vendor.
- **Mistakes, risks and edge cases.**
  - Synchronous calls to a payment or email provider inside a request without a timeout.
  - Provider rate limits hit at month-start renewals [72].
  - Webhook replay or forgery.
  - Vendor API deprecations missed.
  - A vendor acquisition or licence change.
  - Customer OAuth tokens left behind after an integration is disconnected.
  - SSRF through customer-configured integration URLs.
- **Tools.**
  - API gateways and egress proxies.
  - Webhook delivery services.
  - Secret managers.
  - Vendor-risk questionnaires.
  - Status aggregators.
  - API testing tools for contract checks.
- **Exit deliverables.**
  - Vendor register.
  - Integration adapter standard.
  - Webhook spec.
  - Vendor risk reviews.
  - Exit plans for critical vendors.
- **Depends on → feeds.** DISC (build vs buy), ARCH → API, PRIV, OBS, REL.

## 2.21 Documentation and engineering standards
- **Consider.**
  - Audiences: engineers, operators, customers, auditors.
  - Doc types.
  - Where docs live.
  - How docs stay current.
  - Standards enforcement.
- **Why it matters.** Documentation is how ownership survives turnover. It also lowers the bus factor and speeds up incidents. Runbook details "go stale at the rate production changes" [44].
- **Implement.** DOC-01…07.
  - Organise user docs with Diátaxis: tutorials, how-to guides, reference, explanation [14].
  - Treat docs as code: same workflow as code, and block merges when docs are missing [25].
  - Design docs cover goals, non-goals, alternatives and trade-offs. Use a 1–3 page "mini" doc for small changes, and skip the doc when the solution is obvious [28].
  - Give every alert a playbook entry, and automate playbooks that are deterministic [44].
- **Practices.**
  - Generate API reference from OpenAPI.
  - Keep a public changelog.
  - Treat ADRs as the decision history.
  - Enforce standards with formatters, linters and CI rather than prose.
  - Use an onboarding checklist.
  - Review a runbook every time it is used.
- **Mistakes, risks and edge cases.**
  - Wiki docs separated from the code, which go stale.
  - Design docs that are just implementation manuals [28].
  - Runbooks no one has tested.
  - Undocumented tribal knowledge in one person.
  - Docs that expose secrets or internal hostnames publicly.
- **Tools.**
  - Markdown in the repository.
  - Static doc sites.
  - OpenAPI doc renderers.
  - Diagram-as-code.
  - Linters and formatters.
  - Service catalogues for runbook links.
- **Exit deliverables.**
  - README and onboarding guide.
  - ADR log.
  - API reference and changelog.
  - Runbook set.
  - Coding standards (as config).
  - Customer docs.
  - Trust/security page (B2B).
- **Depends on → feeds.** Runs alongside all domains. Feeds OPS and LCH.

## 2.22 Cost optimisation and infrastructure budgeting
- **Consider.**
  - Budgets and alerts.
  - Allocation.
  - Unit economics.
  - Pricing vs cost to serve.
  - Commitments.
  - Data-transfer and telemetry costs.
  - Non-production waste.
- **Why it matters.** The cost to serve decides whether a pricing model is viable. Cost surprises often come from data transfer, NAT, logs and metrics rather than compute [194, 210].
- **Implement.** COST-01…07.
  - **FinOps Framework.** Phases Inform, Optimize and Operate. Domains include Understand Usage & Cost, Quantify Business Value (unit economics), Optimize Usage & Cost, and Manage the FinOps Practice [192].
  - **FOCUS 1.4.** Ratified 2026-06-04. It adds Invoice Detail and Billing Period datasets, which helps with multi-provider cost normalisation [213].
  - **Commitments.** Savings Plans commit to an hourly spend for 1 or 3 years. "Up to 72%" savings is the vendor's ceiling [215].
  - **EU Data Act egress relief.** Providers offer it on request or at cost, with different terms per provider [212].
- **Practices.**
  - Tag at creation and enforce tags with policy (CNT-06).
  - Show cost per tenant for the largest tenants.
  - Put an ingestion budget on observability.
  - Review costs monthly with engineering owners.
  - Make architecture decisions with cost as an explicit NFR.
- **Mistakes, risks and edge cases.**
  - Untagged resources.
  - Idle non-production running 24/7.
  - Cross-AZ chatty services.
  - NAT carrying traffic to object storage [194].
  - Debug logging left on.
  - High-cardinality metrics [210].
  - Committing before usage is stable.
  - Free-tier abuse.
  - A runaway job or LLM spend without caps (unbounded consumption, LLM10 [98]).
- **Tools.**
  - Cloud cost explorers and budgets.
  - FOCUS exports.
  - FinOps platforms.
  - Kubernetes cost allocation tools.
  - Anomaly detection.
  - Scheduled shutdown tooling.
- **Exit deliverables.**
  - Budget and alert setup.
  - Tagging policy.
  - Cost model per tenant and per transaction.
  - Monthly cost review record.
  - Commitment plan (when the baseline is stable).
- **Depends on → feeds.** DISC (pricing), CLD, OBS → OPS, DISC (pricing revisions).

## 2.23 Production readiness and launch management
- **Consider.**
  - Readiness criteria.
  - Who signs off.
  - Rollout plan.
  - Load proof.
  - Rollback.
  - Support.
  - Communications.
  - Legal readiness.
  - Hypercare.
- **Why it matters.** A launch concentrates risk: new traffic, new code paths and new customers. Google's Production Readiness Review covers architecture and dependencies, monitoring, emergency response, capacity, change management and performance [233]. Its launch checklist adds failure modes, canaries, staged rollouts and spare capacity [234].
- **Implement.** LCH-01…09. See §6 for the full gate.
  - Use dark launch behind a flag, then a canary cohort, then a percentage rollout [259, 260].
  - Post status-page updates with an acknowledgement, the known impact and a promise of further updates, roughly every 30 minutes during an incident [256].
- **Practices.**
  - The PRR happens before GA and again on major change, not once.
  - Name a launch commander.
  - Set go/no-go criteria in advance.
  - Run a game day [258].
  - Agree a freeze window around launch.
  - Prepare the comms plan (internal, customers, status page).
- **Mistakes, risks and edge cases.**
  - Launching on the same day as a large migration.
  - Marketing traffic spikes not shared with engineering.
  - Third-party quotas (email, SMS, payment) not raised.
  - DNS TTLs too long for a cutover.
  - The support team not trained.
  - SLA promised above what the SLO supports.
- **Tools.** Launch checklist templates. Feature flags. Load testing. Status page. Incident tooling. Support desk.
- **Exit deliverables.**
  - Signed PRR.
  - Go/no-go record.
  - Rollout plan.
  - Load-test evidence.
  - Rollback evidence.
  - Support runbook.
  - Comms plan.
- **Depends on → feeds.** All P3 items → MNT, OPS.

## 2.24 Post-launch maintenance, upgrades and continuous improvement
- **Consider.**
  - Patching.
  - EOL tracking.
  - Dependency upgrades.
  - SLO review.
  - Postmortem follow-through.
  - Flag and code cleanup.
  - Deprecations.
  - Access reviews.
  - Key rotation.
- **Why it matters.** Software decays as its dependencies age. CISA's BOD 26-04 (2026-06-10) revoked BOD 19-02 and BOD 22-01, replacing the flat KEV deadline with risk-based remediation timelines, as short as three days for the highest tier. It binds US federal agencies, but works as a sensible benchmark for anyone [232].
- **Implement.** MNT-01…08.
  - Track EOL dates automatically, for example through the endoflife.date API or iCal feeds [242].
  - **API version support.** Benchmarks from large providers:
    - GitHub supports the previous REST API version for at least 24 months [265];
    - Stripe pins accounts to a version, ships monthly non-breaking releases and twice-yearly breaking releases [264].
- **Practices.**
  - Patch-SLA matrix (exploited × exposed × impact).
  - Monthly dependency-upgrade day.
  - Quarterly runtime and DB upgrade review.
  - Postmortem actions tracked to closure.
  - Flag expiry enforcement.
  - Quarterly access recertification.
- **Mistakes, risks and edge cases.**
  - Major-version upgrades postponed until the version is out of support.
  - Transitive dependencies ignored.
  - Base images never rebuilt.
  - Certificate or domain expiry.
  - Expiring third-party API versions.
  - Postmortem actions that never close.
  - Dormant admin accounts.
- **Tools.** Dependency bots. EOL trackers. Vulnerability management platforms. Access review tooling. Calendars and recurring tickets.
- **Exit deliverables (ongoing).**
  - Patch SLA report.
  - EOL calendar.
  - SLO review notes.
  - Postmortem action tracker.
  - Access review records.
- **Depends on → feeds.** OBS, REL, SEC → OPS.

## 2.25 Engineering operations, technical debt and long-term ownership
- **Consider.**
  - Ownership.
  - On-call health.
  - Debt management.
  - Metrics.
  - Knowledge concentration.
  - Platform investment.
  - Architecture evolution.
- **Why it matters.** Systems without owners rot. About 65% of 133 popular GitHub projects had a truck factor of 2 or less [263]. Unsustainable on-call causes attrition and errors.
- **Implement.** OPS-01…07.
  - Use a service catalogue as the ownership registry [238].
  - Google's on-call guardrails: no more than 25% of time on-call, at most 2 incidents per 12-hour shift [262]. Treat these as a benchmark for teams large enough to staff rotations. Small teams should limit paging hours and escalate to vendors instead.
  - Classify debt with the quadrant (prudent/reckless × deliberate/inadvertent) [235].
  - Platform as a product: self-service and secure by default [236].
  - Productivity "cannot be measured by a single metric or dimension" (SPACE) [261]. Use DORA at team level [237].
- **Practices.**
  - Reserve a fixed share of every cycle for debt and maintenance.
  - Keep a debt register with an owner and the cost of delay.
  - Review ADRs periodically.
  - Write deprecation plans for internal components.
  - Rotate on-call and incident roles.
  - Pair and rotate people across critical systems.
- **Mistakes, risks and edge cases.**
  - DORA metrics used as individual targets.
  - "Hero" engineers holding critical knowledge alone.
  - A platform team built before the product has users.
  - Debt only paid during crises.
  - Orphaned services after a re-org.
- **Tools.**
  - Service catalogues (Backstage-class).
  - Engineering-metrics tools.
  - Issue trackers with a debt label.
  - On-call analytics.
  - Architecture review boards (lightweight).
- **Exit deliverables (ongoing).**
  - Service catalogue.
  - On-call health report.
  - Debt register.
  - Quarterly engineering review.
  - Bus-factor map.
- **Depends on → feeds.** Everything → DISC (the next cycle).

---

# 3. Recommended implementation sequence, from idea to production

Each phase ends at a **gate**. Do not start the next phase until its gate items are met. Work inside a phase runs as parallel tracks. Editable diagram: `diagrams/implementation-sequence.drawio`. Source: `diagrams/implementation-sequence.mmd`.

```mermaid
flowchart LR
  P0["P0 Discover"] -->|Gate 0| P1["P1 Foundation<br>ADRs + walking skeleton"]
  P1 -->|Gate 1| P2["P2 Build<br>SaaS primitives"]
  P2 -->|Gate 2| P3["P3 Harden"]
  P3 -->|Gate 3| P4["P4 Launch-ready"]
  P4 --> G{"Go / No-go<br>section 6"}
  G --> P5["P5 Launch + hypercare"]
  P5 --> P6["P6 Operate and scale"]
  P6 -.->|next cycle| P0
```

| Phase | Goal | Items in this phase (generated from §1) | Gate to exit |
|---|---|---|---|
| **P0 Discover** (1–4 wks) | Decide what to build and the constraints | DISC-01…10 | Product brief, NFR scenarios, regulatory screen, build-vs-buy sheet, risk register |
| **P1 Foundation** (2–4 wks) | Walking skeleton to production-like infrastructure with all the hard-to-reverse decisions made | ARCH-01…05, 11. STACK-01…05. FE-01, 07. API-01, 02. DATA-01. IAM-01, 09, 14. SEC-01…04. TEST-01. GIT-01…03, 05…07. CICD-01…03. CNT-01…03, 08. CLD-01, 02, 05. DEP-01. REL-01. PRIV-01, 02, 07. INT-01. DOC-01, 02, 06. COST-01, 02 | Skeleton deployed by pipeline from trunk into staging and prod accounts. ADRs for tenancy, identity, data store, compute, IaC, API style. Budgets live |
| **P2 Build** (MVP features) | Core features built with SaaS primitives and security in place from the start | ARCH-06, 07, 09. FE-02…06, 08, 10, 11. API-03…13. DATA-02…05, 07. IAM-02…08, 13. SAAS-01…08, 15, 16. SEC-06…08, 12, 13. TEST-02…05, 10. CICD-05, 08. CNT-07. CLD-03, 04, 09. DEP-02…05, 07. PERF-02. OBS-01, 02. REL-02. PRIV-09. INT-02…04, 06…09. DOC-03, 05. COST-04 | Feature-complete MVP in staging. Cross-tenant suite green. Billing/webhook idempotency proven. Every deploy rollback-safe |
| **P3 Harden** | Make it secure, observable, recoverable and compliant | ARCH-08. FE-09. DATA-08. IAM-11, 12. SAAS-09…11, 13. SEC-05, 09, 14. TEST-07, 08. GIT-04. CICD-04. CNT-04…06. CLD-07. PERF-01, 03…06. OBS-03…07. REL-06, 08. PRIV-03. DOC-04 | SLOs and alerts live with runbooks. Backups and PITR configured. DAST clean of high findings. DSAR and erasure working |
| **P4 Launch-ready** | Prove it under stress and sign off | DATA-06. SEC-10, 11. TEST-06. CICD-07. CLD-08. OBS-08, 09. REL-03, 04, 07. PRIV-04…06, 10. INT-05. DOC-07. LCH-01…04, 06…08. OPS-01 | **§6 checklist fully green**. PRR signed. Go/no-go held |
| **P5 Launch and hypercare** (2–6 wks) | Controlled exposure and fast feedback | DATA-11. TEST-11. CICD-06. DEP-06. REL-05. COST-03, 06. LCH-05, 09. MNT-01…08. OPS-02…05 | SLOs met for 4 weeks. Postmortems closed. Support load stable |
| **P6 Operate and scale** | Enterprise readiness and efficiency | ARCH-10. STACK-06. DATA-09, 10, 12. IAM-10. SAAS-12, 14, 17. TEST-09. CLD-06. REL-09. PRIV-08. COST-05, 07. OPS-06, 07 | Triggered by demand (enterprise deal, scale, regulation). §7 cadence running |

## Critical dependencies (where getting the order wrong costs most)

| If you do this… | …before this | You pay |
|---|---|---|
| Write feature code | Choose data keys, and the tenancy model if the app is multi-tenant (ARCH-04, DATA-01) | A rewrite of every query, plus a high chance of cross-tenant leaks |
| Pick a pricing model | Design metering and entitlements (SAAS-05/07) | A rebuild of billing and limits |
| Build login yourself | Run the build-vs-buy decision (IAM-01) | Months spent on SSO, MFA, passkeys and SCIM |
| Ship features | Set up the CI/CD pipeline and IaC (CICD-01…03, CNT-01) | Snowflake environments and unreproducible fixes |
| Write migrations | Agree the expand/contract discipline (DATA-02, DEP-04) | Deploys that cannot be rolled back |
| Launch | Restore drill and game day (DATA-06, LCH-08) | Finding out during the first real incident that backups do not restore |
| Collect personal data | Data map, retention and erasure design (PRIV-01, DATA-08) | Retrofitting erasure across logs, analytics and backups |
| Sign an enterprise contract | SLO measurement and incident process (OBS-03, REL-04) | An SLA you cannot measure or meet |
| Add AI features | Threat-model the LLM risks (SEC-12) and check AI Act triggers (PRIV-07) | Prompt-injection exposure and regulatory surprises |

## MVP vs enterprise: what changes
- **MVP minimum.** Every **M** item tagged MVP, plus every **S** item whose trigger applies.
- **Enterprise additions.**
  - SSO and SCIM (IAM-10).
  - Tenant audit log visible to customers (SAAS-11).
  - Dedicated tier, stamps and residency (SAAS-12/14, ARCH-10).
  - SOC 2 Type 2 / ISO 27001 (PRIV-08).
  - Annual penetration test plus vendor reviews (SEC-10, INT-05).
  - SBOM, signing and SLSA L3 (CICD-04).
  - Signed commits (GIT-04).
  - Canary with automated analysis (DEP-03).
  - Multi-region where the RTO demands it (CLD-06).
  - Change-management policy (DEP-06).
  - A FinOps practice (COST-07).

---

# 4. Critical architectural and technical decisions

Each decision gets an ADR in P1. "Reversal cost" means the cost of changing your mind after launch.

| # | Decision | Options | Recommended default | Deviate when | Reversal cost | Refs |
|---|---|---|---|---|---|---|
| DEC-01 | Tenancy model | Silo, pool, bridge, stamps | Pool, with a tenant-to-deployment map | Regulated or high-isolation customers, very uneven tenant sizes, residency → bridge or stamps for those tenants | Very high | 57, 58, 61, 75 |
| DEC-02 | Isolation enforcement | App layer, DB RLS, schema-per-tenant, DB-per-tenant | App-layer checks plus RLS as a safety net | Hundreds of large tenants needing per-tenant restore → DB-per-tenant for that tier | High | 55, 65, 74 |
| DEC-03 | System decomposition | Monolith, modular monolith, microservices | Modular monolith | Independent scaling, team autonomy at scale, compliance boundary | High | 15–17 |
| DEC-04 | Primary data store | Relational, document, key-value, multi-model | Managed relational (ACID, constraints, RLS) | Data that is clearly non-relational at scale | Very high | 53, 54 |
| DEC-05 | Identity | Build, open-source IdP, managed IdP | Buy or adopt (managed or open-source IdP) | Identity *is* the product, or strict sovereignty | High | 89, 91, 110 |
| DEC-06 | Authorisation model | RBAC, ABAC, ReBAC | Tenant-scoped RBAC behind one policy interface | Sharing, hierarchies, per-object permissions → ReBAC | Medium (if behind an interface) | 102–104, 120 |
| DEC-07 | Browser session model | Cookie session/BFF, SPA with tokens | BFF with HttpOnly cookies | Native mobile clients (use PKCE plus secure storage) | Medium | 93, 101 |
| DEC-08 | Compute platform | PaaS, serverless, containers, Kubernetes | The lowest-ops platform that meets the NFRs | About 10+ services, multiple teams, a platform team | Medium | 177, 221 |
| DEC-09 | API style | REST, GraphQL, gRPC | REST plus OpenAPI externally, gRPC internally if needed | Many client shapes with aggregation needs → GraphQL with limits | High (public) | 52, 76, 77 |
| DEC-10 | Sync vs async | Request/response, queues, events, workflows | Sync for user paths, queues for side effects, plus the outbox | Long-running, multi-step work → workflow engine or sagas | Medium | 34, 36, 66 |
| DEC-11 | Region and DR tier | Single-AZ, multi-AZ, pilot light, warm standby, active/active | Multi-AZ plus backup/restore or pilot light | The RTO/SLO in contracts requires more | High | 189, 191 |
| DEC-12 | Billing ownership | Build, processor plus in-house entitlements, merchant of record | Processor or MoR, plus an in-house entitlement service | Billing is a core differentiator | High | 63, 86 |
| DEC-13 | IaC tool and licence | Terraform (BUSL), OpenTofu (MPL), Pulumi, cloud-native | Any, with the licence decision recorded | – | Medium | 144, 166 |
| DEC-14 | Observability stack | OpenTelemetry plus OSS backends, or a commercial suite | OpenTelemetry instrumentation regardless of backend | – | Low (if OTel) | 184 |
| DEC-15 | Repository strategy | Monorepo, polyrepo | Monorepo for one product team | Independent release cadences or ownership boundaries | Medium | – |
| DEC-16 | Feature-flag platform | In-house, SaaS, OSS | OpenFeature API, with any provider behind it | – | Low | 148 |

---

# 5. Commonly overlooked production risks

| # | Risk | Failure scenario | Detection | Mitigation (IDs) | Refs |
|---|---|---|---|---|---|
| R1 | Configuration pushed out globally | A bad config or feature file reaches every node in seconds and the fleet crashes | Health-gated staged rollout; config canaries | Stage config like code, validate it as untrusted input, keep last-known-good, kill switch (DEP-02, REL-06) | 179–183 |
| R2 | Shared-fate dependencies | Edge, identity, DNS or status page sit on the provider that is failing | Dependency map with shared-fate flags | Independent status page and monitoring, break-glass outside the main identity provider, data-plane failover (OBS-08, IAM-12, CLD-04) | 178, 180, 183, 220 |
| R3 | Cross-tenant data leak | A missing tenant filter in an export, job, cache key or search index | Cross-tenant test suite; RLS as a backstop; audit logs | SAAS-02/03, TEST-03, PERF-03 (tenant-keyed cache) | 55, 97 |
| R4 | Restore that does not work | Backups exist but are corrupt, incomplete, or have keys locked in a compromised account | Scheduled timed restore drills | DATA-05/06, REL-08 | 80, 189, 202 |
| R5 | Rollback blocked by a data change | A new format is written, rollback fails to read it, the outage extends | Rollback rehearsal | Two-phase deploys and expand/contract (DEP-04, DATA-02) | 150, 156 |
| R6 | Migration lock storm | DDL waits on a lock, then queues all traffic behind it | Lock monitoring | lock_timeout, batched backfills, TEST-07 | 70 |
| R7 | Retry amplification and thundering herd | Dependency recovers and retries at every layer overwhelm it; cold cache after a deploy | Load tests with cold cache; retry metrics | API-09, PERF-03, PERF-06 | 188, 207, 208 |
| R8 | CI/CD supply-chain compromise | Mutable action tag or npm package exfiltrates secrets | Scorecard; SBOM diffs; secret scanning | CICD-03/04, CICD-08 cooldown, credential-rotation runbook | 129–131, 135 |
| R9 | Non-idempotent side effects | Client or webhook retries cause double charges, emails or provisioning | Duplicate-event metrics | API-05, API-10, INT-03, SAAS-06 | 62, 72, 79 |
| R10 | Webhook ordering and forgery | Events arrive out of order or are replayed or forged | Signature failures; dedupe hits | INT-03, Standard Webhooks | 59, 72 |
| R11 | Recovery depends on the control plane | Autoscaling or launches fail during a regional event | Game day without control-plane APIs | Static stability, pre-provisioning (REL-02, PERF-05) | 178, 198, 219 |
| R12 | Telemetry cost explosion or leakage | A tenant_id or user_id metric label causes a bill shock; secrets show up in logs | Cardinality dashboards; log scanning | OBS-02, OBS-07 | 197, 210 |
| R13 | Erasure that misses copies | A deleted user survives in logs, analytics, search, backups or vendors | DSAR audit trail | PRIV-03, DATA-08, sub-processor register | 83, 266, 267 |
| R14 | Account recovery bypass | The help desk or email reset bypasses MFA or passkeys | Recovery-path threat model | IAM-08 | 109 |
| R15 | Impersonation abuse | A support session acts with no expiry and no audit | Impersonation audit alerts | IAM-11, SAAS-13 | 123 |
| R16 | Licence change in a core dependency | Vendor relicenses (BUSL, SSPL) and a fork or migration is needed | Licence register review | STACK-03 | 21, 22, 166 |
| R17 | Planning against the wrong regulatory text | Building for a proposed law, or missing that a law applies (Data Act switching, CRA RDPS) | Regulatory trigger register with dated review | PRIV-07 | 223, 225, 230, 241 |
| R18 | Time and date edge cases | DST gaps, stale tzdata, month-end billing, leap day | Time-travel tests | FE-08, image rebuilds | 42 |
| R19 | Quota and limit ceilings | Provider quotas hit during launch or failover | Quota register and alerts | CLD-08 | 216 |
| R20 | Flag and debt accumulation | Old flags interact and cause outages; nobody understands the code paths | Flag age report | DEP-05, MNT-05, OPS-03 | 151, 235 |
| R21 | Key-person dependency | The only person who knows billing or infra leaves | Bus-factor map | OPS-05, DOC-04 | 263 |
| R22 | AI feature abuse | Prompt injection triggers tool actions; cost runs away | LLM telemetry; spend caps | SEC-12, COST-04 | 98 |
| R23 | Accessibility assumed from tool results | The automated scanner passes but users cannot complete tasks | Manual audits | FE-03, TEST-08 | 173, 174 |
| R24 | Status page and comms failure | Customers learn about the outage from social media | Comms drill | REL-04, OBS-08, LCH-06 | 180, 256 |

---

# 6. Pre-launch production readiness checklist (gate P4 → P5)

Tick every box, or record a signed exception that names an owner and a date.

**Architecture and decisions**
- [ ] ADRs accepted for DEC-01–DEC-16. HLD and its C4 L1/L2 current. Dependency failure-mode table complete (ARCH-01/02/11).
- [ ] Well-Architected review done. High-risk items fixed or accepted (ARCH-08).

**Security**
- [ ] Threat models current. ASVS L1 (or L2) checklist passed (SEC-01/02).
- [ ] No critical or high SAST, SCA or DAST findings open. Secrets scanning clean. Push protection on (SEC-04/05).
- [ ] Penetration test done, including cross-tenant cases, with fixes verified. Third-party if SEC-10 is triggered, otherwise internal WSTG-based (SEC-10).
- [ ] CSP, HSTS and security headers deployed. Cookies Secure, HttpOnly and SameSite (FE-05, IAM-05).
- [ ] MFA available, with a phishing-resistant option. Password policy per 800-63B-4. Recovery path reviewed (IAM-02/03/08).
- [ ] Break-glass access tested. Impersonation audited (IAM-11/12).
- [ ] VDP and security.txt published (SEC-11).

**Tenancy and data**
- [ ] Isolation suite green on every endpoint, job and export: other users' IDs, and other tenants' IDs if multi-tenant (TEST-03).
- [ ] Multi-tenant: DB-enforced isolation backstop active and verified to apply to the application role (e.g. RLS forced, app role not the owner), or schema/DB-per-tenant (SAAS-03).
- [ ] PITR enabled. WAL-gap alert live. Separate-account and offline copies exist (DATA-05).
- [ ] Restore drill done, with measured RPO and RTO within target (DATA-06).
- [ ] Migration rehearsed on production-scale data (TEST-07).
- [ ] Retention and erasure jobs running. DSAR export and erasure tested end to end (DATA-08, PRIV-03).

**Reliability and operations**
- [ ] SLOs defined per critical journey. Burn-rate alerts route to on-call. Every alert has a runbook (OBS-03/05, DOC-04).
- [ ] Dashboards up: RED, USE and business KPIs (OBS-06).
- [ ] External synthetic checks run. Status page hosted independently (OBS-08).
- [ ] Multi-AZ verified. Static-stability check passed: the service survives losing an AZ without scaling actions (REL-02).
- [ ] DR runbook exercised. Game day done: restore, failover, dependency failure, paging (REL-03/07, LCH-08).
- [ ] Incident process published: severities, IC, comms templates. On-call coverage defined for the team's size, with paging hours and an escalation path (REL-04, LCH-06, OPS-02).

**Delivery**
- [ ] The pipeline is the only path to production. Actions pinned. OIDC to the cloud. Read-only default token (CICD-03).
- [ ] Rollback rehearsed in production-like staging. Kill switches verified (LCH-04, DEP-05).
- [ ] Rollout plan defined: rolling or blue/green at minimum, with rollback signals. Dark → canary → percentage where DEP-03/LCH-05 apply.
- [ ] Config changes go through the staged pipeline. Last-known-good is retained (DEP-02).

**Performance and capacity**
- [ ] Open-model load, spike and soak tests passed at expected peak × safety factor, including cold cache (TEST-06, LCH-03).
- [ ] Capacity headroom and growth alerts set (PERF-01).
- [ ] Provider and third-party quotas raised (CLD-08).
- [ ] Core Web Vitals within budget on key pages (FE-02).

**Compliance, legal and commercial**
- [ ] Regulatory trigger register reviewed and dated (PRIV-07).
- [ ] RoPA, DPA and sub-processor list published. Transfer mechanism in place (PRIV-01/05).
- [ ] Breach runbook ready (72 h) (PRIV-04).
- [ ] Privacy notice, ToS, cookie consent and accessibility statement published where they apply (PRIV-06/10, LCH-07).
- [ ] Billing tested end to end: trial, upgrade, proration, failed payment, dunning, cancellation, refund, tax (SAAS-06/08).
- [ ] SLA terms are consistent with the SLOs and with measurement capability (LCH-07).

**Cost**
- [ ] Budgets and anomaly alerts on every account. Every production resource tagged (env, service, owner). Cost per customer (or per tenant) estimate validated (COST-01…04).

**Sign-off**
- [ ] PRR signed by engineering, security, product and support owners (LCH-01).
- [ ] Go/no-go record filed (LCH-02).

---

# 7. Post-launch operational checklist

| Cadence | Activity | IDs |
|---|---|---|
| **Continuous** | On-call coverage. Alert triage. Dependency and security scanning. Automated dependency PRs. Synthetic checks. Cost anomaly alerts. Backup job and WAL-gap monitoring | OBS-05, SEC-04, CICD-08, OBS-08, COST-01, DATA-05 |
| **Daily** (hypercare: twice daily) | Review error-budget burn, top errors, failed jobs and DLQ depth, payment failures and support tickets. Check deploy health | OBS-03, API-10, SAAS-06 |
| **Weekly** | On-call handoff and review (pages per shift against the ≤ 2/12 h target). Postmortem reviews. Security finding triage within SLA. Flaky-test report. Dependency upgrade merges | OPS-02, REL-05, SEC-14, TEST-05 |
| **Monthly** | SLO review and error-budget policy decisions. Cost review per service and tenant. Patch-SLA report. Flag expiry sweep. DORA metrics review. Debt register grooming | MNT-03, COST-03, MNT-02, MNT-05, CICD-06, OPS-03 |
| **Quarterly** | Restore drill and DR exercise (timed RTO). Game day. Access recertification (humans, service accounts, vendors). Key and secret rotation check. EOL calendar review. Regulatory trigger register refresh. Capacity forecast. Architecture and ADR review | DATA-06, REL-03/07, MNT-07/08, MNT-01, PRIV-07, PERF-01, OPS-07 |
| **Semi-annually** | Threat model refresh for changed areas. Vendor risk re-review for critical vendors. Runbook audit. Bus-factor map review | SEC-01, INT-05, DOC-04, OPS-05 |
| **Annually** | Penetration test. SOC 2 / ISO surveillance audit (if held). DPIA review. Incident response tabletop with leadership. Pricing and unit-economics review. Commitment and discount renewal decisions | SEC-10, PRIV-08, PRIV-02, REL-04, COST-03/05 |
| **On event** | New sub-processor: notify customers. Breaking API change: deprecation notice and window. New AI feature: AI Act and LLM review. New region or country: residency and regulatory check. Major incident: postmortem within 5 business days | PRIV-05, API-08/MNT-06, SEC-12, PRIV-07, REL-05 |

---

# 8. Definition of Done

## 8.1 Feature-level DoD (every change merged to trunk)
1. Acceptance criteria met. NFR scenarios that apply are verified (DISC-03/04).
2. Code reviewed against the code-health standard. CODEOWNERS approved on sensitive paths (GIT-03).
3. Tests added at the right level. CI green. No new critical or high scanner findings (TEST, SEC-04).
4. Authorisation is enforced in the data-access path. Isolation tests (cross-user, and cross-tenant if multi-tenant) are extended to new endpoints, jobs and exports (IAM-09, TEST-03).
5. Inputs validated. Errors use the Problem Details format. The feature fails closed (API-03/04, SEC-08).
6. Retried operations are idempotent. Outbound calls have timeouts (API-05/09).
7. Migrations follow expand/contract, and the deploy is rollback-safe (DATA-02, DEP-04).
8. The feature is behind a flag (with owner and expiry) if it is incomplete or risky (DEP-05).
9. Telemetry is added: spans, structured logs without PII, metrics without unbounded labels, and audit events for security-relevant actions (OBS-01/02/04/07).
10. Accessibility checked (automated, plus manual for new UI patterns). Every UI state is handled (FE-03/04).
11. Docs updated: API spec and changelog, runbook if operational, ADR if architectural (DOC).
12. Privacy impact considered: new personal data is mapped, its retention set and it is covered by DSAR tooling (PRIV-01/03).
13. Deployed to production through the pipeline and verified against the SLO dashboards.

## 8.2 Product-level DoD (production-ready SaaS)
A SaaS application is production-ready when **all** of the following hold:
1. **Correct.** Critical journeys are covered by automated tests and pass in production synthetic checks.
2. **Secure.** ASVS level met. OWASP Top 10:2025 risks addressed. Penetration test passed (third-party where SEC-10 is triggered). Secrets managed. Supply-chain controls active. VDP published.
3. **Isolated.** One customer's data is invisible to every other customer, enforced in two layers and proven by tests (tenant isolation, in a multi-tenant app). Customers can export their data, and offboarding deletes it.
4. **Observable.** SLOs defined and measured. Burn-rate alerts go to a staffed on-call rota. Every alert has a runbook. The status page is independent.
5. **Recoverable.** Backups restored within RPO and RTO in a drill. The DR runbook has been exercised. Rollback has been rehearsed. A game day has been completed.
6. **Scalable.** Load tests passed at peak × safety factor, including a cold cache. Capacity headroom and quotas are in place.
7. **Compliant.** The regulatory trigger register is current. RoPA, DPA and sub-processor list are published. DSAR and breach procedures have been tested. Payment, health and AI obligations are met where triggered.
8. **Operable.** Every service has a named owner. On-call is sustainable. Incident and postmortem processes are in use.
9. **Affordable.** Budgets and alerts are live. Cost per customer (or per tenant) is known and below the price at the target margin.
10. **Maintainable.** Infrastructure is in code. The pipeline is the only path to production. Dependencies sit inside their support windows. ADRs and docs are current. Bus factor is at least 2 on critical systems.
11. **Signed off.** PRR approved and the go/no-go recorded.

---

# Appendix A. Counterpoints

| Position in this guide | Strongest counter-argument | How to handle it |
|---|---|---|
| Modular monolith first | At large org scale, team autonomy needs service boundaries early. Monolith extraction later is costly | Keep the default, but enforce module boundaries from day one (ARCH-03/09) so extraction stays cheap. The evidence for "monolith first" is practitioner consensus rather than controlled study [15–17] |
| Buy identity and billing | Vendor lock-in, per-MAU pricing at scale, data residency limits | Hide them behind your own interfaces (entitlements, user model). Record exit cost in the ADR (DISC-07). Most published build-vs-buy comparisons come from vendors, so weigh them accordingly [63, 110] |
| RLS as defence in depth | RLS adds planner overhead, footguns and pooler complications. Some vendors advise against it [74] | The app layer remains the primary control. Benchmark RLS on your own schema. If it fails, compensate with stronger test coverage (TEST-03) |
| Avoid Kubernetes for an MVP | Kubernetes gives portability and a hiring standard, and managed control planes are cheap | Use it if you already have the skills and a platform owner. Published adoption thresholds are vendor heuristics [177] |
| Multi-AZ, not multi-region | Regional outages happen [178] | Multi-region does not help with global configuration failures (section 5, R1), and active/active is the most costly option [189]. Move up the DR tiers when contracts demand it |
| SOC 2 as an enterprise requirement | SOC 2 is "compliance theatre": scope is self-defined [251] | Treat it as a sales enabler, not as evidence of security. Security comes from §6, not the report |
| Heavy pre-launch gate | Slows learning. Startups die of irrelevance, not outages | The gate scales by tag: MVP **M** items only. Many items are cheap if built in from P1 and expensive if retrofitted (§3 dependency table) |

# Appendix B. Notes and limitations
- Dates and versions reflect November 2026. Standards and regulations move quickly, so check [review-schedule.md](review-schedule.md) before relying on a date.
- These points rest on weaker evidence. Treat them as provisional:
  - the EU Data Act switching-charge date;
  - the India DPDP and California phase dates;
  - how far the Accessibility Act reaches into SaaS;
  - the minimum SOC 2 observation period;
  - the exact OWASP Top 10:2025 release date;
  - public IPv4 pricing;
  - Kubernetes adoption thresholds.
- Documentation from AWS, Microsoft, Google, Stripe and GitHub is cited for patterns and benchmarks, not as an endorsement. Each pattern has neutral equivalents.
- Hyperscaler numbers, such as deployment bake times and on-call limits, are benchmarks rather than targets.

# Appendix C. Files in this repository
- `averforge-checklist.xlsx`: tracker for every checklist ID, with owner and status columns.
- `references.md`: the numbered references.
- `review-schedule.md`: what to re-check and when.
- `diagrams/implementation-sequence.drawio` and `.mmd`: the phase and gate diagram.
