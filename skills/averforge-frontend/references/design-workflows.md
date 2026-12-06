# Design workflows

How to study a reference, redesign without losing wiring, bring in a Figma file, and show every component state. The averforge skill's `design` mode runs these as verbs; on their own they apply to any UI work.

## Study a reference
Learn why a page works, not what it looks like. Use only the page or image the user names. Never copy its code, download its assets or run its scripts.

Write `docs/design/study-<slug>.md`:
```markdown
# Study: <name of the source>
Source: <URL or file>, viewed <YYYY-MM-DD>
Approved: <by whom, date> | pending
Page job: <job from layouts.md>; shape: <closest shape, or "none: <describe>">
Principles worth taking:
- Hierarchy: <what leads, and how the eye moves>
- Layout: <grid, how sections are separated, where the action sits>
- Density and rhythm: <compact or airy; how spacing groups things>
- Type roles: <display class (serif, grotesk, mono...), how many sizes and weights, how numbers are set>
- Colour logic: <light or dark ground, how many accents, what the accent marks; no colour values>
- Components and states: <how empty, error and loading are handled>
- Interaction and motion: <feedback, what moves and why>
- Content pattern: <the structure of the copy, for example "plans, then a comparison, then FAQs"; not its words>
Fits us because: <the audience or task we share>
Not taking: its copy, product and plan names, logos, images, icons, fonts, exact colours, class names and code.
```
- **Principles, not values.** Write "one warm accent reserved for the primary action", never a hex value; "a condensed grotesk for headings", never the font file. Guessing a font's name from a screenshot is not a fact; describe its class.
- **A brand is never borrowed.** The product's own direction comes from its brief; a study only informs the References step.
- **More than one source:** one study each. Mixing principles is fine; mixing one brand's look into another isn't.

## Redesign depths
| Depth | May change | Keeps |
|---|---|---|
| full | Layout, components, tokens, copy structure | Every piece of wiring, unless the user approves a removal |
| restyle | Tokens, component styles (colour, type, radius, shadow, motion) | Layout, markup structure, wiring |
| polish | Only what an audit finding or rule ID names | Everything else |

## The wiring inventory
A redesign that loses a link, a field or a handler breaks the product, however good it looks. Take an inventory before and compare it after.
- **With Playwright:** the testing skill's `ui-checks.spec.ts` writes one inventory per screen and width (links, forms, fields, buttons, test IDs, headings and inline handlers, plus event listeners read through Chromium's debugging protocol; frameworks that delegate events show only their root listener, so their end-to-end tests prove that wiring).
  - Run it once before the change and keep the `inventory/` folder.
  - After the change, run it again with `UI_INVENTORY_BEFORE=<that folder>`. Anything lost fails the run.
  - A removal the user approved goes in `UI_INVENTORY_ALLOW` as `kind:item` (for example `links:/old-page`).
- **Without Playwright:** list the same things from the markup and scripts before you start: each link's target, each form and its action, each field's name and type, each button and its handler, test IDs and live regions. After the change, check every item and report it as kept, or removed with the user's approval.
- **Keep handlers wired, not rewritten.** Restyle by changing classes and styles. Change element types or IDs only when the plan says so, and update every selector that used them.

## From Figma
Use Figma only when the user has one, and only to read it.
- **The user adds the Figma MCP server** to their own tool configuration (the risk gate protects MCP settings, so an agent can't). Without it, ask for exported variables or screenshots instead.
- **Map the file into the brief's tokens:**

| Figma | Brief and tokens |
|---|---|
| Colour variables | The colour roles: paper, surface, ink, muted, rule, accent, accent ink, focus, success, warning, danger |
| Variable modes (light, dark, brand) | Token modes: a dark block, or one tokens file per brand |
| Text styles | Type: families, the size scale, weights, line heights |
| Number variables for spacing and radius | The space scale; radius and control radius |
| Effect styles | Elevation levels (at most three) |
| Components and their variants | The component list and the states each one has |

- **Rules:**
  - Record the file and frame in the brief's Existing assets.
  - Run `averforge_check.py tokens-check` on the result: a brand colour that fails contrast is reported to the user, not quietly darkened.
  - Where code and Figma disagree, list the differences and ask which one wins.
  - Never write back to Figma.

## State workbench
Every state of every component (FE: loading, empty, error, partial, permission denied, offline, session expired) should be visible on one page, so screenshots and axe cover them all.
- **If the project already uses Storybook** or a similar tool, add stories for the missing states and point the rendered spec at them.
- **Otherwise, build a development-only states page:**
  - a `states.html`, or a route excluded from production builds;
  - each component rendered once per state, from named fixtures (no real personal data);
  - list the page in `UI_ROUTES` so the spec screenshots it at every width.
- **Don't add Storybook just for this.** A states page is a few dozen lines.

## Claude Design
**Not required.** Checked on 2026-12-04, using the description of Claude Code's design-sync tool:
- Claude Code's only path to Claude Design (claude.ai/design) is a skill the user starts (`/design-sync`). It keeps a local component library in step with a claude.ai design-system project.
- Standalone Claude Design closes by 2026-12-14 and moves into Claude.

There is nothing stable for the kit to import from or hand off to. If the user keeps a design system there, the brief records it as an existing asset and maps it to tokens like any other design system. The user runs `/design-sync` themselves.
