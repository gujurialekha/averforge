# Database operations: indexes, queries, signals and accounts

Use this when you add a query path, tune a slow query, set up database monitoring or create database accounts. The backend engineer creates indexes with each feature; the SRE reviews queries and signals in operation (PERF-02). PostgreSQL and MySQL appear as labelled examples; every rule has an equivalent in other engines.

Tags: **M** mandatory, **S: trigger** situational, **O** optional. **[standard]** is a normative specification; **[convention]** is recommended practice.

## 1. Index design (M) [convention]

- **Every query path has an index, or a stated reason it doesn't** (a small table, a rare admin report). Work from the access-pattern list in the backend skill's `data-modeling.md`.
- **Composite column order: equality columns first, then the range or sort column.** PostgreSQL's multicolumn-index rule: equality constraints on leading columns, plus an inequality on the first column without one, limit the part of the index scanned.
- **Multi-tenant (S: multi-tenant, tenant-scoped queries):** `tenant_id` leads indexes that serve tenant-scoped queries (PERF-02). A single-tenant app doesn't need it.
- **Foreign-key columns are indexed** where the engine doesn't do it for you (PostgreSQL doesn't; MySQL InnoDB does).
- **Partial indexes** for a hot subset (`WHERE status = 'open'`), and partial unique indexes for rules over live rows only. **Covering indexes** (PostgreSQL `INCLUDE`) allow index-only scans but make the index bigger. Use both where the engine supports them.
- **Every index costs writes and storage.** No index without a query that needs it.
- **Review unused and duplicate indexes** each quarter, or before a major release. PostgreSQL example: `idx_scan` and `last_idx_scan` in `pg_stat_user_indexes`. Statistics are per server, so check the replicas too before dropping an index. An index whose columns are a leading prefix of another is usually a duplicate.

### Lock-safe index builds (M on tables with live traffic)

A standard PostgreSQL `CREATE INDEX` locks out writes until it finishes. `CREATE INDEX CONCURRENTLY` doesn't, but:
- it takes longer and cannot run inside a transaction block, so turn off the migration tool's per-migration transaction for that step;
- if it fails it leaves an `INVALID` index that is ignored by queries but still slows writes. Drop it and build again.

Other engines have their own online index builds; use them, and keep the DDL lock and statement bounds from DATA-02.

## 2. Query-tuning workflow (M for a slow query path) [convention]

1. **Find.** Rank statements by total time, not only mean time, from the slow-query sources in section 3.
2. **Reproduce** on production-like volume and data distribution (TEST-07 data, never raw production PII, TEST-10). Plans on 1,000 rows tell you nothing about 100 million.
3. **Read the plan.** PostgreSQL: `EXPLAIN (ANALYZE, BUFFERS)`. `ANALYZE` actually executes the statement, so wrap writes in `BEGIN; ... ROLLBACK;` and don't run it against the production primary.
4. **Look for:** full scans of large tables; estimated rows far from actual rows (stale statistics: refresh them); sorts or hashes spilling to disk; nested loops over many rows; the same query repeated per row from the app (N+1, PERF-02).
5. **Change one thing:** rewrite the query, add or change an index, or denormalise under the measured-read-path rule in `data-modeling.md`.
6. **Re-measure** and save the before and after plans in the task's evidence folder.

## 3. Database signals (M) [convention]

Put these on the per-resource dashboard (OBS-06) and alert with a runbook (OBS-05).

| Signal | PostgreSQL example | MySQL example | Alert on |
|---|---|---|---|
| Slow queries | `pg_stat_statements` (needs `shared_preload_libraries`); `log_min_duration_statement` (off by default) | Slow query log (off by default) | New entries in the top list; p95 over budget |
| Lock waits and deadlocks | `pg_stat_activity` rows with `wait_event_type = 'Lock'`; `log_lock_waits` | InnoDB lock-wait and deadlock counters | Waits above a threshold; any deadlock spike |
| Long transactions | `pg_stat_activity.xact_start` | `information_schema.innodb_trx` | Open longer than the longest expected job |
| Connections | Active versus `max_connections`; pool wait time | Threads connected versus `max_connections` | Sustained high use; pool waits (DATA-04) |
| Replication lag | `pg_stat_replication.replay_lag` | Replica lag | Lag above what read-your-writes routing allows (DATA-09) |
| Storage growth | Table and index sizes; free disk | Same | Growth ahead of the capacity model (PERF-01) |
| Engine maintenance | Autovacuum activity, dead rows, transaction ID age | Purge lag | Trend in the wrong direction |

Slow-query logs can contain literal values, including personal data. Treat them like other logs (OBS-02).

## 4. Least-privilege database accounts (M) [convention]

From the OWASP Database Security Cheat Sheet:
- **One account per service and per environment.** Staging credentials never work in production.
- **The application account is neither owner nor administrator.** It gets only the data rights it uses (for example SELECT, INSERT, UPDATE, DELETE on its own schema), and no DDL.
- **A separate migration account** owns the schema and is used only by the migration step in the pipeline.
- **No root, sa or SYS for applications.** Human access goes through audited break-glass (IAM-12).
- **Read-only accounts** for reporting and support, limited to the data they need.
- **Credentials** live in the secrets manager and are rotated (SEC-03); prefer short-lived credentials where the platform offers them (IAM-13).
- **Multi-tenant (S: multi-tenant):** the app role is not the table owner, so row-level security applies to it (SAAS-03).

PostgreSQL example:

```sql
CREATE ROLE app_migrator LOGIN;   -- owns schema app; used only by the migration step
CREATE ROLE app_runtime LOGIN;    -- the service; no DDL, not the owner
GRANT USAGE ON SCHEMA app TO app_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE app_migrator IN SCHEMA app
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE app_migrator IN SCHEMA app
  GRANT USAGE ON SEQUENCES TO app_runtime;
```

## Sources

- PostgreSQL: CREATE INDEX https://www.postgresql.org/docs/current/sql-createindex.html; multicolumn indexes https://www.postgresql.org/docs/current/indexes-multicolumn.html; EXPLAIN https://www.postgresql.org/docs/current/sql-explain.html; statistics views https://www.postgresql.org/docs/current/monitoring-stats.html; pg_stat_statements https://www.postgresql.org/docs/current/pgstatstatements.html; logging https://www.postgresql.org/docs/current/runtime-config-logging.html
- MySQL 8.4: slow query log https://dev.mysql.com/doc/refman/8.4/en/slow-query-log.html; foreign keys https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html
- OWASP Database Security Cheat Sheet https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html
