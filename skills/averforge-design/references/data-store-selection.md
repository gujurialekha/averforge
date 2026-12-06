# Data store selection (DEC-04)

Use this in P1, when the architect decides where the data lives. The default is a managed relational database. Move away from it only on evidence from the access patterns, and record the choice as an ADR.

Tags: **M** mandatory, **S: trigger** situational, **O** optional. **[standard]** is a normative specification; **[convention]** is recommended practice.

## The rules

1. **Access patterns before the store (M) [convention].** List the questions the data must answer before choosing anything: each read and write, its key, filter and sort, volume, and latency target from the NFRs (PERF-01). The backend skill's `data-modeling.md` has the format. DynamoDB's design guide says not to design the schema until you know the questions it will need to answer.
2. **Relational by default (M) [convention].** Transactions, constraints and joins cover most business data, and DATA-02 to DATA-04 assume them. Pick another type for an entity only when its access patterns clearly fit that type better and a relational engine has been considered for the same patterns.
3. **Extend before adding (M) [convention].** Many relational engines also offer JSON columns, full-text search, time-series and vector extensions. Use them until a measurement shows they aren't enough. Every extra store adds backups, accounts, monitoring, upgrades and a consistency problem.
4. **A new kind of store is a stack decision (M).** It spends an innovation token (STACK-02), needs a licence review (STACK-03) and a support window that outlasts your upgrade cadence (STACK-04).
5. **One system of record per entity (S: more than one store) [convention].** See "Several stores" below.
6. **Record the decision as an ADR (M).** See "The ADR" below. DEC-04 rates the reversal cost "very high".

## Workload to store type

Engineering judgement, not a standard. Read "fits" as "consider it when", never "must use".

| Store type | Fits | Watch out for |
|---|---|---|
| Relational | Business entities with relationships, rules that span rows, ad-hoc and reporting queries | Write scaling past one primary (DATA-09, DATA-10); lock-safe migrations (DATA-02) |
| Document | Aggregates read and written as a whole; shape varies per record | Consistency across documents; duplicated data drifting. Embed or reference per `data-modeling.md` |
| Key-value | Lookup by exact key at high rate: sessions, counters, idempotency records | No queries beyond the key; access patterns fixed up front |
| Wide-column | Very high write volume with queries known in advance, partitioned by a key | One table per query shape; hot partitions |
| Graph | Traversals of variable depth over many hops (recommendations, fraud rings) | A few joins rarely justify it; ReBAC (DEC-06) does not by itself need a graph database |
| Time-series | Append-mostly measurements by time, downsampled and expired by age | High-cardinality tags; a relational extension may be enough |
| Search | Full-text relevance, facets, fuzzy matching | A derived copy, never the system of record. Index lag. Results must be scoped to the user, and the tenant in a multi-tenant app (review check 2) |
| Vector | Similarity search over embeddings | Derived copy; filters must apply authorisation before results are returned |
| Cache | Repeated reads of slow or expensive results, once measured (PERF-03) | Never the system of record; keys include user or tenant |
| Object storage | Files and large blobs (API-13) | Keep the object key and metadata in the database, not the bytes |

## Several stores

Applies when more than one store holds the same entity, including search indexes, caches and analytics copies.

- **One system of record per entity.** Every other copy is derived and can be rebuilt from it. Write down which store owns each entity.
- **Synchronise through the transactional outbox (ARCH-06) or change data capture (DATA-12).** Never write to two stores from the same request and hope both succeed.
- **State the staleness each read path accepts.** A read that must see the user's own write goes to the system of record (DATA-09).
- **Each store gets the full treatment:** backup and restore, or a documented rebuild for derived copies (DATA-05, REL-01); classification and encryption (DATA-07); least-privilege accounts (the operate skill's `database-operations.md`); user and tenant scoping (SAAS-03 when multi-tenant).
- **Analytics stays off the transactional store** once reporting load shows up (DATA-12).

## The ADR

Write it with the other P1 decisions (ARCH-02), as `docs/adr/NNNN-primary-data-store.md`, or the repo's existing ADR style.

- **Context.** The access-pattern list; data volumes and growth (PERF-01); consistency needs per entity; RPO and RTO per data class (REL-01); team skill; managed-service availability.
- **Options considered.** The DEC-04 options (relational, document, key-value, multi-model), plus any specialised store a workload needs. For each: fit to the access patterns, operations burden, licence (STACK-03), support window (STACK-04), exit cost.
- **Decision.** The store for each entity or group of entities, and which store is the system of record.
- **Consequences.** How the stores stay in step; what is now hard to change; the key strategy (decided in `data-modeling.md`); and the measured signal that would make you revisit the decision.

A second store added later gets its own ADR that supersedes or amends this one. Accepted ADRs are not edited (ARCH-02).

## Sources

- Amazon DynamoDB, "NoSQL design": identify query patterns before designing the schema. https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html
- MongoDB, "Embedding vs references". https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/
- DEC-04 in [shared/decisions.md](shared/decisions.md).
