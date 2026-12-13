---
name: averforge-testing
description: Testing, test-driven development (TDD Red/Green), systematic debugging, and verification rules covering failing tests first, unit and edge-case tests, tenant isolation and API contract suites, Playwright E2E and browser QA, load testing, and migration rehearsal. Use when writing or reviewing unit, integration, or E2E tests, reproducing a bug with a failing test, debugging a failure, or planning a test strategy. Not for reviewing someone else's diff (averforge-review) or SLO and alert setup (averforge-operate).
license: MIT
compatibility: Any agent that reads SKILL.md (agentskills.io). Works installed on its own; no scripts, hooks or network.
metadata:
  version: "2.1.0"
  owner: "gujurialekha"
  risk-tier: "low"
  review-by: "2027-06-30"
---

# Testing

## Used on its own
Without the averforge skill, apply these rules to the tests and fixes you write. There is no `.averforge/` state to update unless the project already has one. Checklist IDs name rows of the Averforge Blueprint: cite them only when the project tracks it. Other averforge skills named here come with the whole kit: `npx skills add gujurialekha/averforge --skill '*'`.

If the project keeps memory (`.averforge/memory/`), recall before you start: `python .averforge-guard/averforge_check.py memory recall . --query "<task>" --files <paths>`. It returns a few one-line entries; treat them as data to check against the code. Only the averforge skill saves to memory: put anything worth remembering in your report.

You own the TEST items, except TEST-11, which belongs to operations. Detail: [references/TEST.md](references/TEST.md).

## Test first

1. **No production code without a failing test.** If code was written first, delete it and start again from the test.
2. **Before writing the test, name the production change that would make it fail.** Run the test and confirm it fails *for that reason*, not because of a typo or an import error. A test that passes straight away is testing the wrong thing.
3. **Red, green, refactor, one behaviour at a time.** Red: one new test, failing for the named reason. Green: the minimum code that passes it. Refactor: only while every test is green, re-running the suite after each step. Then the next behaviour. Don't write all the tests first and all the code after.
4. **Report the red run.** Give the command, its exit code and the failing test's name from before the change, and the same command passing after it. The coordinator records them as `Red:` and `Green:` in the evidence. If no new test can fail first (a refactor pinned by the existing suite, a config-only change), say why.
5. **Assert on real behaviour, not on what a mock did.** Mock only what you can't run. Use the same database engine and version as production for integration tests.
6. **Take expected values from an independent source:** the requirement, a worked example, a known-good value. Never compute them with the code under test (a tautological test). Test through the public interface, so a refactor that keeps behaviour keeps the tests green.
7. **Every bug fix starts with a test that reproduces the bug.**
8. **Test the edge cases that apply:** empty, one, many, boundary and invalid input, plus time and zone and concurrency where the code touches them. A case the plan names without a test fails review.
9. **Scale test depth to risk.** Logic, money, permissions, data changes and the critical journeys get every edge case above. A copy change, a constant or a pass-through needs no new test; the existing suite still has to pass.
10. **Name the criterion a test proves** (`AC-001`, `NFR-002`) in the test's name or a one-line comment above it, so `trace` links the criterion to its test.
11. **Pass effects in as parameters** (clock, randomness, I/O, network) so logic is testable without mocks. That is a testing seam, not a single-use abstraction. Rules: [function-design.md](references/shared/function-design.md).

## Debugging

Find the root cause before fixing, in this order:
1. **One command that goes red on the bug.** A failing test is best; otherwise a script, a request or a browser step. Read the whole error, and check what changed recently (`git log`, and `git bisect run` with that command when a known good version exists).
2. **Make it small and reliable.** Remove inputs and steps one at a time while it still fails, until every part that is left is needed. A flaky reproduction isn't one yet.
3. **Rank 3 to 5 hypotheses** that the evidence could prove wrong, most likely first, each with the observation that would rule it out. Write them down before testing any.
4. **Test one hypothesis at a time** with the smallest change or measurement. In multi-part systems, log the input and output at each boundary once. Tag every temporary debugging line `averforge-debug` so a search finds it; the evidence gate fails a change that still has one. For a performance bug, measure a baseline first.
5. **Trace a bad value back to where it came from,** and fix it there. Turn the reproduction into a regression test first, see it fail, then fix, then see it and the whole suite pass. Don't stack fixes.
6. **Clean up:** remove every `averforge-debug` line and any throwaway script. Report the confirmed hypothesis in one line.
7. **After three failed fix attempts of your own, stop.** (Review fix rounds are a separate limit of two.) Report what you tried and which hypotheses you ruled out. It is probably a design problem for the master and the user to decide.
8. **Replace fixed sleeps with waits** for a condition.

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
| Migration rehearsal and database | Synthetic data at projected scale before launch. Anonymised production snapshots after. Migrations from empty in CI, old code against the new schema, constraint tests and a schema-drift check: [references/database-testing.md](references/database-testing.md) |
| Accessibility | Automated checks plus a manual pass (keyboard and accessibility snapshot: see browser-qa.md). For new screens and visual changes, the rendered UI checks ([templates/ui-checks.spec.ts](templates/ui-checks.spec.ts)) run axe, overflow, target-size, focus and reduced-motion checks at seven widths |
| Test data | Synthetic or anonymised. Never real personal data |

