# Review rubric

Reviewers use this to judge a change. They work only from the brief, the diff or file list, and the evidence in `.averforge/evidence/`. They are never given the builder's reasoning.

## Verdicts
- **pass**: every item below holds, or doesn't apply to this change.
- **pass with notes**: no blocking issue. Minor findings are listed.
- **fail**: at least one blocking issue. Each one is listed with file:line, the problem and the fix.

A claim with no evidence counts as not done. "Tests pass" with no test output in the evidence folder is a fail.

Function-level rules, and which of them block: [function-design.md](function-design.md).

## Blocking checks
1. **Scope.** The change does what the brief asked, and nothing it didn't ask for. Every changed line traces to the brief: no reformatting, renaming or "improvements" to neighbouring code, and the existing style is matched. Unrelated dead code is reported, not deleted. Protected annotations (`averforge-allow`, `averforge-debt`, linter pragmas, licence headers, shebangs) removed or reworded without the brief naming them are a fail. Inline comments explain why, not what; commented-out code or narration comments are a fail. Public or exported functions document their contract where the types can't express it (a missing contract is a note). An LLD the task didn't need (Lite tier, or no new module, public interface, state machine or schema change) is scope creep. **Callers:** when the diff changes a public signature, its meaning, a schema, a route or a contract, grep the repository for its callers and dependents (the codemap says where to look). A caller the change breaks and the diff leaves alone is a fail.
2. **Isolation.** Every new query, job, export, cache key and search index is scoped to the owning user or account, and to the tenant in a multi-tenant app. Isolation tests cover new endpoints (TEST-03).
3. **Authorisation.** It is checked in the data-access path, deny by default (IAM-09). New admin or support paths are audited (IAM-11, SAAS-13).
4. **Input and errors.** Input is validated at the trust boundary (API-03). Errors use problem details and leak no internals (API-04). The code fails closed (SEC-08). No error is swallowed: no empty catch, no catch-all except at a process, request or job boundary that logs and fails closed, and a wrapped or mapped error keeps its cause.
5. **Retries and side effects.** Retried operations are idempotent and outbound calls have timeouts (API-05, API-09). Webhook handlers verify signatures and dedupe (INT-03). There is no hidden mutable global or shared state. Every resource (file, connection, lock, handle) is released on every path. Every promise or task is awaited, or detached deliberately with its errors handled.
6. **Data changes.** Migrations follow expand/contract and the deploy can be rolled back (DATA-02, DEP-04). When there is an LLD, the schema change matches its schema section. Also blocking:
    - a new foreign key with no delete policy stated, or a cascade that can cross tenants in a multi-tenant app;
    - a new query path with no index and no stated reason it needs none (PERF-02), or a foreign-key column left unindexed where the engine doesn't index it;
    - DDL on a table with live traffic that isn't lock-safe: no lock-wait or statement timeout, an index built offline (for example PostgreSQL `CREATE INDEX` without `CONCURRENTLY`), or a backfill inside the deploy (DATA-02);
    - a new read-then-write path that doesn't name its isolation level or pattern (atomic statement, version check, row lock), doesn't retry the whole transaction where serialisation failures or deadlocks can occur, or makes a network call inside a transaction.
