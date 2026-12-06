# assess code

A repo-wide review for code that can be deleted, shrunk or replaced: dead code, reinvented standard-library or platform features, abstractions with one use, options nobody sets. It changes no code. Deletions and simplifications become refactor tasks afterwards.

## Steps

1. **Codemap.** Write or refresh `.averforge/codemap.md` ([codemap.md](codemap.md)). The review reads the files it points to rather than exploring again.
2. **Review.** `code-reviewer`, with the codemap in "Read first", applies review-rubric check 10 (simplicity) and the non-blocking "simpler alternatives" note to the whole repository instead of a diff. It looks for:
   - code nothing calls: modules, functions, routes, flags, config keys;
   - a hand-written version of something the standard library or the platform does (string padding, deep copy, date parsing, an HTML input type, a CSS rule, a database constraint);
   - an interface, factory or base class with one implementation; a wrapper that only forwards;
   - options, parameters or configuration no caller sets to anything but the default;
   - a dependency used for one small function;
   - shortcuts marked `averforge-debt:`: run `averforge_check.py debt` and list any without a trigger.
3. **Evidence.** Every finding cites `path:line`. An item goes on the delete list only with proof that nothing uses it: the search you ran (`grep -rn "legacy_export" .`, a route table, an import graph) and its result, including dynamic uses (string imports, reflection, routes registered by name, templates, tests, scripts, CI). If a use can't be ruled out, it is a finding, not a deletion.
4. **Rank.** Sort findings by severity (how much the code costs to keep: bugs it hides, code it duplicates, what it slows down), then by effort (small, medium, large). Each says what happens if it is ignored.
5. **Record.** `architect` writes the results into §8 of `docs/architecture/as-is.md` (template in the design skill): the Simplification findings table and the Delete list.
6. **Report** to the user: the top findings, the delete list with its evidence, and what wasn't checked. Offer to plan the changes as refactor tasks; each one keeps the tests green and removes nothing a caller still needs.

## Never

- Edit, delete or move source files during the assessment. Files written: `docs/architecture/as-is.md` and `.averforge/`.
- Suggest removing input validation, error handling, a security check or accessibility to make the code shorter.
- Estimate savings (lines, hours, money) you didn't measure.
