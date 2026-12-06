# Design brief and visual direction

A UI looks designed, rather than generated, when every screen follows one deliberate visual direction and nothing is left at a library's defaults. The design brief records that direction once, at `docs/design/brief.md`, and every screen is built and reviewed against it.

## When, and who
- **A brief is needed before the first new screen or visual change.** Small fixes inside an existing screen (a label, a bug) follow the screen's current styles.
- **The brief is its own task.** When the plan has UI work and there is no accepted brief, the coordinator makes the first UI task "design brief and tokens file". Its Files column lists `docs/design/brief.md` and the tokens file. The frontend engineer writes both and returns them. The coordinator shows the brief to the user, and on approval sets `Status: accepted` with the date. Only then are the other UI tasks delegated.
- **An existing app with no brief:** the brief records the current look (the type, colours and spacing already in use, tidied into tokens) instead of inventing a new one, unless the user asks for a redesign.
- **The user already has a brand guide, a Figma file or a design system:** the brief records it and maps it to tokens.
- **Changing an accepted brief is a decision.** Ask the user.

## Method, in order
1. **Audience and feel.**
   - Who uses it and how: all day, now and then, or a marketing visit.
   - Three words it must feel like (for example calm, dense, exact) and three it must not (playful, loud, generic).
2. **References.** Name two or three products *this audience* uses and respects. For each, write the one thing to borrow, such as table density, type hierarchy or how empty states are handled. Don't default to the products every brief names; never copy a whole brand.
3. **One signature choice.** Pick the one deliberate thing that makes this product recognisable: a typeface with character, an unexpected but fitting accent hue, a distinctive layout or data treatment. Write down why it suits the audience. Everything else stays quiet so the signature can lead.
4. **Tokens.** Decide each of these:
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

## Signs of a generic AI interface
Each sign is a design finding in review (rubric check 11).
- A component library's default theme left untouched: default font, radius and greys.
- The stock look: a system font or Inter, slate greys and an indigo or blue accent, with nothing chosen on purpose.
- Purple-to-blue gradients, glassmorphism, glowing blobs or noise used as decoration.
- Buzzword copy: "Supercharge your workflow", "Unlock the power of", "Seamless".
- Everything centred. Rows of identical cards, each with an icon, a title and two lines.
- Emoji as icons, or icons from mixed sets.
- Several accent colours, or colour with no meaning.
- Border, shadow and tinted background all on the same element.
- Low-contrast grey body text.
- Nothing leads: every element has the same visual weight.
- Placeholder content left in: "Lorem ipsum", "John Doe", "Item 1".
- Missing empty or error states, or a bare "No data".

## Template: `docs/design/brief.md`
```markdown
# Design brief
Status: proposed | accepted (YYYY-MM-DD, by <user>)
Product and audience:
Use: all day | now and then | marketing
Feel: <three words>        Not: <three words>
References: <product>, borrow <one thing>; <product>, borrow <one thing>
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
```

## Screenshots for design review
- **What:** every new or visually changed screen at 320, 768 and 1280 px, in each state the screen has: default, plus empty, error and loading where they exist.
- **How:** with the project's end-to-end tool, so they can be made again (for example Playwright's `page.screenshot({ path, fullPage: true })`). If the project has no such tool yet, adding it is part of the task; rule 10 still applies, so its setup goes to the reviewer before it runs.
- **Where:** `test-results/design/<screen>-<width>-<state>.png` (keep `test-results/` git-ignored). The coordinator copies them into `.averforge/evidence/<task>/browser/` for review.
- **When they can't be taken** (no browser available, a native client): the user may waive them for the task, recorded under Waivers in `state.md`. The reviewer then judges the code and the brief, and says that the screenshots were waived.
