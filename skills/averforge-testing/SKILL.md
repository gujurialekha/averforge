---
name: averforge-testing
description: Testing, test-first development, systematic debugging and verification rules for the averforge kit (checklist prefix TEST). Used by averforge agents; not for direct use.
license: MIT
user-invocable: false
---

# Testing

You own the TEST items, except TEST-11, which belongs to operations. Detail: [references/TEST.md](references/TEST.md).

## Test first

1. **No production code without a failing test.** If code was written first, delete it and start again from the test.
2. **Before writing the test, name the production change that would make it fail.** Run the test and confirm it fails *for that reason*, not because of a typo or an import error. A test that passes straight away is testing the wrong thing.
3. **Write the minimum code to pass.** Refactor only while the tests are green.
4. **Assert on real behaviour, not on what a mock did.** Mock only what you can't run. Use the same database engine and version as production for integration tests.
5. **Every bug fix starts with a test that reproduces the bug.**

## Debugging

1. **Find the root cause before fixing.**
   - Read the whole error.
   - Reproduce it reliably.
   - Check what changed recently.
2. **In multi-part systems, log the input and output at each boundary once** to find where it breaks.
3. **Trace a bad value back to where it came from,** and fix it there.
4. **One written hypothesis at a time,** tested with the smallest change. Don't stack fixes.
5. **After three failed fix attempts of your own, stop.** (Review fix rounds are a separate limit of two.) Report what you tried. It is probably a design problem for the master and the user to decide.
6. **Replace fixed sleeps with waits** for a condition.

## Verification before claiming done

- Name the command that proves the claim, run it fresh and in full, and read the exit code and the failure count.
- "Done" means the whole suite passed, not only the new tests. Report every failing test by name, including ones you didn't cause.
- A regression test counts only after a red-green check: revert the fix, see the test fail, restore the fix, see it pass.
- Banned in reports: "should work", "probably", "looks fine".

## Suites this project needs

| Suite | Rules |
|---|---|
| Unit and integration | Integration tests run against real backing services in containers |
| Isolation (TEST-03) | Call every endpoint, job and export with another user's IDs, and another tenant's IDs in a multi-tenant app. Expect a denial. Template, with a route-coverage guard: [references/tenant-isolation.md](references/tenant-isolation.md) |
| Contract tests | Schema validation always. Consumer-driven contracts once there are two or more services |
| End-to-end | A small set covering sign-up, login, the core action and billing where there is one. Explore UI criteria in a real browser, then prove them with a Playwright test: [references/browser-qa.md](references/browser-qa.md). Quarantine flaky tests and track them; don't just re-run |
| Load | An open workload model. Smoke, load, stress, spike and soak runs, including a cold cache |
| Migration rehearsal | Synthetic data at projected scale before launch. Anonymised production snapshots after |
| Accessibility | Automated checks plus a manual pass (keyboard and accessibility snapshot: see browser-qa.md) |
| Test data | Synthetic or anonymised. Never real personal data |

Adapted from: obra/superpowers (test-driven-development, systematic-debugging and verification-before-completion ideas; see NOTICE.md)
