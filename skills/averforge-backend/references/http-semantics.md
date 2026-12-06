# HTTP semantics for APIs

Use this when you write or change an HTTP API contract or its handlers. It adds the HTTP rules under API-01 to API-13 and doesn't repeat them. **[standard]** marks a normative RFC requirement; **[convention]** marks recommended practice. Sources are listed at the end.

## Methods

| Method | Safe | Idempotent | Use for |
|---|---|---|---|
| GET, HEAD | yes | yes | Reads. Never change state, not even a counter |
| QUERY | yes | yes | A read whose query is too large or too sensitive for the URL (RFC 10008). Use it only if the framework, proxies and contract support it (OpenAPI 3.2 `query`); otherwise POST to a search resource |
| PUT | no | yes | Replace the whole resource at a known URL |
| DELETE | no | yes | Remove. A repeat returns 404 or 204: pick one per API |
| POST | no | no | Create in a collection, or run an action. Takes an Idempotency-Key when clients retry it (API-05) |
| PATCH | no | no | Partial update with JSON Merge Patch (RFC 7396) or JSON Patch (RFC 6902). Name the format in the contract |

- Safe and idempotent mean what RFC 9110 §9.2.1 and §9.2.2 say [standard]. Clients, proxies and retry layers rely on them, so a GET that writes is a bug.
- Retry layers retry only idempotent methods, or POST with an Idempotency-Key (API-09).
- PATCH is neither safe nor idempotent (RFC 5789 §2) [standard]. Guard it with If-Match (below).

## Status codes

Use the narrowest code that is true. "Must send" is [standard] (RFC 9110 unless noted); the choices are [convention].

| Situation | Code | Must send / notes |
|---|---|---|
| Created | 201 (§15.3.2) | `Location` of the new resource. Body: the resource |
| Accepted for async work | 202 (§15.3.3) | A link to the status resource (`API.md` practice) |
| Done, nothing to return | 204 (§15.3.5) | No body |
| Conditional GET, unchanged | 304 (§15.4.5) | No body |
| Unparseable body or bad syntax | 400 (§15.5.1) | Problem details |
| Well-formed but invalid | 422 (§15.5.21) | Field errors (see `api-conventions.md`). One code for all validation errors, 422 by default; never a mix with 400 |
| Not authenticated | 401 (§15.5.2) | `WWW-Authenticate` |
| Authenticated, wrong role | 403 (§15.5.4) | |
| Another user's or tenant's object | 404 (§15.5.5) | Not 403, so existence isn't confirmed (TEST-03, `tenant-isolation.md` rule 3) |
| Method not supported on the route | 405 (§15.5.6) | `Allow` |
| Conflict with current state (duplicate, invalid transition) | 409 (§15.5.10) | Say what conflicts |
| Stale `If-Match` | 412 (§15.5.13) | Nothing changed |
| Unsupported request media type | 415 (§15.5.16) | `Accept` listing what is supported |
| Required precondition missing | 428 (RFC 6585 §3) | Only where the contract requires If-Match |
| Rate limited | 429 (RFC 6585 §4) | `Retry-After` (API-07) |
| Unexpected failure | 500 | Problem details, no internals (API-04, SEC-08) |

Never return 200 with an error in the body, or 500 for bad client input.

## Lost updates: ETag and If-Match

Two clients read version 1 and both save; the second silently overwrites the first. Idempotency keys (API-05) don't prevent this: they stop the *same* request running twice, not two different edits.

1. **GET on a single resource returns a strong ETag** (§8.8.3) [standard]. Derive it from a version column incremented on every write, or a content hash. Don't use a coarse timestamp, and don't put internal IDs or tenant data in it.
2. **PUT, PATCH and DELETE accept `If-Match: "<etag>"`.** If-Match uses strong comparison (§13.1.1) [standard], so a weak `W/` ETag never matches; weak ETags are for cache revalidation only.
3. **On mismatch, return 412 and change nothing** (§15.5.13) [standard], as problem details.
4. **Compare and write in one statement** [convention]: `UPDATE items SET ..., version = version + 1 WHERE id = $1 AND version = $2`. Zero rows means 412, or 404 if the row isn't visible to the caller. A read followed by a separate write brings the race back.
5. **Decide per resource whether If-Match is required** and put it in the contract [convention]. Require it where more than one person edits the same record. A required write that arrives without If-Match gets 428 (RFC 6585 §3) [standard code].
6. **Return the new ETag on every successful write.** The front end sends back the ETag it read; on 412 it refetches and shows the conflict (FE-06).
7. **Conditional GET:** `If-None-Match` with a matching ETag gets 304 with no body (§13.1.2, §15.4.5) [standard]. Cheap polling.

