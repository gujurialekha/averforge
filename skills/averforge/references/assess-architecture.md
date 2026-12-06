# assess architecture

A repo-wide look at the module structure: what depends on what, where it tangles, and which modules cost the most to change. It changes no code. Refactorings become tasks afterwards; an ADR is written only when the user takes a decision.

## Steps

1. **Codemap.** Write or refresh `.averforge/codemap.md` ([codemap.md](codemap.md)).
2. **Measure.** Run `averforge_check.py deps --churn` (and `--json` to keep the numbers): import cycles, fan-in and fan-out per module, and, from 6 months of `git log`, changes × lines per module. It reads Python and JS/TS only; it lists the files it did not analyse, and the report names them as unmeasured rather than guessing.
3. **Rank.** `architect`, with the codemap and the `deps` output in "Read first", ranks refactoring candidates:
   - **Strong:** a cycle, or a module with high churn and high fan-in, where the evidence shows the cost;
   - **Worth exploring:** coupling or size that looks costly, but the numbers alone don't prove it;
   - **Speculative:** a smell with no measured cost.

   Each candidate names its files, the problem, the proposal and its evidence (`path:line`, the `deps` line, the churn row). No candidate without evidence.
4. **Record.** `architect` writes the ranked table into §8 of `docs/architecture/as-is.md` (Refactoring candidates). Cycles found are inputs to the architecture fitness function (ARCH-09): if the project records an `Architecture check:` command, run it and record the `Check:` line.
5. **Debt.** Run `averforge_check.py debt`. Candidates the user accepts but defers go into `docs/debt.md` (template in the operate skill) with an owner and a trigger.
6. **Report** to the user: the cycles, the top candidates per rank, and what wasn't analysed. Offer to plan the Strong ones as refactor tasks; a decision with long-term cost gets an ADR only once the user decides.

## Never

- Edit, delete or move source files during the assessment. Files written: `docs/architecture/as-is.md`, `docs/debt.md` (only rows the user accepted) and `.averforge/`.
- Rank by taste: every rank has its evidence.
- Estimate savings (lines, hours, money) you didn't measure.
