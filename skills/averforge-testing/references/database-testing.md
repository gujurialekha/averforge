# Database tests

Use this whenever a task adds or changes a migration, a constraint or a concurrent write path. Expand/contract (DATA-02) and rollback safety (DEP-04) are claims until a test proves them. All of these run on the same engine and version as production (TEST-02); SQLite or an in-memory fake proves nothing about PostgreSQL or MySQL.

Tags: **M** mandatory, **S: trigger** situational, **O** optional.

## The rules

1. **Migrations apply from empty in CI (M).** Every pull request that touches migrations creates an empty database, applies every migration from the first, then runs the test suite on the result. This catches a migration that only works on someone's laptop. If the project writes down-migrations, also apply up, down, up.
2. **Migrations apply to a production-like copy (M).** Before launch, use synthetic data at projected scale; after launch, an anonymised snapshot (TEST-07, never raw production PII, TEST-10). Time each step, and fail when a step exceeds its budget or hits the lock or statement timeout (DATA-02). A migration that takes 50 ms on 1,000 rows can lock production for 20 minutes on 100 million.
3. **The old code runs against the new schema (M for every expand step).** Apply the expand migration, then run the previous release's tests (or its smoke suite) against it. If they fail, the deploy can't be rolled back (DEP-04). Run the contract step only after no deployed version reads the old shape.
4. **Every constraint has a test (M).** Write a violating row directly in SQL, bypassing the application's validation, and expect the database to refuse it: NOT NULL, UNIQUE, CHECK and each foreign key. Test each delete policy: RESTRICT refuses to delete a parent that has children; CASCADE removes only the owned children. In a multi-tenant app, the same unique value in two tenants is accepted, and a foreign key can't point at another tenant's row.
5. **Concurrent writes have a test (S: a record two clients can edit).** Two clients read the same version and both write; the second must be rejected, or receive `412` over HTTP. See the backend skill's `transactions-and-concurrency.md`.
6. **A schema-drift check runs as a project command (M once a shared environment exists).** It compares the schema produced by the migrations with the live schema of staging (and production, read-only). Drift means someone changed the database by hand, or a migration was skipped; either way the next migration is untested.
7. **Row-level security has its own test (S: multi-tenant).** Connect as the application's database role and try to read and write another tenant's rows: [tenant-isolation.md](tenant-isolation.md).

## Example: constraint and delete-policy tests (pytest, PostgreSQL)

```python
import pytest
from psycopg import errors

def test_email_unique_per_tenant(db, tenants):
    a, b = tenants["a"].id, tenants["b"].id
    db.execute("INSERT INTO users (tenant_id, email) VALUES (%s, 'x@example.com')", (a,))
    db.execute("INSERT INTO users (tenant_id, email) VALUES (%s, 'x@example.com')", (b,))  # other tenant: fine
    with pytest.raises(errors.UniqueViolation):
        db.execute("INSERT INTO users (tenant_id, email) VALUES (%s, 'x@example.com')", (a,))

def test_invoice_amount_cannot_be_negative(db, invoice):
    with pytest.raises(errors.CheckViolation):
        db.execute("UPDATE invoices SET amount_minor = -1 WHERE id = %s", (invoice.id,))

def test_customer_with_invoices_cannot_be_deleted(db, invoice):  # ON DELETE RESTRICT
    with pytest.raises(errors.ForeignKeyViolation):
        db.execute("DELETE FROM customers WHERE id = %s", (invoice.customer_id,))

def test_deleting_an_order_removes_its_lines(db, order_with_lines):  # ON DELETE CASCADE
    db.execute("DELETE FROM orders WHERE id = %s", (order_with_lines.id,))
    assert db.execute("SELECT count(*) FROM order_lines WHERE order_id = %s",
                      (order_with_lines.id,)).fetchone()[0] == 0
```

`db` is a connection to a database built by rule 1, inside a transaction rolled back after each test. Drop the tenant parts for a single-tenant app.

## Example: schema-drift check (PostgreSQL)

```sh
#!/bin/sh
# Usage: schema-drift.sh <url of a scratch database> <url of the live database, read-only account>
set -eu
scratch_url="$1"; live_url="$2"
migrate --database "$scratch_url" up        # your migration tool's command
dump() { pg_dump --schema-only --no-owner --no-privileges "$1" | grep -v '^--' | grep -v '^SET ' | sed '/^$/d'; }
dump "$scratch_url" > expected.sql
dump "$live_url" > live.sql
diff -u expected.sql live.sql && echo "no drift"
```

Also compare the migration tool's history table in the live database with the migration files: a file that was never applied, or an applied migration with no file, is drift too. Declarative migration tools often ship a diff command; use it if you have one.

## Evidence

Record the commands under "Check commands" in `state.md`, so `verify` re-runs them. For example:

```
- Tests: pytest -q
- Migration check: ./scripts/migrate-from-empty.sh && pytest tests/db -q
- Schema drift check: ./scripts/schema-drift.sh "$SCRATCH_DB_URL" "$STAGING_DB_URL_READONLY"
```

and the results in the task's evidence, each command written exactly as in `state.md`, with the gates they back (formats.md):

```
Check: ./scripts/migrate-from-empty.sh && pytest tests/db -q -> exit 0, 18/18
Check: ./scripts/schema-drift.sh "$SCRATCH_DB_URL" "$STAGING_DB_URL_READONLY" -> exit 0
Gate: migration-safety -> pass
Gate: schema-drift -> pass
```

Set `Migrations:` in `state.md`: a task that changes that folder without these two gates fails the evidence gate at Standard and Enterprise.

Save the timings from rule 2 and the old-code run from rule 3 in the evidence folder too. A migration with none of this evidence is not done.
