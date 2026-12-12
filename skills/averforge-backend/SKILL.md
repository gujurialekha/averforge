---
name: averforge-backend
description: Backend engineering, REST/HTTP API, SQL database, multi-tenancy, billing, and integration rules covering API contracts, HTTP semantics, data modelling, migrations, transactions, concurrency, tenant isolation, RBAC/auth boundaries, billing webhooks, and outbound integrations. Use when designing or reviewing server code, REST APIs, database schemas or queries, migrations, multi-tenant isolation, billing, or third-party integrations. Not for login, session or threat-model design (averforge-security), CI/CD (averforge-deploy) or reviewing a finished diff (averforge-review).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "medium"
  review-by: "2027-06-30"
---

# Backend

## Used on its own
Without the averforge skill, apply these rules to the server code, API or schema in front of you. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own API, DATA, SAAS, INT and DOC-03. DATA-05/06 belong to operations and DATA-08 to compliance.

Detail:
- [references/API.md](references/API.md): designing or reviewing an endpoint: contract first, validation, errors, idempotency, pagination, rate limits, versioning, timeouts
- [references/DATA.md](references/DATA.md): schemas and queries: keys, migrations, constraints, pooling, encryption, replicas, partitioning, analytics
- [references/SAAS.md](references/SAAS.md): multi-tenant work: tenant context and isolation, provisioning, entitlements, billing, metering, tax, noisy neighbours
- [references/INT.md](references/INT.md): third-party integrations: adapters, inbound webhooks, vendor credentials, sandboxes, OAuth connections, email
- [references/extra-items.md](references/extra-items.md): the API reference and public changelog (DOC-03)
- [references/http-semantics.md](references/http-semantics.md): methods, status codes, ETag and If-Match, caching, problem details
- [references/api-conventions.md](references/api-conventions.md): resources, filters, pagination, fields, time, field-level errors
- [references/api-communication.md](references/api-communication.md): choosing polling, SSE, WebSockets, webhooks or queues; GraphQL and gRPC
- [references/data-modeling.md](references/data-modeling.md): access patterns, normalisation, keys, foreign keys, time, change history
- [references/transactions-and-concurrency.md](references/transactions-and-concurrency.md): isolation levels, retries, optimistic locking

For identity work, follow the security skill.

## How to work

1. **Contract first.** For any API change, in this order: the pattern is chosen in the ADR (`references/api-communication.md`); the OpenAPI contract is updated following `references/api-conventions.md` and `references/http-semantics.md`, with a row per new route and method in `docs/api/role-matrix.md`; the security reviewer checks it against [references/shared/api-security.md](references/shared/api-security.md); the user accepts it. Only then write the failing tests and implement. Never edit the contract afterwards to match the code.
2. **Test first.** Use the testing skill: write a failing test before production code.
3. **Use the project's foundation.** Read settings only through the config module, log through the project's logger, raise errors in its error format, take the user and tenant from its request context, and check permissions at its one authorisation point. Call another module only through its public entry point. If one of these is missing, say so instead of writing your own (averforge-design's project-structure reference).
4. **Change only the paths in your brief.** Return the files changed, the commands run and the evidence. You don't review yourself.

## Rules that are never skipped

Every app: one user's data is never visible to another user. Check ownership on every read, write, list and export, in the data-access path.

**Tenancy** (multi-tenant apps only (the multi-tenant trigger in `state.md`))
- Resolve tenant context once per request, from a verified membership, never from a client header alone.
- Pass the tenant context to:
  - the database, scoped to the transaction;
  - logs, traces and jobs.
- Every tenant-owned table has `tenant_id`.
- Unique constraints are tenant-scoped.
- Indexes lead with `tenant_id`.
- Cache keys and search indexes include the tenant.
- Background jobs carry tenant context explicitly.
- Database row-level security, or an equivalent, is a backstop under the application checks, never a replacement:
  - force it on table owners;
  - add write checks;
  - the app role is not the table owner.

**API**
- Validate input at the trust boundary with a schema. Reject unknown fields. Set size limits.
- Return errors as RFC 9457 problem details, without stack traces or internals. Fail closed.
- Unsafe operations that clients retry take an idempotency key:
  - store the first response;
  - reject reuse with different parameters;
  - expire keys.
- Paginate with opaque cursors that have a default and a maximum page size. Authorise every page.
- Rate-limit per user and per key, and per tenant in a multi-tenant app. Return 429 with Retry-After.
- Every outbound call has a timeout. Retry only idempotent calls, at one layer, with capped exponential backoff, jitter and a retry budget.
- Background jobs:
  - delivery is at least once;
  - handlers are idempotent;
  - a dead-letter queue has an alarm and a redrive process.
- Scheduled jobs:
  - run on a single runner;
  - send a missed-run heartbeat;
  - use an explicit time zone.

**Data**
- Migrations are code and follow expand, then migrate, then contract.
- Bound DDL lock waits and statement time. Run backfills in batches outside the deploy.
- Every deploy must be roll-back-able.
- Put integrity in the database: foreign keys, CHECK and NOT NULL constraints.
- Store money as integer minor units or decimals.
- Store past instants as UTC timestamps. Store future local times (appointments, local-midnight renewals) as the local date-time plus the IANA zone name, resolved when used. On the wire, RFC 9557 adds a zone suffix to RFC 3339.

**Billing** (paid or tiered plans only)
- The entitlements service decides access. The billing provider is the source of truth for money.
- Webhook handlers are idempotent and don't depend on event order.
- Proration previews pin their timestamp.
- Dunning states are defined.
- Strong customer authentication and disputes are handled where they apply.

**Integrations**
- Each vendor sits behind an adapter with a timeout, a circuit breaker and a fallback.
- Inbound webhooks:
  - verify the signature over the raw body;
  - enforce a timestamp tolerance;
  - dedupe by event ID;
  - acknowledge fast and process from a queue.
- Outbound webhooks are signed, are retried for days, and refuse private IPs (SSRF).
- Transactional email:
  - SPF, DKIM and DMARC on a sending subdomain;
  - bounce handling and suppression lists.

**Uploads**
- Upload straight to object storage with short-lived presigned URLs.
- Check file type by content and scan for malware.
- Serve user content from a separate domain.

