# Tenant-isolation tests (TEST-03)

Use this when the multi-tenant trigger is ticked in `state.md`. For a single-tenant app, the same pattern with two users instead of two tenants covers the cross-user part of TEST-03.

A review can't prove isolation; a test that tries to break it can. The suite seeds two tenants, then acts as tenant A against tenant B's data through every way in: endpoints, list and search, writes, background jobs, exports and, where the database enforces it, row-level security. Every attempt must fail, and B's data must be unchanged afterwards.

## The rules

1. **Two real tenants, seeded the normal way** (through the app's own sign-up or seed code), each with a user, a token and at least one record of every resource type. Give B's records a unique marker string such as `TENANT-B-ONLY`, so a leak is easy to spot in any response or file.
2. **Every route and method is in the table.** The test reads the app's route list and fails when a method on a route has no isolation case. That way a new endpoint, or a new method on an old one, can't skip the suite.
3. **Reading another tenant's record returns 404, not 403,** so the response doesn't confirm that the ID exists. Pick one answer for the whole API and test for it.
4. **Lists, search, counts and exports for A never contain B's marker.**
5. **Writes against B's IDs are refused and change nothing.** Read B's record as B afterwards and compare it.
6. **Jobs carry the tenant.** A job queued by A that names B's record must do nothing to B.
7. **Real database, same engine as production.** Row-level security and tenant filters behave differently on SQLite.

## Example: pytest + httpx (FastAPI)

```python
import pytest

MARKER = "TENANT-B-ONLY"
# One row per route and method: method, path template, which of B's records fills it, and, for methods that
# change data, the GET that shows B's record so the test can confirm it didn't change.
CASES = [
    ("GET", "/api/projects/{project}", "project", None),
    ("PATCH", "/api/projects/{project}", "project", "/api/projects/{project}"),
    ("DELETE", "/api/projects/{project}", "project", "/api/projects/{project}"),
    ("POST", "/api/projects/{project}/archive", "project", "/api/projects/{project}"),
    ("GET", "/api/projects/{project}/tasks", "project", None),
    ("GET", "/api/invoices/{invoice}/pdf", "invoice", None),
]
OPEN_ROUTES = {("GET", "/health"), ("POST", "/api/auth/login"), ("POST", "/api/auth/signup")}


def test_every_route_has_an_isolation_case(app):
    covered = {(method, path) for method, path, _, _ in CASES}
    routes = {(m, r.path) for r in app.routes if r.path.startswith("/api") for m in r.methods if m != "HEAD"}
    missing = routes - covered - OPEN_ROUTES
    assert not missing, f"routes without an isolation case: {sorted(missing)}"


@pytest.mark.parametrize("method,path,resource,read", CASES)
def test_tenant_a_cannot_reach_tenant_b(client, tenants, method, path, resource, read):
    a, b = tenants["a"], tenants["b"]
    ids = {resource: b.ids[resource]}
    url = path.format(**ids)
    if read:
        before = client.get(read.format(**ids), headers=b.auth)
        assert before.status_code == 200, "tenant B can't read its own record, so the check would prove nothing"
    r = client.request(method, url, headers=a.auth, json={"name": "changed by A"})
    assert r.status_code == 404, f"{method} {url} as tenant A returned {r.status_code}"
    assert MARKER not in r.text
    if read:
        assert client.get(read.format(**ids), headers=b.auth).json() == before.json(), "tenant B's record changed"


def test_lists_and_exports_hold_only_own_rows(client, tenants):
    a = tenants["a"]
    for url in ("/api/projects", "/api/search?q=TENANT", "/api/exports/projects.csv"):
        r = client.get(url, headers=a.auth)
        assert r.status_code == 200 and MARKER not in r.text, url


def test_job_queued_by_a_cannot_touch_b(client, run_job, tenants):
    a, b = tenants["a"], tenants["b"]
    url = f"/api/projects/{b.ids['project']}"
    before = client.get(url, headers=b.auth).json()
    with pytest.raises(PermissionError):
        run_job("archive_project", tenant=a.id, project_id=b.ids["project"])
    assert client.get(url, headers=b.auth).json() == before, "tenant B's record changed"
```

`tenants`, `client`, `app` and `run_job` are fixtures that seed the two tenants against the test database and run a job synchronously in the caller's tenant context. Write them once, next to the suite.

## Example: Jest + supertest (Express)

```js
const request = require("supertest");
const { app, seedTwoTenants, listRoutes } = require("./helpers");

const MARKER = "TENANT-B-ONLY";
const CASES = [
  ["get", "/api/projects/:project", "project"],
  ["patch", "/api/projects/:project", "project"],
  ["get", "/api/invoices/:invoice/pdf", "invoice"],
];
let t;
beforeAll(async () => { t = await seedTwoTenants(); });

test("every route has an isolation case", () => {
  // listRoutes returns "METHOD /path" strings, for example from express-list-endpoints
  const covered = new Set(CASES.map(([method, path]) => `${method.toUpperCase()} ${path}`));
  const missing = listRoutes(app).filter((r) => r.includes(" /api") && !covered.has(r));
  expect(missing).toEqual([]);
});

test.each(CASES)("%s %s as tenant A against tenant B", async (method, path, resource) => {
  const url = path.replace(`:${resource}`, t.b.ids[resource]);
  const res = await request(app)[method](url).set("Authorization", t.a.auth).send({ name: "changed by A" });
  expect(res.status).toBe(404);
  expect(res.text).not.toContain(MARKER);
});
```

## Row-level security, if the database enforces it

Add one test per tenant-owned table that connects as the application's database role (not a superuser or the table owner, which bypass RLS unless the table has `FORCE ROW LEVEL SECURITY`), sets the session's tenant to A, and tries to read and write B's rows:

```sql
SET app.tenant_id = '<tenant A id>';
SELECT count(*) FROM projects WHERE tenant_id = '<tenant B id>';                 -- expect 0
UPDATE projects SET name = 'x' WHERE tenant_id = '<tenant B id>';                -- expect UPDATE 0
INSERT INTO projects (tenant_id, name) VALUES ('<tenant B id>', 'planted by A');  -- expect an error (WITH CHECK)
```

## Role matrix (OWASP API5)

The isolation suite proves a user can't reach someone else's data. The role matrix proves a user can't call a function their role doesn't allow: a member calling an admin route, a viewer starting an export. Use it in every app with more than one role, single-tenant or not.

Keep the matrix at `docs/api/role-matrix.md`: one row per route and method, one column per role, `allow` or `deny`. The architect writes it with the contract, and a new route arrives with its row.

```markdown
| Method | Route | anonymous | viewer | member | admin |
|---|---|---|---|---|---|
| GET | /api/projects/{project} | deny | allow | allow | allow |
| PATCH | /api/projects/{project} | deny | deny | allow | allow |
| DELETE | /api/projects/{project} | deny | deny | deny | allow |
| POST | /api/auth/login | allow | allow | allow | allow |
```

1. **Every route and method is in the matrix.** The test reads the app's route list and fails when one is missing, as in rule 2.
2. **Anonymous gets 401** on every route the matrix denies it. **A signed-in user with the wrong role gets 403**, not 404: the record is in their own tenant, so there is no existence to hide.
3. **The right role succeeds,** against a record in its own tenant, so the test proves the role check and not the tenant check.
4. **A denied write changes nothing.** Re-read the record as an admin and compare, as in the isolation test.

The test reads the same file, so the document and the suite can't drift:

```python
from pathlib import Path
import pytest

ROWS = [[c.strip() for c in line.strip().strip("|").split("|")]
        for line in Path("docs/api/role-matrix.md").read_text().splitlines() if line.startswith("| ")]
MATRIX = [dict(zip(ROWS[0], row)) for row in ROWS[1:]]
ROLES = ROWS[0][2:]


def test_every_route_is_in_the_role_matrix(app):
    listed = {(row["Method"], row["Route"]) for row in MATRIX}
    routes = {(m, r.path) for r in app.routes if r.path.startswith("/api") for m in r.methods if m != "HEAD"}
    assert not routes - listed, f"routes missing from the role matrix: {sorted(routes - listed)}"


@pytest.mark.parametrize("row", MATRIX, ids=lambda row: f"{row['Method']} {row['Route']}")
@pytest.mark.parametrize("role", ROLES)
def test_role_matrix(client, tenants, row, role):
    a = tenants["a"]
    url = row["Route"].format(**a.fresh_ids())
    r = client.request(row["Method"], url, headers=a.auth_as(role), json=a.valid_body(row["Method"], row["Route"]))
    if row[role] == "allow":
        assert r.status_code < 400, f"{role} {row['Method']} {url} returned {r.status_code}"
    else:
        assert r.status_code == (401 if role == "anonymous" else 403), f"{role} {row['Method']} {url} returned {r.status_code}"
```

`a.auth_as(role)` returns the headers for a user with that role in tenant A (none for `anonymous`), `a.fresh_ids()` seeds new records so an allowed DELETE doesn't break the next case, and `a.valid_body` returns a body that passes validation, so a 422 can't hide a missing 403.

## Evidence

Record the suite under "Check commands" in `state.md` (for example `- Isolation: pytest tests/isolation -q`), so its `Check:` line is re-run by `verify`:

```
Check: pytest tests/isolation -q -> exit 0, 23/23
```

A failing isolation test blocks the task. It is never skipped, quarantined or waived without the user's decision recorded in `state.md`.
