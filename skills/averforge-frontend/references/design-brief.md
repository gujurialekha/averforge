# Design brief and visual direction

A UI looks designed, rather than generated, when every screen follows one deliberate visual direction and nothing is left at a library's defaults. The design brief records that direction once, at `docs/design/brief.md`, and every screen is built and reviewed against it.

## When, and who
- **A brief is needed before the first new screen or visual change.** Small fixes inside an existing screen (a label, a bug) follow the screen's current styles.
- **The brief is settled with the plan.** When the plan has UI work and there is no accepted brief, the frontend engineer drafts `docs/design/brief.md` while the plan is written, with two or three directions (step 3), and returns them. The coordinator shows them in the plan's review summary; the user's pick, given with the plan approval, accepts the brief, and the coordinator sets `Status: accepted` with the date and the chosen direction. The first UI task writes the tokens file for that direction, so the build never waits for a design decision.
- **An existing app with no brief:** the brief records the current look (the type, colours and spacing already in use, tidied into tokens) instead of inventing a new one, unless the user asks for a redesign.
- **The user already has a brand guide, a Figma file or a design system:** the brief records it and maps it to tokens.
- **Changing an accepted brief is a decision.** Ask the user.

## Method, in order
1. **Audience and feel.**
   - Who uses it and how: all day, now and then, or a marketing visit.
   - Three words it must feel like (for example calm, dense, exact) and three it must not (playful, loud, generic).
2. **References.** Name two or three products *this audience* uses and respects. For each, write the one thing to borrow, such as table density, type hierarchy or how empty states are handled. Don't default to the products every brief names; never copy a whole brand.
3. **Two or three directions.** Each direction is a theme from [themes/index.md](themes/index.md), or a custom one, plus **one signature choice**: the deliberate thing that makes this product recognisable (a typeface with character, an unexpected but fitting accent hue, a distinctive layout or data treatment), with why it suits the audience. Directions differ in at least two of paper, display class and accent hue. Optionally, render each as one static page with a real screen's content and the direction's tokens (`docs/design/directions/<n>.html`), and screenshot it. The user picks one; record the others under Directions considered. In the chosen direction everything else stays quiet so the signature can lead.
4. **Tokens.** Start from the chosen theme's token block and change what the signature needs; record each change. Decide each of these:
   - **Type:** one family, two at most. A fixed scale ratio (1.2 to 1.25 for apps), body 14 to 16 px, two or three weights, tabular figures for numbers.
   - **Colour roles:** a neutral ramp that carries most of the interface, tinted towards the brand rather than default grey; one accent for the primary action, links and focus; success, warning, danger and info for meaning, never decoration. Check contrast, and decide dark mode yes or no.
   - **Space:** a 4 px base scale. Density chosen on purpose: compact for data-heavy tools, comfortable for occasional use. Content maximum widths.
   - **Shape and depth:** one radius family. A main way to separate things (borders or elevation), used consistently. At most three elevation levels.
   - **Icons:** one set, one stroke weight. No emoji as icons.
   - **Motion:** durations and easing, what moves and why, and reduced motion respected.
   - **Data display:** table row height, numbers right-aligned, and the date and number formats.
   - **States:** how empty, error and loading look. Each one says what happened and what to do next.
   - **Voice:** the tone of the copy, with one example line.
5. **Write the tokens as CSS custom properties** in one file, or as the component library's theme. Components use tokens only: no raw hex colours, pixel spacing or font sizes.
6. **Screens.** List every screen from the PRD's Screens table with its job and its layout fingerprint from [layouts.md](layouts.md). Screens with different jobs get different shapes.

Every screen is checked against [design-rules.md](design-rules.md): the UI rule catalogue (`UI-01`…) and the generic-AI signs. Each broken rule is a design finding in review (rubric check 11).

## Template: `docs/design/brief.md`
```markdown
# Design brief
Status: proposed | accepted (YYYY-MM-DD, by <user>)
Product and audience:
Use: all day | now and then | marketing
Feel: <three words>        Not: <three words>
References: <product>, borrow <one thing>; <product>, borrow <one thing>
Directions considered: 1 <theme or custom> + <signature>; 2 ...; 3 ...   Chosen: <n>, by <user>
Theme: <slug from themes/index.md, or custom>; changed: <what was changed on purpose>
Signature: <the one deliberate choice>, because <reason>
Existing assets: <brand guide, Figma file, design system, current styles, or none>
Type: family <..>, scale ratio <..>, body <px>, weights <..>, tabular figures
Colour: neutral ramp <..>, accent <..> (primary action, links, focus), semantic <..>, dark mode <yes | no>
Space: base 4 px, density <compact | comfortable>, content max width <..>
Shape and depth: radius <..>, separation by <borders | elevation>, elevation levels <..>
Icons: <set, stroke weight>
Motion: <durations, easing, what moves>
Data display: <row height, alignment, number and date formats>
States: <empty, error, loading style>
Voice: <tone>, for example "<one line>"
Tokens file: <path>

## Screens
| Screen | Job | Layout | States |
|---|---|---|---|
| <name, from the PRD> | <job from layouts.md> | <shape>; lead: <..>; grid: <..>; separation: <..>; action: <..>; imagery: <..> | <default, empty, error, loading, ...> |
```

## Screenshots for design review
- **What:** every new or visually changed screen at 320, 768 and 1280 px, in each state the screen has: default, plus empty, error and loading where they exist.
- **How:** with the project's end-to-end tool, so they can be made again. With Playwright, the testing skill's `ui-checks.spec.ts` template takes them and runs the rendered checks (axe, overflow, targets, focus, motion) at the same time. If the project has no such tool yet, adding it is part of the task; rule 10 still applies, so its setup goes to the reviewer before it runs.
- **Where:** `test-results/design/<screen>-<width>-<state>.png` (keep `test-results/` git-ignored). The coordinator copies them into `.averforge/evidence/<task>/browser/` for review.
- **When they can't be taken** (no browser available, a native client): the user may waive them for the task, recorded under Waivers in `state.md`. The reviewer then judges the code and the brief, and says that the screenshots were waived.
