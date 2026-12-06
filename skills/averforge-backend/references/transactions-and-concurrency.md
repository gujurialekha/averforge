# Transactions and concurrency

Use this whenever code reads data and then writes based on what it read, or two requests can change the same record. Lost updates and wrong isolation assumptions corrupt data silently: no error, no alert, just wrong numbers.

Tags: **M** mandatory, **S: trigger** situational, **O** optional. **[standard]** is a normative specification; **[convention]** is recommended practice. Engine details are labelled examples.

## 1. Name the isolation level (M) [convention]

Never rely on the default: it differs by engine, so the same code behaves differently when the engine or its configuration changes.

| Engine | Default isolation level |
|---|---|
| PostgreSQL | Read Committed |
| MySQL InnoDB | Repeatable Read |
| SQL Server | Read Committed (with read committed snapshot isolation on by default in Azure SQL Database) |
| SQLite | Serializable |

For each transaction that reads then writes, write the level in the code (or the data-access layer's default) and the reason in the design. At Read Committed, and at Repeatable Read in MySQL, a value read in one statement and written back in another can lose a concurrent update. Pick one of these patterns:

| Pattern | Use when | Example |
|---|---|---|
| Single atomic statement | The change fits one statement | `UPDATE stock SET qty = qty - 1 WHERE id = $1 AND qty >= 1`, then check rows affected |
| Optimistic version check | Users edit a record over seconds or minutes | Section 3 |
| Row lock | A short, known hot row | Section 4 |
| Serializable | Rules that span many rows (no double booking across a range) | Section 2 for the retries it needs |

## 2. Retry the whole transaction (M where serialisation failures or deadlocks can happen) [convention]

- PostgreSQL rolls back with SQLSTATE `40001` (serialization failure) and `40P01` (deadlock detected) and does not retry for you. MySQL's guidance is to be "always prepared to re-issue a transaction" rolled back by a deadlock.
- Retry from the beginning: open a new transaction, re-read the data, re-decide. Re-running only the failed statement is wrong.
- Bound the attempts and add jittered backoff. Give up with an error the caller can see.
- Nothing outside the database may happen inside the retried block (section 5), or it happens twice.
- Lock rows in a consistent order across code paths to make deadlocks rare (MySQL InnoDB deadlock guidance).

```python
RETRYABLE = {"40001", "40P01"}  # PostgreSQL: serialization_failure, deadlock_detected

def in_transaction(work, isolation="serializable", attempts=5):
    for attempt in range(attempts):
        try:
            with db.transaction(isolation=isolation):  # your driver's equivalent
                return work()  # re-reads everything it needs
        except db.Error as e:
            if e.sqlstate not in RETRYABLE or attempt == attempts - 1:
                raise
            time.sleep(random.uniform(0, 0.05 * 2 ** attempt))
```

## 3. Optimistic locking for concurrent edits (S: the same record can be edited by two clients; most multi-user apps) [convention]

Add a version to the row and make every update conditional on it:

```sql
UPDATE document SET body = $1, version = version + 1
WHERE id = $2 AND version = $3;   -- $3 is the version the client read
-- 0 rows affected: someone else changed it first (or it no longer exists)
```

- Zero rows affected is a conflict. Re-read to tell "changed" from "gone", and never overwrite silently.
- Engine equivalents: SQL Server `rowversion`; DynamoDB conditional writes on a version attribute. DynamoDB's optimistic locking is not reliable on global tables, which resolve concurrent writes as last writer wins.
- **Over HTTP:** expose the version as the resource's `ETag`. The client sends it back in `If-Match`; a mismatch returns `412 Precondition Failed`. The HTTP side (conditional requests, status codes, ETag rules) is in [http-semantics.md](http-semantics.md#lost-updates-etag-and-if-match).
- Prove it with a test: two clients read the same version, both write, the second is rejected (the testing skill's `database-testing.md`).

## 4. Pessimistic locks only for short, known hot rows (S) [convention]

- Lock the rows you will change (for example `SELECT ... FOR UPDATE`), change them, commit. Keep the window to milliseconds.
- Bound lock waits so a stuck lock fails fast instead of queueing every request (PostgreSQL `lock_timeout`; DATA-02 already does this for DDL).
- Work queues in a table can claim rows with `FOR UPDATE SKIP LOCKED` where the engine supports it.
- Never hold a lock while waiting for a user.

## 5. Short transactions, no network calls inside (M) [convention]

- A transaction holds locks and, in PostgreSQL, holds back vacuum for its whole life. Do slow work before `BEGIN` or after `COMMIT`.
- **No network calls inside a transaction:** no HTTP, payment, e-mail or queue publish. The call can't be rolled back, and if it hangs your locks are held. Publish through the transactional outbox (ARCH-06); give retried API calls an idempotency key (API-05).
- Never keep a transaction open across a user's think time or between HTTP requests. Use optimistic locking (section 3) instead.
- Bound statement time (DATA-02) so a runaway query releases its locks.
- Under transaction-level pooling, keep no session state; in a multi-tenant app, scope tenant context to the transaction (DATA-04, SAAS-02).

## 6. Replicas and read-your-writes (S: read replicas) [convention]

Replicas lag. A read that must see the caller's own write goes to the primary, or waits for the replica to catch up (DATA-09). Never decide a write based on a replica read.

## Review

The code reviewer checks that each new read-then-write path names its isolation level or pattern, retries whole transactions where needed, and makes no network call inside a transaction.

## Sources

- PostgreSQL: transaction isolation https://www.postgresql.org/docs/current/transaction-iso.html; serialization failure handling https://www.postgresql.org/docs/current/mvcc-serialization-failure-handling.html
- MySQL 8.4: InnoDB isolation levels https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html; deadlock handling https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html
- SQL Server SET TRANSACTION ISOLATION LEVEL https://learn.microsoft.com/en-us/sql/t-sql/statements/set-transaction-isolation-level-transact-sql; rowversion https://learn.microsoft.com/en-us/sql/t-sql/data-types/rowversion-transact-sql
- SQLite isolation https://www.sqlite.org/isolation.html
- DynamoDB optimistic locking https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBMapper.OptimisticLocking.html
