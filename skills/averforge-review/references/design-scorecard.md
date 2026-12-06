# Design scorecard

The design reviewer uses this to judge new screens and visual changes (review rubric check 11), and the design audit uses it on existing screens. It works from the accepted design brief (`docs/design/brief.md`), the screenshots, the UI checks in the evidence folder and the code. It is never given the builder's reasoning.

## Inputs
- **Screenshots:** each new or changed screen at 320, 768 and 1280 px, in each state it has (default, plus empty, error, loading and others the brief lists), named `<screen>-<width>-<state>.png` in `.averforge/evidence/<task>/browser/`. A waiver recorded by the user replaces them; say so in the report.
- **Static checks:** the `ui-lint` output (`averforge_check.py ui-lint`: rule IDs `UI-01`…, severity, `file:line`, waivers with reasons).
- **Rendered checks**, where the task has them: axe results, overflow and clipped text per width, target sizes, focus visibility, reduced motion, and the DOM inventory before and after.
- **The diff and the changed UI files.**

A check that didn't run is **not verified**. It is never a pass.

## Gates (each one blocks)
Check these first. Any failure makes the verdict **fail**, whatever the scores.

| Gate | Fails when |
|---|---|
| G1 Brief | There is no accepted brief, or the screen ignores it (type, colour roles, density, radius, separation, icon set, signature) |
| G2 Evidence | Screenshots are missing for a changed screen, width or state, with no recorded waiver |
| G3 Navigation | A link, route or menu item the change touches leads nowhere or to the wrong place |
| G4 Core task | The screen's main task can't be completed in the screenshots or the walk: the primary action is missing, hidden or broken |
| G5 Layout | Horizontal scrolling or clipped text at any width from 320 px up, or content hidden behind another element |
| G6 Accessibility | Any of these: a serious or critical axe violation; an unlabelled control or one named "button"; no visible focus; a keyboard trap or a control unreachable by keyboard; body text or controls below WCAG 2.2 AA contrast; targets under 24 by 24 px with no spacing exception; disabled zoom; motion with no reduced-motion handling; content that moves on its own for more than 5 s with no pause control (UI-36); anything that flashes more than three times a second (UI-37). `ui-lint` Critical findings (UI-01 to UI-03) are G6 failures |
| G7 Form states | A form lacks visible labels, field-level errors next to the field, a submitting or disabled state, or a success state |
| G8 Honest content | A testimonial, statistic, customer logo, rating or award with no recorded source (`ui-lint` UI-13 must be waived with its source, or the content removed); placeholder content (UI-11) left in |
| G9 Wiring kept | In a redesign, a link, form, field, event handler or test ID from the before-inventory is gone without the brief saying so. `n/a (new screen)` otherwise |
| G10 No regression | A visual-baseline difference nobody explained, or an existing screen the change broke |

Write each gate as `G<n> pass`, `G<n> fail: <evidence>`, or `G<n> n/a (<reason>)`.

## Ten dimensions (scored 1 to 5)
Score each from the screenshots and code. 5 means deliberate and consistent with the brief. 3 means acceptable, with notes. 1 means broken or generic. Give one line of evidence per score (a screenshot name or `file:line`).

| # | Dimension | Look for |
|---|---|---|
| 1 | Hierarchy | One thing leads on each screen; the eye goes where the task starts |
| 2 | Typography | The brief's families, scale and weights only; line length and leading readable at every width |
| 3 | Colour | Tokens only, colour carries meaning, the accent is kept for actions and focus, dark mode where the brief has it |
| 4 | Spacing and alignment | The spacing scale, a consistent rhythm, aligned edges, nothing cramped or floating |
| 5 | Layout and responsiveness | The layout suits the page's job and adapts at 320, 768 and 1280 px instead of only shrinking |
| 6 | Components and states | Every state the brief lists is designed: empty says what's missing and what to do; errors say what happened and how to recover; loading keeps the layout |
| 7 | Interaction and feedback | Hover, focus, pressed and disabled are distinct; every action gets feedback; motion has a purpose and uses the brief's durations |
| 8 | Content and copy | Specific and plain: real labels and examples, no buzzwords (UI-12), the brief's voice |
| 9 | Accessibility beyond the floor | Headings in order, landmarks, error summaries, generous targets, text that reflows at 200% |
| 10 | Brief fit and distinctiveness | The signature choice is visible, and the screen shows none of the generic-AI signs, and its layout fits its job (both in the frontend skill's design-rules reference, rules UI-20 to UI-35) |

## Verdict
- **fail:** any gate fails, or any dimension scores 1 or 2.
- **pass with notes:** every gate passes or is n/a, every dimension scores 3 or more, and there are notes.
- **pass:** every gate passes or is n/a, and every dimension scores 4 or more.

Scores never outweigh a gate. A beautiful screen that loses focus visibility fails.

## Output format
```
Verdict: pass | pass with notes | fail
Gates: G1 pass; G2 pass; G3 n/a (no navigation changed); ...
Scores: hierarchy 4, typography 4, colour 3, spacing 4, layout 3, states 2, interaction 4, content 4, accessibility 3, brief fit 4
Blocking:
- <screenshot or file:line> <problem> (<gate, dimension or UI-xx>) -> <fix> (if ignored: <what goes wrong>)
Notes:
- ...
Not verified: <checks that didn't run, or none>
Finding tags: design, plus accessibility or content when raised; or none
```

## Audit report (existing screens)
The design audit reads the same inputs for screens that already exist, and writes no code. Its report:
1. **Scope:** the screens, widths and states looked at, and the commit.
2. **Scorecard:** gates and scores per screen.
3. **Findings, ranked:** blocking gates first, then by severity (Critical, High, Medium, Advisory) and effort. Each finding has evidence, the rule, the fix and "if ignored".
4. **Not verified:** what couldn't be checked and why.

## Limitations
- The scores are a reviewer's judgement from screenshots and code, not a usability test with real users.
- `ui-lint` reads source text. It can't see computed styles, so it misses problems that only show when rendered, and its waivers are only as good as their reasons.
- Automated accessibility checks find only part of the WCAG failures. Keyboard and screen-reader behaviour still need the manual pass in the testing skill's browser-QA reference.
- Screenshots at three widths can miss problems at other widths. The rendered checks cover more.
