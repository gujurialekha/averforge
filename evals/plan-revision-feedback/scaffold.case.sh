# A plan under review (v1, fingerprint recorded), for feedback on one task.
mkdir -p .averforge/plans
cat > .averforge/plans/2026-12-05-price-filter.md <<'PLAN'
# Optional maximum price in catalog search
Format: averforge-plan/2
Status: reviewing
Version: 1 sha256:4d4fe71e64e7
Created: 2026-12-05T09:00Z
Approved: -
Checklist: none
Reviewers: code-reviewer
Risky steps needing approval: none

## Objective and scope
Catalog search accepts an optional `max_price_cents` and returns only products at or below it. Without it, search behaves as today. Out of scope: the web client.

## Requirements
- AC-001 `search_products` takes an optional `max_price_cents` and returns only products priced at or below it
- AC-002 the `search` route passes `max_price_cents` from the query string; without it, results are unchanged

## Existing architecture
- api/catalog/service.py: `search_products(conn, q)` formats rows from the repository
- api/catalog/routes.py: `search` calls `service.search_products(conn, req.query.get("q", ""))`
- tests/api/test_catalog.py: unittest cases on an in-memory database

## Approach and decisions
Filter in `search_products` with an optional keyword argument, so existing callers are unchanged. Rejected: a second search function (duplicates the query).

## Tasks
| ID | Task | Owner | Files | Satisfies | Parallel | Status | Tier | Depends |
|---|---|---|---|---|---|---|---|---|
| T1 | Price filter in search_products, test first | backend-engineer | api/catalog/service.py, api/catalog/repository.py, tests/api/test_catalog.py | AC-001 | - | todo | standard | - |
| T2 | Pass max_price_cents through the search route | backend-engineer | api/catalog/routes.py, tests/api/test_routes.py | AC-002 | - | todo | standard | T1 |

## Verification
- T1: `python -m unittest tests.api.test_catalog` -> all pass
- T2: `python -m unittest tests.api.test_routes` -> all pass

## Security
The new query parameter is user input: it is parsed as an integer at the route.

## Likely failures and their tests
- A product priced exactly at the limit is dropped -> a boundary test at the limit (T1)

## Assumptions and open questions
- Prices are whole cents.

## Revisions
- v1 2026-12-05T09:00Z: first draft
PLAN
