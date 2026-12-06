# API communication patterns

Use this when a feature needs more than a plain request and response: progress, live updates, notifications, events between systems, or a GraphQL or gRPC API. The architect picks the pattern in the ADR, before the contract. **[standard]** marks a normative specification; **[convention]** marks recommended practice. Sources are at the end.

## Choosing a pattern

Start at the top and take the first row that fits. Each step down adds infrastructure and failure modes.

| Need | Pattern | Contract | Don't use it when |
|---|---|---|---|
| The caller needs the answer now (under a few seconds) | Request/response | OpenAPI | The work can take longer than the caller's timeout |
| Long work, a person or client waits for the result | 202 plus a status resource, then polling (`http-semantics.md`) | OpenAPI | The client needs updates more than every few seconds |
| Occasional updates, few clients | Polling with `If-None-Match` (304 when unchanged) and `Retry-After` | OpenAPI | Many clients poll often: the load is wasted |
| Server to browser stream: notifications, progress, generated text | Server-Sent Events | OpenAPI 3.2 `text/event-stream` with `itemSchema` | The client must also send a steady stream |
| Two-way, low latency: chat, collaborative editing, presence | WebSockets | AsyncAPI 3.1 [convention], or a documented message schema | SSE plus ordinary POSTs would do |
| Tell another company's server that something happened | Outbound webhooks (API-11); receiving them is INT-03 | OpenAPI 3.1+ `webhooks` | The receiver is your own service |
| Between your own services, decoupled and buffered | Queue or event bus with the outbox (API-10, ARCH-05, ARCH-06) | AsyncAPI or CloudEvents 1.0.2 [convention] | The caller needs the result in the same request |

Every pattern still has authentication, authorisation per tenant and user, rate limits and a role-matrix entry (`api-security.md`).

## Server-Sent Events

- **Format** [standard, WHATWG HTML]: `Content-Type: text/event-stream`; fields `data`, `event`, `id` and `retry`. The browser's `EventSource` reconnects by itself and sends the last `id` in `Last-Event-ID`. Answering 204 stops reconnection. Lines starting with `:` are comments, useful as keep-alives.
- **Make `id` resumable** [convention]: on reconnect, replay from `Last-Event-ID` (a short buffer, or the outbox table), or send a fresh snapshot event. Otherwise events are lost silently during a reconnect.
- **Send a comment every 15 to 30 seconds** [convention], so proxies and load balancers don't close the idle connection. Turn off response buffering and compression for the route.
- **Authentication** [standard API limit]: `EventSource` can't set request headers. Use the session cookie (`withCredentials` cross-origin, with CORS from `api-security.md`). If you must use a token, make it a single-use ticket that expires in seconds, because URLs end up in logs.
- **Authorise every event, not just the connection.** Filter by tenant and user at publish time, and close the stream when the session is revoked or the role changes (IAM-05).
- **Connection limits:** browsers on HTTP/1.1 cap connections per host, and the HTML standard warns that one stream per tab can hit that cap. Serve SSE over HTTP/2, or share one stream between tabs.
- `Cache-Control: no-store` on the stream.

## WebSockets

- **`wss://` only.** WebSockets also run over HTTP/2 (RFC 8441) and HTTP/3 (RFC 9220) [standard]; check that the proxy and load balancer support the version you use.
- **Authenticate in the handshake.** The browser `WebSocket` API can't set an `Authorization` header, so use the session cookie or a short-lived single-use ticket, as for SSE.
- **Check `Origin` against an allowlist on the handshake.** RFC 6455 §10.2 says servers SHOULD verify it [standard]. Without it, a cookie-authenticated socket is open to cross-site WebSocket hijacking. `Origin` isn't authentication: non-browser clients can send any value.
- **Every message is untrusted input** [convention]: validate it against a schema (API-03), cap its size and the message rate per connection (OWASP API4), and authorise each action with the central policy check (IAM-09).
- **Long-lived connections outlive permissions.** Re-check on a timer, and close the socket when the session is revoked, the user leaves the tenant or the role changes.
- **Heartbeats:** ping and pong control frames (RFC 6455 §5.5) find dead connections.
- **Plan the reconnect:** the client backs off with jitter, resubscribes and asks for missed messages or a snapshot. Fan out through a pub/sub layer, not in-process memory, so any instance can serve any client. Drain sockets on deploy (DEP-07).

## GraphQL additions

API-02 already requires depth and cost limits plus per-object authorisation. Choose GraphQL only for many client shapes that aggregate many resources (DEC-09); public CRUD stays REST.
- **Trusted documents** for first-party clients: the server executes only registered document IDs. They can't be used for a public API, whose operations aren't known in advance [convention, graphql.org].
- **Limit breadth as well as depth:** top-level fields and aliases per operation, and operations per batch. A batch otherwise bypasses a per-request rate limit [convention, graphql.org].
- **Rate-limit by cost**, deducting each request's computed cost from the client's budget, not by request count [convention, graphql.org].
- **Introspection** may be turned off outside development for first-party APIs. That is obscurity, not security; it never replaces authorisation [convention, graphql.org].
- **Extra risks:** authorisation done in one resolver but missed on another path to the same object; per-request data loaders whose cache leaks between users or tenants; errors returned with HTTP 200, so monitoring must read the `errors` array; no stack traces in `errors[].extensions` (API-04). HTTP caching usually doesn't apply.

## gRPC additions

API-02 already says gRPC is for internal calls and browsers need a gRPC-Web proxy.
- **Set a deadline on every call.** gRPC sets no deadline by default (grpc.io deadlines guide), so a stuck server holds the caller forever. Pass the remaining deadline downstream (API-09).
- **Retry by status code:** `UNAVAILABLE` is retried with backoff; `FAILED_PRECONDITION` isn't [standard codes, grpc.io]. Client errors such as `INVALID_ARGUMENT`, `PERMISSION_DENIED` and `UNAUTHENTICATED` are never retried [convention]. Retry at one layer only (API-09).
- **Authenticate every call** (mTLS between services, or a token in metadata), and authorise each method like a route: methods go in the role matrix.
- **Set maximum message sizes** and stream lengths (OWASP API4). Turn off server reflection where clients don't need it.
- **Compatibility:** never reuse or renumber a protobuf field number; mark removed ones `reserved` [convention, protobuf.dev]. Run the breaking-change check on `.proto` files as on the OpenAPI contract.

## Sources

- Server-Sent Events (WHATWG HTML): <https://html.spec.whatwg.org/multipage/server-sent-events.html>
- RFC 6455 WebSocket; RFC 8441; RFC 9220: <https://www.rfc-editor.org/rfc/rfc6455>, <https://www.rfc-editor.org/rfc/rfc8441>, <https://www.rfc-editor.org/rfc/rfc9220>
- WebSockets API (WHATWG): <https://websockets.spec.whatwg.org/>
- OpenAPI 3.2: <https://spec.openapis.org/oas/>
- AsyncAPI 3.1.0: <https://www.asyncapi.com/docs/reference/specification/latest>; CloudEvents 1.0.2: <https://cloudevents.io/>
- GraphQL security: <https://graphql.org/learn/security/>
- gRPC deadlines and status codes: <https://grpc.io/docs/guides/deadlines/>, <https://grpc.io/docs/guides/status-codes/>
- Protocol Buffers, updating messages: <https://protobuf.dev/programming-guides/proto3/>
