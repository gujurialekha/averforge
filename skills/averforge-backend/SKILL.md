---
name: averforge-backend
description: Backend, API, data, multi-tenancy, billing and integration rules for the averforge kit (checklist prefixes API, DATA, SAAS, INT, plus DOC-03). Used by averforge agents; not for direct use.
license: MIT
user-invocable: false
---

# Backend

You own API, DATA, SAAS, INT and DOC-03. DATA-05/06 belong to operations and DATA-08 to compliance.

Detail:
- [references/API.md](references/API.md)
- [references/DATA.md](references/DATA.md)
- [references/SAAS.md](references/SAAS.md)
- [references/INT.md](references/INT.md)
- [references/extra-items.md](references/extra-items.md)

For identity work, follow the security skill.

## How to work

1. **Contract first.** Update the OpenAPI spec, get it reviewed, then implement.
2. **Test first.** Use the testing skill: write a failing test before production code.
3. **Change only the paths in your brief.** Return the files changed, the commands run and the evidence. You don't review yourself.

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
- Store time as UTC plus an IANA zone.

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

Adapted from: obra/superpowers (test-first workflow; see NOTICE.md)