Test pattern (pytest + httpx; same shape in any stack):

```python
def test_stale_if_match_is_rejected(client, user):
    etag = client.get("/api/items/1", headers=user.auth).headers["ETag"]
    first = client.put("/api/items/1", headers={**user.auth, "If-Match": etag}, json={"name": "first"})
    assert first.status_code == 200 and first.headers["ETag"] != etag
    stale = client.put("/api/items/1", headers={**user.auth, "If-Match": etag}, json={"name": "second"})
    assert stale.status_code == 412
    assert stale.headers["Content-Type"].startswith("application/problem+json")
    assert client.get("/api/items/1", headers=user.auth).json()["name"] == "first"


def test_write_without_if_match_is_refused_where_required(client, user):
    assert client.put("/api/items/1", headers=user.auth, json={"name": "x"}).status_code == 428
```

## Caching (RFC 9111)

- **Send an explicit `Cache-Control` on every API response** [convention]. Without an explicit lifetime, a cache may still reuse some responses by heuristic freshness (§4.2.2) [standard].
- **Authenticated or personal data: `Cache-Control: no-store`** (§5.2.2.5) [standard directive; the default is a convention]. `private` (§5.2.2.7) only keeps it out of shared caches; the browser still stores it. Shared caches skip responses to requests with `Authorization` (§3.5), but not cookie-authenticated ones, so don't rely on that.
- **Errors carry the same default**, so a cached 4xx or 5xx can't be replayed.
- **Public, non-personal data** (reference lists, public catalogues): `public, max-age=<seconds>` plus an ETag. `no-cache` (§5.2.2.4) means "store, but revalidate every time", not "don't store".
- **Send `Vary`** for every request header that changes the response (§12.5.5) [standard], for example `Accept`, `Accept-Language` or `Origin` with CORS. Never let a CDN key a per-user or per-tenant response by URL alone (PERF-03).
- **Test it** [convention]: walk the same route list as the isolation suite and assert `no-store` on every authenticated route.

## Errors (RFC 9457)

- Media type `application/problem+json`. Members `type` (a URI for the kind of problem; `about:blank` by default), `title`, `status` (equal to the HTTP status), `detail` and `instance` [standard].
- Clients must ignore extension members they don't recognise (§3.2) [standard], so adding one isn't a breaking change.
- One `type` URI per entry in the error catalogue (`API.md` exit deliverables) [convention]. Put a request or trace ID in `instance` or an extension, for support (OBS-01).
- Validation errors list every failing field in an `errors` extension, each with `detail` and a JSON Pointer in `pointer`, as in the RFC's own 422 example:

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json
Cache-Control: no-store

{
  "type": "https://api.example.com/problems/validation",
  "title": "The request is not valid.",
  "status": 422,
  "errors": [
    {"detail": "must be a positive integer", "pointer": "#/quantity"},
    {"detail": "must be one of: draft, sent", "pointer": "#/status"}
  ]
}
```

## Sources

- RFC 9110 HTTP Semantics (STD 97): <https://www.rfc-editor.org/rfc/rfc9110>
- RFC 9111 HTTP Caching (STD 98): <https://www.rfc-editor.org/rfc/rfc9111>
- RFC 9457 Problem Details: <https://www.rfc-editor.org/rfc/rfc9457>
- RFC 6585 (428, 429): <https://www.rfc-editor.org/rfc/rfc6585>
- RFC 5789 PATCH; RFC 7396 Merge Patch; RFC 6902 JSON Patch: <https://www.rfc-editor.org/rfc/rfc5789>, <https://www.rfc-editor.org/rfc/rfc7396>, <https://www.rfc-editor.org/rfc/rfc6902>
- RFC 10008 The HTTP QUERY Method: <https://www.rfc-editor.org/rfc/rfc10008>
- OpenAPI 3.2: <https://spec.openapis.org/oas/>
