# Design rules

One catalogue of UI rules with stable IDs, so a builder, `ui-lint`, the rendered checks and the design reviewer name the same thing the same way. Each rule says when breaking it is fine. A finding cites the ID: `UI-06 web/src/Card.css:12 raw colour #6b7280 -> var(--muted)`.

**Severity:**
- **Critical:** blocks. It fails `ui-lint` (exit 1) or a design-scorecard gate. Fix it, or the user waives it in `state.md`.
- **High:** a review finding that fails the change unless the code carries a waiver with a reason (`averforge-allow UI-xx: <reason>`).
- **Medium:** fix it in the same task when it's cheap; otherwise a note.
- **Advisory:** a suggestion.

**Checked by:** `ui-lint` (static, `averforge_check.py ui-lint`), `rendered` (the testing skill's `ui-checks.spec.ts`: widths 320 to 1440, axe, overflow, targets, focus, reduced motion), or `review` (the design reviewer, with the design scorecard in the averforge-review skill).

## Static rules (`ui-lint`)
| ID | Rule | Severity | Checked by | Fine when |
|---|---|---|---|---|
| UI-01 | Zoom is never disabled (`maximum-scale=1`, `user-scalable=no`) | Critical | ui-lint | Never |
| UI-02 | A removed focus outline is replaced by a `:focus-visible` style | Critical | ui-lint, rendered | The element can't take focus |
| UI-03 | Every image has `alt`; decorative images have `alt=""` | Critical | ui-lint | Never |
| UI-04 | Transitions name their properties, never `all` | High | ui-lint | Never |
| UI-05 | Animation has a `prefers-reduced-motion` rule | High | ui-lint, rendered | The animation is a spinner shown only while something loads |
| UI-06 | Colours come from tokens, not raw values | High | ui-lint | Inside the tokens file; a brand asset such as an SVG logo |
| UI-07 | Font sizes come from tokens | Medium | ui-lint | Inside the tokens file; `em` for a child of a sized parent |
| UI-08 | Spacing comes from the scale | Medium | ui-lint | 0 and 1 px; optical tweaks with a waiver |
| UI-09 | Only the font families the brief declares | Medium | ui-lint | Generic fallbacks (`system-ui`, `monospace`) |
| UI-10 | No emoji as icons or decoration | High | ui-lint | User-generated content; reactions are the feature |
| UI-11 | No placeholder content (lorem ipsum, "John Doe", "Item 1") | High | ui-lint | Test fixtures and storybook stories |
| UI-12 | No buzzword copy ("supercharge", "seamless", "unlock the power") | Medium | ui-lint | Quoting someone else |
| UI-13 | Testimonials, statistics, ratings, awards, rankings ("#1", "industry-leading") and logo walls have a recorded source ([content-rules.md](content-rules.md)) | High | ui-lint, review | Waived with the source named |

## Rendered rules (`ui-checks.spec.ts`)
| ID | Rule | Severity | Checked by | Fine when |
|---|---|---|---|---|
| UI-14 | No horizontal scrolling and no clipped text at any width from 320 px, or with text at 200% | Critical | rendered | Wide tables, code and maps scroll inside their own container |
| UI-15 | Pointer targets at least 24 by 24 px | Critical | rendered | Inline links in text; WCAG 2.5.8's spacing exception |
| UI-16 | No serious or critical axe violation (WCAG 2.2 AA), including text contrast | Critical | rendered | Never |
| UI-17 | Focus is visible on every control when tabbing, and nothing traps it | Critical | rendered, review | Never |
| UI-18 | Visual baselines change only when the task meant them to | High | rendered | The brief or task names the change |
| UI-19 | A redesign keeps every link, form, field, handler and test ID from the before-inventory | Critical | rendered, review | The brief says what was removed and why |

## Review rules (design reviewer)
| ID | Rule | Severity | Checked by | Fine when |
|---|---|---|---|---|
| UI-20 | One element leads each screen; everything else is quieter | High | review | A pure data screen where the table is the lead |
| UI-21 | The screen follows the accepted brief: type, colour roles, density, radius, separation, icon set | Critical | review | Small fixes inside an older screen follow its current styles |
| UI-22 | The layout fits the page's job ([layouts.md](layouts.md)) and isn't another page's shape by default | Medium | review | Sibling pages with the same job share a layout on purpose |
| UI-23 | Every state the component has is designed: loading, empty, error, partial, denied, offline | High | review | The state can't occur, and the reason is in the code or brief |
| UI-24 | Empty and error states say what happened and what to do next | High | review | Never |
| UI-25 | Forms: visible labels, errors next to the field, a submitting state, a success state | Critical | review, rendered | Never |
| UI-26 | Nothing works on hover only | High | review | Extra detail also reachable another way |
| UI-27 | Colour never carries meaning alone (status, errors, chart series) | High | review | Never |
| UI-28 | One accent colour for actions, links and focus; semantic colours only for meaning | Medium | review | Categorical colours in charts |
| UI-29 | Numbers in tables are right-aligned with tabular figures and units | Advisory | review | Identifiers such as order numbers |
| UI-30 | Body text lines about 45 to 75 characters | Medium | review | Tables, code and captions |
| UI-31 | One icon set at one stroke weight | Medium | review | Brand logos |
| UI-32 | Separation by one means per element: border, shadow or tint, not all three | Advisory | review | Focus and selection states |

## Motion
| ID | Rule | Severity | Checked by | Fine when |
|---|---|---|---|---|
| UI-33 | Motion has a purpose: feedback, orientation or continuity, never decoration alone | Medium | review | Marketing pages whose brief names motion as the signature |
| UI-34 | Animate `transform` and `opacity`; not width, height, top, left, margin or padding | Medium | ui-lint, review | Small elements where the layout shift is the point, with reduced motion handled |
| UI-35 | Durations and easing come from the brief's tokens (`--duration-quick`, `--duration-base`, `--ease`) | Advisory | ui-lint, review | Looping indicators such as spinners |
| UI-36 | Content that moves, scrolls or updates on its own for more than 5 s can be paused, stopped or hidden (WCAG 2.2.2) | High | review | It is the only content, such as a loading indicator |
| UI-37 | Nothing flashes more than three times in any second (WCAG 2.3.1) | Critical | review | Never |

`ui-lint` checks UI-34 and UI-35 on transitions only; animations and keyframes are left to review.

**Durations.** Quick (about 100 to 150 ms) for hover, press and toggles; base (about 200 to 300 ms) for panels, menus and dialogs; nothing used as interface feedback runs longer than about 500 ms. Exits run a little faster than entrances.

**Easing.** Ease-out for things entering or responding to the user, ease-in for things leaving, ease-in-out for moves within the screen. Linear only for spinners and progress. No bounce or elastic curves in a working interface.

**What moves.** Only `transform` and `opacity` run on the compositor without reflowing the page. Height changes (accordions) use `grid-template-rows` from `0fr` to `1fr`, or no animation. Never animate on scroll by listening to scroll events; use `IntersectionObserver` or CSS scroll-driven animations.

**Purpose.** Each motion answers one question: what changed (feedback), where did it go (orientation), or what is this connected to (continuity). Motion that answers none is decoration and goes.

**Reduced motion (UI-05).** Under `prefers-reduced-motion: reduce`, movement is removed or replaced by a short fade; it is never just slowed down. Parallax, auto-playing video and carousels stop. Spinners and progress may keep turning.

## Signs of a generic AI interface
Each sign is a design finding (the scorecard's brief-fit dimension); the IDs say which rule it breaks.
- A component library's default theme left untouched: default font, radius and greys (UI-21).
- The stock look: a system font or Inter, slate greys and an indigo or blue accent, nothing chosen on purpose (UI-21). Fine when the brief chose them and says why.
- Purple-to-blue gradients, glassmorphism, glowing blobs or noise as decoration (UI-33, UI-21).
- Buzzword copy (UI-12).
- Everything centred; rows of identical cards with an icon, a title and two lines (UI-20, UI-22). A single sign-in form may be centred.
- Emoji as icons, or icons from mixed sets (UI-10, UI-31).
- Several accent colours, or colour with no meaning (UI-28).
- Border, shadow and tinted background on the same element (UI-32).
- Low-contrast grey body text (UI-16).
- Nothing leads: every element has the same weight (UI-20).
- Placeholder content left in (UI-11).
- Missing empty or error states, or a bare "No data" (UI-23, UI-24).