7. **Secrets and data.** No secret is in code, config, logs or test fixtures (SEC-03, OBS-02). No real personal data is in tests (TEST-10).
8. **Tests.** New behaviour has tests that fail without the change, and the evidence shows them passing: the summary's `Red:` line names the failing test, and `Green:` shows it passing. For `Red: n/a (<why>)`, judge the reason. Blocking: a tautological test (its expected value is computed by the code under test) or one that asserts on implementation details, such as private calls or call order, instead of behaviour. Every edge case the plan or brief names (empty, one, many, boundary, invalid and so on) has a test. Blocking: the diff deletes, skips (`skip`, `xit`, `@pytest.mark.skip`, `t.Skip`), or loosens (weaker assertions, wider tolerances, longer timeouts to hide a failure) an existing test, unless the brief explicitly allows it. A new test that doesn't name the criterion it proves (`AC-001`) is a note.
9. **Supply chain.** New dependencies are needed, maintained, licence-compatible and pinned (STACK-03, CICD-08). The plan names the reason, the smaller option it rejected and, for frontend code, the bundle size. A package for what a few lines, the standard library or a native feature does is a fail.
10. **Simplicity.** No speculative features, options or configuration, no abstraction with only one use, and no handling for cases that can't happen. Code clearly several times longer than the task needs is a fail; name the simpler version in the fix. Don't raise findings that only ask for more abstraction: duplication is fine until the third real use. But a new function, component or module that duplicates one already in the codebase is a fail; name the existing one in the fix. So are placeholder or reserved files the task didn't need, and a boolean parameter that switches behaviour; name the two functions or the named option in the fix. A dependency passed in as a parameter (clock, I/O, randomness) is a testing seam, not a single-use abstraction. Also blocking: bypassing the project's foundation (an environment read outside the config module, an ad-hoc logger or error format, an import of another module's internals instead of its public entry point). A simplification that removes input validation, error handling, a security check or accessibility is a fail. A deliberate shortcut with a known ceiling is fine when marked `averforge-debt: <limit>; upgrade when <trigger>`; one without a trigger is a fail.

11. **Design and accessibility (new screens and visual changes only).** The `design-reviewer` owns this check and applies the [design scorecard](design-scorecard.md): its gates block, including serious accessibility failures (a serious or critical axe violation, an unnamed control, no visible focus, a keyboard trap, contrast below WCAG 2.2 AA). The code reviewer skips check 11 when the brief says the design reviewer runs; otherwise it applies the scorecard's gates itself. If you can't open images, say "design not verified" as an open item; don't pass it.

12. **API contract and HTTP semantics (only when the diff touches the API contract or adds or changes routes).** It is a fail when:
    - an endpoint changes without the matching change to the OpenAPI contract, or the contract change wasn't reviewed (API-01);
    - a method breaks its semantics: a GET, HEAD or QUERY that changes state, or an unsafe operation that clients retry without an idempotency key (API-05);
    - a status code is wrong or lacks its required header: 201 without `Location`, 401 without `WWW-Authenticate`, 405 without `Allow`, 429 without `Retry-After`, 200 with an error body, or 403 where the record belongs to another user or tenant (404, TEST-03);
    - an update to a record that several people edit has no ETag and `If-Match` check returning 412, or compares and writes in separate statements;
    - an authenticated or personal response lacks `Cache-Control: no-store`;
    - errors aren't problem details, or validation errors don't list each field with a `pointer` (API-04);
    - the change breaks the API's recorded conventions: field case, collection shape, RFC 3339 timestamps, allowlisted filters and sort;
    - a new route or method has no row in `docs/api/role-matrix.md`, or no role-matrix and isolation test;
    - a breaking change has no version bump and Deprecation and Sunset plan (API-08), unless the user's waiver is recorded in `state.md`.

    Name the rule in the fix: [http-semantics.md](shared/http-semantics.md) or [api-conventions.md](shared/api-conventions.md), or [api-security.md](shared/api-security.md) for OWASP findings. Finding tag: `api contract`.

## Non-blocking checks
- Telemetry: spans, structured logs and metrics with bounded labels (OBS-01, OBS-07).
- Accessibility improvements beyond the scorecard's gates (FE-03).
- Docs updated: API spec, runbook, ADR (DOC).
- Domain language: a new synonym for a `docs/domain/glossary.md` term in a public name, message or document; a business rule the change enforces with no `BR-` row or no test.
- Simpler alternatives: code that could be deleted, or a standard-library or native platform feature (an HTML input type, CSS, a database constraint) that replaces custom code or a dependency.
- Function design notes: names, decomposition, and a complexity note when input size is unbounded ([function-design.md](function-design.md)).

## Output format
```
Verdict: pass | pass with notes | fail
Blocking:
- <file:line> <problem> -> <fix> (if ignored: <what goes wrong>)
Notes:
- ...
Finding tags: <names of the checks above that you raised, lower case, e.g. scope, simplicity, tests; or none>
Checklist IDs satisfied (with evidence): <ID> <evidence path>
```

