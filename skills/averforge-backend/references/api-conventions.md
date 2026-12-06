# API conventions: resources, queries, fields and errors

Use this when you design a new API or add endpoints to one. Most choices here are **[convention]**: what matters is that each is made once, written down and applied everywhere. Record the choices at the top of the OpenAPI document (`info.description`) or in an ADR, and lint for them where the project's contract linter can (API-01). **[standard]** marks a normative RFC requirement. Sources are at the end.

## Decide once per API

| Decision | Default | Alternative |
|---|---|---|
| Field case | `camelCase` | `snake_case` if most clients are Python or Ruby |
| Collection shape | `{"data": [...], "page": {...}}` | `Link` headers (RFC 8288) plus a bare array |
| Single resource | The object itself, no wrapper | none |
| Validation status | 422 | 400 |
| Missing optional value in responses | Present as `null` | Omitted |
| Version | `/v1` path prefix, major only (API-08) | A header |
| Another tenant's object | 404 (TEST-03) | none |

Never wrap responses in `{"success": true, "data": ...}`: the status code already says whether it worked. Errors are always problem details, never inside the collection shape.

## Resources and URLs

- **Collections are plural nouns, items are addressed by ID:** `/projects`, `/projects/{projectId}`. Lowercase, hyphens between words (`/api-keys`), no trailing slash, no file extensions.
- **Nest one level, for ownership only:** `/projects/{projectId}/tasks`. Anything deeper becomes a top-level collection with a filter: `/tasks?projectId=...`.
- **IDs are opaque strings** in the contract, even when they look numeric. JavaScript numbers lose precision above 2^53, and the type stays free to change (UUIDv7 per DATA-01).
- **The tenant comes from the verified identity, not the URL or a header alone** (SAAS-02). Put a tenant or organisation ID in the path only for users who belong to several, and still check membership on every request.
- **Actions that aren't plain create, read, update or delete** are POST to a verb sub-resource: `POST /invoices/{id}/send`. Make them idempotent or give them an Idempotency-Key (API-05).
- **Long-running work** returns 202 and a status resource (`API.md` practice; `http-semantics.md`).

## Filtering, sorting and pagination

- **Filters are query parameters named after fields:** `?status=open&ownerId=...`. Ranges use suffixes: `createdAfter`, `createdBefore`. Free-text search is `q`.
- **Every filter and sort field is on an allowlist in the contract.** An unknown parameter is a validation error, as unknown body fields are (API-03). Never put a parameter into SQL as a column name or sort direction without the allowlist.
- **Sort is `?sort=-createdAt,name`** (`-` for descending). Allow only fields with a supporting index (leading with `tenant_id` in a multi-tenant app). Every sort ends with the ID as a tiebreaker, so cursors are stable.
- **Pagination is the opaque cursor of API-06.** Request: `?limit=50&cursor=...`. Response:
  ```json
  {"data": [...], "page": {"limit": 50, "nextCursor": "eyJ..."}}
  ```
  `nextCursor` is `null` on the last page. The cursor carries the sort key and ID of the last row, and the filters and sort it was made for. A cursor reused with different filters is a validation error.
- **No total count by default.** It is slow on large tables. Offer `?include=totalCount` only where a screen needs it.
- **Queries too long for the URL** use QUERY or `POST /{collection}/search` (`http-semantics.md`).

## Fields

- **One case style per API**, including query parameters and error extensions. Booleans read as facts (`isArchived`, `hasPassword`). Timestamps end in `At` (`createdAt`), calendar dates in `Date` (`dueDate`).
- **Null versus absent.** In responses, every documented field is present; `null` means "known to be empty". Mark nullable fields in the schema (OpenAPI 3.1+: `type: ["string", "null"]`). In a Merge Patch request, an absent member is left unchanged and `null` removes it (RFC 7396) [standard]. Say in the contract which fields can be cleared.
- **Enums are strings**, not integers. Write in the contract that clients must tolerate unknown values, and treat a new value as a contract change that the breaking-change check reviews.
- **Money** is an integer in minor units plus an ISO 4217 currency code: `{"amount": 1999, "currency": "EUR"}`. Never a float.
- **Large or exact numbers** (64-bit IDs, high-precision decimals) travel as strings.
- **Never return fields the caller's role may not see.** Serialise an explicit field list per role, not the stored model (OWASP API3; `api-security.md`).

## Time

- **Timestamps are RFC 3339 `date-time` strings in UTC with `Z`:** `2026-12-03T14:05:00Z` (RFC 3339 §5.6) [standard format]. Pick one fractional-second precision for the whole API.
- **Accept any RFC 3339 offset on input and normalise to UTC** before storing [convention].
- **Calendar dates** are RFC 3339 `full-date` (`2026-12-03`), not midnight timestamps.
- **When local time matters** (schedules, business hours), send the IANA zone separately: `"timeZone": "Europe/London"`. The database stores UTC plus the zone (backend skill, Data rules).
- **Durations** are integers with the unit in the name (`timeoutSeconds`). No epoch numbers mixed with strings.

## Field-level validation errors

Return every failing field at once, not only the first. Use the RFC 9457 problem details from `http-semantics.md`, status 422, with an `errors` extension:

```json
{
  "type": "https://api.example.com/problems/validation",
  "title": "The request is not valid.",
  "status": 422,
  "errors": [
    {"pointer": "#/items/0/quantity", "code": "min", "detail": "must be at least 1"},
    {"parameter": "sort", "code": "unknown_field", "detail": "cannot sort by 'secret'"}
  ]
}
```

- `pointer` is a JSON Pointer (RFC 6901) into the request body in URI-fragment form, as in RFC 9457's own example [standard pattern].
- `parameter` (query or path) and `header` locate errors outside the body [convention; extension members].
- `code` is a stable, machine-readable reason the client can translate; `detail` is for people [convention]. List the codes in the error catalogue.
- Never echo the rejected value of a secret or personal field.
- Clients ignore extension members they don't know (RFC 9457 §3.2) [standard], so adding `code` later is safe.

## Sources

- RFC 3339 Date and Time on the Internet: <https://www.rfc-editor.org/rfc/rfc3339>
- RFC 8288 Web Linking: <https://www.rfc-editor.org/rfc/rfc8288>
- RFC 7396 JSON Merge Patch: <https://www.rfc-editor.org/rfc/rfc7396>
- RFC 6901 JSON Pointer: <https://www.rfc-editor.org/rfc/rfc6901>
- RFC 9457 Problem Details: <https://www.rfc-editor.org/rfc/rfc9457>
- ISO 4217 currency codes: <https://www.iso.org/iso-4217-currency-codes.html>
- OpenAPI 3.2: <https://spec.openapis.org/oas/>
