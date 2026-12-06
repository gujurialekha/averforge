# Data modelling

Use this when you design or change a schema. The architect writes the access-pattern list and the logical model; the backend engineer turns them into the physical schema. The store itself is chosen first (the design skill's `data-store-selection.md`).

Tags: **M** mandatory, **S: trigger** situational, **O** optional. **[standard]** is a normative specification; **[convention]** is recommended practice. Engine details are labelled examples.

## 1. Access patterns first (M) [convention]

Don't design tables until you know the questions they must answer (DynamoDB's design guide says the same). Keep the list next to the ERD and update it with each feature:

| # | Who | Reads or writes | By (key, filter) | Sort, page | Volume, latency target |
|---|---|---|---|---|---|
| AP-1 | member | list own invoices | user_id, status | created_at desc, cursor | 50/s, p95 100 ms |

Every row needs an index or a stated reason it doesn't (the operate skill's `database-operations.md`).

## 2. Normalise, then denormalise on measurement (M) [convention]

- Normalise to third normal form by default: each fact is stored once.
- Denormalise only for a read path that a measurement shows is too slow (EXPLAIN plan or latency against the target). Record in the migration or an ADR: the copied data, the read path it serves, and the update path that keeps it in step (same transaction, trigger or outbox, ARCH-06).
- Prefer deriving values at read time. Store a total only when you can keep it correct inside the same transaction.

## 3. Document stores: embed or reference (S: document store) [convention]

Following MongoDB's guidance:
- **Embed** data that is read and updated together with its parent and stays bounded in size.
- **Reference** data that grows without limit, is shared by many parents, or is read and changed on its own.

In key-value and wide-column stores the partition and sort keys are the access patterns. Choose keys that spread load evenly.

## 4. Names, nullability and types (M) [convention]

- One naming convention for the whole schema, written down (for example snake_case, singular or plural, chosen once). Foreign-key columns are `<entity>_id`. No reserved words; no new abbreviations.
- Columns are NOT NULL by default. Allow NULL only when "unknown" or "not applicable" is a real state, and say which one it means. Booleans are never nullable.
- Money: integer minor units or a decimal type, never floating point.
- A fixed set of values gets a CHECK constraint or a lookup table. Use a lookup table when the values change often or carry their own data.
- JSON columns only for parts that are genuinely schemaless. Never for fields you filter, join, sort or constrain on.
- Integrity lives in the database: FK, unique, CHECK and NOT NULL (DATA-03). Unique constraints are tenant-scoped in a multi-tenant app.

## 5. Foreign keys: delete policy and indexes (M)

- Choose the delete policy per relationship and write it in the migration [convention]:
  - **RESTRICT or NO ACTION** by default: a parent with children can't be deleted by accident;
  - **CASCADE** only for children owned by the parent, whose lifetime ends with it (an order's lines);
  - **SET NULL** only when the column is nullable and "no parent" is a valid state.
- Never let a cascade cross a tenant (S: multi-tenant). Include `tenant_id` in the foreign key so a child can't point at another tenant's parent.
- Index foreign-key columns [convention]. PostgreSQL doesn't create that index, and deleting or updating a parent row then scans the child table. MySQL InnoDB requires an index on the foreign-key columns and creates one if missing.

## 6. Key strategy (M: decided in an ADR)

Record the choice in an ADR (ARCH-02). Options:
- **bigint identity:** compact and fast; fine when one database generates all keys.
- **UUIDv7:** generated anywhere, time-ordered. RFC 9562 says implementations SHOULD use v7 instead of v1 or v6, and notes v4's poor database-index locality [standard]. PostgreSQL 18 ships `uuidv7()`.
- **Natural keys:** only when the value is truly immutable and never personal data [convention].
- **NoSQL:** partition key chosen for the access patterns and an even spread (section 3).

Whatever you choose: IDs are not secrets. RFC 9562 says UUIDs "MUST NOT be used as security capabilities". Authorise every access (IAM-09). In a multi-tenant app every tenant-owned table carries `tenant_id` (DATA-01).

## 7. Time (M)

- **Past instants** (created_at, paid_at): a UTC timestamp. PostgreSQL `timestamptz` is stored internally as UTC, and the zone the value was written in is not kept.
- **Future local times** (an appointment at 09:00 in Paris, a renewal at local midnight): store the local date-time plus the IANA zone name, and resolve to an instant when it is used. Zone rules change by government decision (IANA tz), so an instant computed today can be wrong by then.
- **Dates without a time** (birthdays, due dates): a date type, no zone.
- **On the wire:** RFC 3339 timestamps. When the zone must travel too, RFC 9557 adds a suffix, for example `1996-12-19T16:39:57-08:00[America/Los_Angeles]` [standard].

## 8. Deletion (S: undo or recovery is a requirement) [convention]

Soft delete only where users or support need undo or recovery, always followed by a scheduled hard purge under the retention schedule (DATA-08). It complicates unique constraints (a partial unique index over live rows helps where the engine supports it) and erasure (PRIV-03). This is engineering judgement; no standards body rules on it.

## 9. Change history (S: regulated data or B2B audit requirements) [convention]

When someone must answer "who changed this record, when, and from what":
- use history or temporal tables, or change data capture, recording actor, time, operation and the before and after values;
- keep it separate from the security audit log (OBS-04) and the customer-visible tenant audit log (SAAS-11);
- give it a retention period (DATA-08). Personal data in history is still subject to erasure (PRIV-03).

## Exit

- Access-pattern list and logical model, with the ERD (ownership and classification, DATA-07).
- Key-strategy ADR.
- Migrations that state each delete policy and add each foreign-key index.

## Sources

- RFC 9562 (UUIDs) §2.1, §5.6, §5.7, Security Considerations. https://www.rfc-editor.org/rfc/rfc9562.html
- RFC 9557 (date and time with additional information). https://www.rfc-editor.org/rfc/rfc9557.html
- PostgreSQL: constraints §5.5.5 https://www.postgresql.org/docs/current/ddl-constraints.html; date/time types https://www.postgresql.org/docs/current/datatype-datetime.html
- MySQL 8.4, foreign keys. https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html
- IANA time zone database. https://www.iana.org/time-zones
- DynamoDB NoSQL design. https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html
- MongoDB embedding vs references. https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/
