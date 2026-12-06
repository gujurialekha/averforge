# design

Work on how existing or planned screens look and behave, outside a feature. Five verbs. The know-how (study notes, redesign depths, the inventory, Figma, the state workbench) is in the frontend skill's `design-workflows.md`; the rules and themes are in its `design-rules.md` and `themes/`.

| Verb | Changes code? | Who | Writes |
|---|---|---|---|
| `design study <url or image>` | No | frontend-engineer, analyst brief | `docs/design/study-<slug>.md` |
| `design audit <target>` | No | design-reviewer (read-only), audit brief | You save its report as `docs/design/audit-YYYY-MM-DD.md` |
| `design redesign <target> [restyle \| polish]` | Yes, as planned tasks | frontend-engineer, then the reviewers | The brief (if it changes), code, evidence |
| `design verify <target>` | No | qa-engineer or you | `.averforge/evidence/design-verify-<date>/` |
| `design theme list \| create \| apply <slug>` | `apply` only, as a planned task | frontend-engineer | The brief and its tokens file |

A target is a route, a screen name from the brief, or files. Building new screens isn't a design verb: it is the feature mode, which already needs an accepted brief.

## study
1. **Source.** Only the page or image the user names. Open a URL with the browser tools (the risk gate asks for hosts not in `## Run`); never crawl, download its assets or run its code.
2. **Delegate** to frontend-engineer with the analyst brief (`Write to: docs/design/study-<slug>.md`). It records principles only, in the study format.
3. **The user approves the study.** It then informs the brief's References step. It never fills the tokens, and its copy, names, images, fonts, exact colours and class names are never reused.

## audit
1. **Gather the checks** without changing anything: `ui-lint` on the target's files, `tokens-check` when the brief names a tokens file, and the rendered spec (`ui-checks.spec.ts`) on its routes if the project has Playwright. Save the output under `.averforge/evidence/design-audit-<date>/`. If no browser is available, the audit says the screenshots weren't available and judges the code.
2. **Send design-reviewer** the audit brief ([briefs.md](briefs.md)). Reviewers are read-only: the risk gate asks if one writes a file, so the reviewer returns the report and you save it.
3. **Report** the findings most severe first, each with `file:line`, the rule ID or scorecard gate, the fix and what happens if it's ignored. With no accepted brief, audit against the design rules and say so.
4. **Offer to plan the fixes** (`design redesign <target> polish`, or tasks in feature mode). Nothing is fixed during the audit.

## redesign
1. **Depth:**
   - **full** (the default): layout and look may change.
   - **restyle**: keep the layout, structure and wiring; change tokens and component styles.
   - **polish**: change only what an audit finding or rule ID names.
2. **Brief.**
   - full: a new or changed direction. Changing an accepted brief is the user's decision, so show the directions and ask.
   - restyle: record the token changes and ask.
   - polish: the brief doesn't change.
3. **Before anything changes:** take the inventory and baselines with the rendered spec. Without Playwright, list the wiring from the code: links, forms, fields, buttons, handlers, test IDs and live regions. Put the list in the plan.
4. **Plan the UI tasks** as usual (Files, Satisfies, design review required), then build, verify and review them.
5. **After:** run the spec with `UI_INVENTORY_BEFORE` pointing at the before-inventory. Lost wiring fails (UI-19, scorecard gate G9). The only exception is a removal the user approved, listed in `UI_INVENTORY_ALLOW`. Without Playwright, compare the code against the list from step 3 and report each item as kept or removed-with-approval. Record `Gate: ui-render` truthfully; a check that didn't run is `not-assessed`.

## verify
1. Run `ui-lint`, `tokens-check` and the rendered spec on the target, and save the output. Fix nothing.
2. Report each scorecard gate the checks cover as passed, failed or not verified.
3. If Playwright isn't installed, say so: the rendered checks are not assessed, never passed. Offer the install as a step for the user to approve. Offer to plan fixes for what failed.

## theme
- **list:** show the table in `themes/index.md`, marking the themes that fit this product's PRD.
- **create:** a custom direction with the theme token names. Run `averforge_check.py tokens-check --file <file>` before showing it. It goes to the user as one of the brief's directions.
- **apply <slug>:** with no brief, it starts the brief (as the brief task, with directions). With an accepted brief, changing it is the user's decision: show what changes and ask. Then plan a restyle: tokens file first, `tokens-check`, then the screens.
