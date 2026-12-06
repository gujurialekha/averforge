# Function design

Builders use this when they write a function. Reviewers use it to judge one under the review rubric. It is language-agnostic: naming idioms, formatting and language rules belong in the project's linter and type-checker (DOC-06), which Step 5 runs.

There are no line-count, length or complexity limits. Judge what a function does, not how long it is.

## What blocks review

| Blocking (fail) | Rubric check |
|---|---|
| A swallowed error: an empty catch, a catch-all away from a boundary, or a wrap that drops the cause | 4 |
| Hidden mutable state, a resource not released on every path, or async work that is neither awaited nor supervised | 5 |
| An edge case named in the plan or brief that has no test | 8 |
| A boolean flag parameter that switches behaviour | 10 |

Everything else here is a non-blocking note, including naming, decomposition and complexity, unless another check already blocks it (validation: 4; authorisation: 3; secrets: 7). Never raise a finding that only asks for more abstraction, an interface or a framework (check 10).

## Responsibility and naming

| Rule | Applies when | Caught by |
|---|---|---|
| One purpose per function, stated by its name | Always | Review note |
| Keep decisions apart from I/O when that lets the decision be tested without mocks | A function both decides and reads or writes | Review note; tests |
| Naming follows the project's conventions | Always | Linter |

## Parameters

| Rule | Applies when | Caught by |
|---|---|---|
| No boolean flag that switches behaviour. Write two functions, or take a named option or enum | A boolean picks a different code path. A boolean that is plain data (a field being saved) is fine | Check 10 (blocking); linter where it has a rule (for example Ruff `FBT`) |
| Values that always travel together go in one object | Several parameters describe one thing | Review note |
| Defaults are safe and immutable | A parameter has a default | Linter (for example Ruff `B006`); review note |
| Required parameters before optional ones | The language orders them | Linter |

## Returns and contracts

| Rule | Applies when | Caught by |
|---|---|---|
| One return shape per function | Always | Type-checker; review note |
| Failures are raised, or returned as the language's error value (`error`, `Result`), never as a sentinel such as `-1`, `""` or a `null` that means "it failed". An expected absence ("not found") may be an explicit, typed result | A call can fail | Check 4 (blocking when the sentinel hides a failure); type-checker |
| Public or exported functions document their contract (inputs, result, errors, side effects) where the types can't express it. Inline comments explain why, not what | Public or exported functions only | Check 1; review note |

## Errors

| Rule | Applies when | Caught by |
|---|---|---|
| Never swallow an error. No empty catch, and no catch that logs and carries on as if it worked. A catch-all is allowed only at a process, request or job boundary that logs and fails closed (SEC-08) | Any catch, except or recover | Check 4 (blocking); linter (for example Ruff `S110`, `BLE001`, `E722`; Go `errcheck`); a test that asserts the error propagates |
| When you wrap or map an error, keep the cause (`raise ... from err`, `new Error(msg, { cause })`, `%w`) | An error is translated | Check 4 (blocking) |
| Expected errors are results or typed errors; unexpected ones propagate | Always | Review note |

## State and side effects

| Rule | Applies when | Caught by |
|---|---|---|
| No hidden mutable global, module or shared state, and no mutation of arguments the caller doesn't expect. Constants and read-only config are fine | Always | Check 5 (blocking) |
| Pass effects in: clock, randomness, I/O, network, environment. Dependency injection means passing collaborators in as parameters or constructor arguments, not a framework or container. A passed-in dependency is a testing seam, not a single-use abstraction | The logic depends on the effect and needs a test | Tests; review note |
| Side effects are visible in the name or signature | A function writes, sends or deletes | Review note |
| Pure functions where that is natural. Not mandated | Always | n/a |

## Resources

| Rule | Applies when | Caught by |
|---|---|---|
| Release on every path, including errors and early returns. Use the language's construct: `with`, `using`, `defer`, try-with-resources, try/finally | Files, connections, locks, handles, subscriptions, temporary files | Check 5 (blocking); linter (for example Ruff `SIM115`) |
| Timeouts on every external call (API-09) | Network or process calls | Check 5 |

## Async and concurrency

| Rule | Applies when | Caught by |
|---|---|---|
| Await every promise or task, or detach it deliberately with its errors handled and logged | Async code | Check 5 (blocking); linter (for example typescript-eslint `no-floating-promises`, Ruff `RUF006`) |
| Shared mutable state has one owner or a lock | Concurrent access | Check 5 (blocking); a concurrency test |
| Pass cancellation and deadlines down the call chain | Calls that can be cancelled or time out | Review note |
| No blocking calls inside async code | Async code | Linter where it has a rule; review note |

## Performance

Only where it is measurable. Otherwise profile before optimising (PERF).

| Rule | Applies when | Caught by |
|---|---|---|
| No N+1: no query or remote call per item in a loop; batch it (PERF-02) | A loop over a collection does I/O | A query-count test; review note |
| Hoist work that doesn't change between iterations out of the loop | Input size is user-controlled or unbounded, or a profile shows the cost | Review note |
| State the complexity and avoid accidental quadratic loops | Input size is user-controlled or unbounded | Review note |
| Hold up at the peak load the NFR names: pool and queue sizes, timeouts and memory per request fit it (PERF-01) | The path has a load or latency NFR | A load test (TEST-06); review note |

## Security

| Rule | Applies when | Caught by |
|---|---|---|
| Validate at the trust boundary (API-03); inner functions trust the validated, typed value | Input from users, other services, files or the environment | Check 4 |
| Authorise in the data-access path, deny by default (IAM-09) | Reads or writes owned data | Check 3 |
| No queries or shell commands built from strings; use parameters | Queries and commands | Security review; linter |
| Secrets never in logged parameters or error messages | Always | Check 7 |

## Testability

| Rule | Applies when | Caught by |
|---|---|---|
| Test the named edge cases that apply: empty, one, many, boundary (limits, off-by-one, maximum size) and invalid. Add time and zone, and concurrent, where the function touches them | A function has a branch or a loop over input | Check 8 (blocking for cases named in the plan or brief); review note otherwise |
| Assert on real behaviour; mock only what you can't run | Always | Testing skill (averforge-testing); check 8 |
