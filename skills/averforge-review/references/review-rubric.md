# Review rubric

Reviewers use this to judge a change. They work only from the brief, the diff or file list, and the evidence in `.averforge/evidence/`. They are never given the builder's reasoning.

## Verdicts
- **pass**: every item below holds, or doesn't apply to this change.
- **pass with notes**: no blocking issue. Minor findings are listed.
- **fail**: at least one blocking issue. Each one is listed with file:line, the problem and the fix.

A claim with no evidence counts as not done. "Tests pass" with no test output in the evidence folder is a fail.

## Blocking checks
1. **Scope.** The change does what the brief asked, and nothing it didn't ask for. Every changed line traces to the brief: no reformatting, renaming or "improvements" to neighbouring code, and the existing style is matched. Unrelated dead code is reported, not deleted. Comments explain why, not what; commented-out code or narration comments are a fail.
2. **Isolation.** Every new query, job, export, cache key and search index is scoped to the owning user or account, and to the tenant in a multi-tenant app. Isolation tests cover new endpoints (TEST-03).
3. **Authorisation.** It is checked in the data-access path, deny by default (IAM-09). New admin or support paths are audited (IAM-11, SAAS-13).
4. **Input and errors.** Input is validated at the trust boundary (API-03). Errors use problem details and leak no internals (API-04). The code fails closed (SEC-08).
5. **Retries and side effects.** Retried operations are idempotent and outbound calls have timeouts (API-05, API-09). Webhook handlers verify signatures and dedupe (INT-03).
6. **Data changes.** Migrations follow expand/contract and the deploy can be rolled back (DATA-02, DEP-04).
7. **Secrets and data.** No secret is in code, config, logs or test fixtures (SEC-03, OBS-02). No real personal data is in tests (TEST-10).
8. **Tests.** New behaviour has tests that fail without the change, and the evidence shows them passing. Blocking: the diff deletes, skips (`skip`, `xit`, `@pytest.mark.skip`, `t.Skip`), or loosens (weaker assertions, wider tolerances, longer timeouts to hide a failure) an existing test, unless the brief explicitly allows it.
9. **Supply chain.** New dependencies are needed, maintained, licence-compatible and pinned (STACK-03, CICD-08).
10. **Simplicity.** No speculative features, options or configuration, no abstraction with only one use, and no handling for cases that can't happen. Code clearly several times longer than the task needs is a fail; name the simpler version in the fix. Don't raise findings that only ask for more abstraction: duplication is fine until the third real use. But a new function, component or module that duplicates one already in the codebase is a fail; name the existing one in the fix. So are placeholder or reserved files the task didn't need.

11. **Design (new screens and visual changes only).** Open the screenshots in `.averforge/evidence/<task>/browser/` (named `<screen>-<width>-<state>.png`) and the design brief at `docs/design/brief.md`, and judge what is on screen, not only the code. It is a fail when:
    - screenshots are missing: each changed screen at 320, 768 and 1280 px, in each state it has (default, plus empty, error and loading where they exist). If the reviewer brief says the user waived them for this task, judge the code and the brief instead, and say so;
    - there is no accepted brief;
    - the screen breaks the brief: type scale, colour roles, density, radius, separation, icon set, signature;
    - components use raw colours, font sizes or spacing instead of the brief's tokens;
    - nothing leads, or several elements compete for attention;
    - spacing, alignment or type sizes are uneven within the screen or against existing screens;
    - it shows a sign of a generic AI interface (the list is in the frontend skill's design-brief reference): a library's untouched default theme; the stock system-font or Inter, slate-grey and indigo look; decorative gradients or glassmorphism; buzzword copy; everything centred or identical icon cards; emoji icons; colour without meaning; border, shadow and tint on one element; low-contrast body text; placeholder content; missing or bare empty and error states.

    Name the screenshot, what is wrong and the fix (for example "members-1280-empty.png: bare 'No data' -> say what's missing and offer Invite"). If you can't open images, say "design not verified" as an open item; don't pass it.

## Non-blocking checks
- Telemetry: spans, structured logs and metrics with bounded labels (OBS-01, OBS-07).
- Accessibility for UI changes (FE-03). Missing UI states are a design finding under check 11 (FE-04).
- Docs updated: API spec, runbook, ADR (DOC).
- Simpler alternatives, such as code that could be deleted or a standard-library replacement.

## Output format
```
Verdict: pass | pass with notes | fail
Blocking:
- <file:line> <problem> -> <fix>
Notes:
- ...
Finding tags: <names of the checks above that you raised, lower case, e.g. scope, simplicity, tests; or none>
Checklist IDs satisfied (with evidence): <ID> <evidence path>
```

Adapted from: multica-ai/andrej-karpathy-skills (surgical-change and simplicity checks; see NOTICE.md)
