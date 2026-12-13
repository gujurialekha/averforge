# Averforge website: design system and specification

Status: **accepted** (2026-12-13, by user) and built in `website/`. Direction "Hallmark". Owner: the repository maintainer.

Companion files:
- [website/src/styles/tokens.css](website/src/styles/tokens.css): the tokens, verified with `averforge_check.py tokens-check`.
- [website/docs/design/brief.md](website/docs/design/brief.md): the accepted brief the site is checked against.

**Evidence labels** used throughout:

| Label | Meaning |
|---|---|
| **[V]** | Verified: computed style or DOM, measured 2026-12-13. |
| **[O]** | Observed in a screenshot. |
| **[E]** | Estimate. |
| **[R]** | Our recommendation. |
| **[confirm from repo]** | A value that must be read from a file outside `skills/`, which this research was not allowed to open (README, CHANGELOG, `website/`). |

Everything in sections 5–21 is **[R]** unless it is marked otherwise.

## Contents
1. [Project design vision](#1-project-design-vision)
2. [Research methodology](#2-research-methodology)
3. [Reference website analysis](#3-reference-website-analysis)
4. [Competitive comparison matrix](#4-competitive-comparison-matrix)
5. [Brand direction](#5-brand-direction)
6. [Selected visual direction](#6-selected-visual-direction)
7. [Colour palette](#7-colour-palette)
8. [Typography system](#8-typography-system)
9. [Spacing system](#9-spacing-system)
10. [Layout and grid](#10-layout-and-grid)
11. [Responsive design rules](#11-responsive-design-rules)
12. [Component specifications](#12-component-specifications)
13. [Interaction patterns and motion](#13-interaction-patterns-and-motion)
14. [Accessibility guidelines](#14-accessibility-guidelines)
15. [Page wireframes](#15-page-wireframes) (homepage, directory, skill detail, Blueprint item, docs)
16. [Dark mode](#16-dark-mode)
17. [CSS design tokens](#17-css-design-tokens)
18. [Tailwind theme configuration](#18-tailwind-theme-configuration)
19. [Component architecture](#19-component-architecture)
20. [Implementation guidelines](#20-implementation-guidelines)
21. [Design QA checklist](#21-design-qa-checklist)
22. [Research sources and evidence](#22-research-sources-and-evidence)
- [Appendix A: design brief (repo format)](#appendix-a-design-brief-repo-format)
- [Appendix B: open items](#appendix-b-open-items)

---

## 1. Project design vision

**What the site is for.** Averforge is 11 Claude skills built on one engineering Blueprint:
- an umbrella coordinator, `averforge`;
- 10 domain skills: plan, design, frontend, backend, testing, security, review, deploy, operate and compliance;
- 241 Blueprint items, each with an ID, a phase, a tier and numbered sources.

The site has three jobs, in this order:
1. **Find**: get an engineer to the right skill or Blueprint item in under three interactions.
2. **Trust**: show why each item is there (sources, phase, dependencies) and how current it is (version, review-by date). It never asks for trust through ratings or popularity.
3. **Install**: one copyable command per agent, with what happens next.

**What it must feel like:** exact, calm, workmanlike. **What it must not feel like:** hype, a template, a marketplace pretending to be bigger than it is.

**The idea in one line:** *a smith's hallmark*. Smiths stamp a small mark on finished metal to say who made it and that it meets a standard. Every Blueprint item, phase and skill on this site carries a stamped mark, a mono ID in a small bordered box. Every trust claim is a mark that links to its evidence. That single device does the identity work, the navigation work and the trust work, and it comes straight from what Averforge actually is: an ID-addressed engineering standard.

**What is new compared with the references.** Every reference shows *features*. None shows its *standard*. Averforge can show the standard itself: 241 addressable items, their dependencies and their 285 sources. The design makes the Blueprint browsable, so the proof is the content.

## 2. Research methodology

Summary only.

**What was inspected.**
- 21 pages across 13 sites, driven by Playwright (headless Chromium) at 1440 × 900 and 390 × 844: 18 with the full extraction, plus 3 docs pages measured for layout only.
- Pages include the home pages, docs and pricing of the primary references.
- uupm.cc was added because ui-ux-pro-max-skill.com is an unofficial translation site [V].

**How.** One identical script per page read:
- computed type, colour, radius, border, shadow and transition for the key elements;
- `:root` custom properties and `@media` breakpoints;
- the presence of a reduced-motion rule;
- hover style before and after a real pointer hover;
- the focus style of the first four Tab stops;
- mobile overflow and the navigation pattern.

**Repositories.** 12 GitHub repositories were verified through the GitHub REST API, and their READMEs were read for presentation patterns.

**Contrast.** Computed with the WCAG 2.x formula from the measured colours.

**This repo.** Only `skills/` was read, as instructed. `website/`, the README and the CHANGELOG were not opened; values that depend on them are marked **[confirm from repo]**.

**Not tested:** Firefox, Safari, screen readers, real devices, logged-in states.

## 3. Reference website analysis

Condensed from the measured values.

### 3.1 ponytail.dev

**Brand and palette.**
- Brand: a persona ("the lazy senior dev"), deadpan copy.
- Palette: warm black `#070606`, ink `#efe9dd`, muted `#9a9284` [V]. Only 9 custom properties [V]; a disciplined system.

**Type.** JetBrains Mono for display at 57.6 px / 800 [V], `system-ui` body at 17 / 27.2 [V].

**Structure.**
- A floating pill nav.
- Numbered left-rail section labels ("04 / HOW IT WORKS") [O].
- An interactive ladder demo: the product's logic is shown as ruled, numbered rows [O].

**Install.** Tabs per agent (`role="tab"`, `aria-selected`) [V], mono commands with a "copy" button each [V].

**Motion.** Scramble-text headings, an animated ASCII backdrop, and a visible **Pause motion** control [V]. Content is hidden until scrolled into view [O].

**Weaknesses.**
- No skip link and no `<main>` [V].
- Browser-default focus [V].
- Dimmed demo rows at 2.18–3.41:1 [V].
- The page depends on scroll reveal.

### 3.2 Snyk

**Brand and palette.**
- Enterprise dark site on `#000`, body text white at 65% (8.63:1) [V].
- A product view in a browser frame [O].
- Gradient announcement bar and gradient headline words [O].
- 52+ named brand colours [V].

**Type.** Geist, h1 64 / 700 [V].

**Buttons.** 8 px radius, 36 px tall, white fill [V]. An explicit transition property list with `cubic-bezier(0.23, 1, 0.32, 1)` [V].

**Docs.** On GitBook, with a different identity (white, purple `#441c99`) [V]. They offer an `llms.txt` link and copy buttons on code [V].

**Weaknesses.**
- Captions at 1.93:1 [V].
- The docs focus ring is 1.43:1 [V].
- Marketing and docs feel like two products.
- A consent modal covers about 20% of the first view [O].

### 3.3 CodeRabbit

**Brand and palette.**
- Dark site on `#121014` with a warm-mauve neutral ramp and **one orange accent**, defined as semantic design-system tokens ("CUI": `--text-color-cui-accent`, `--ring-color-cui-focus` …) [V]. This is the closest analogue to the Averforge brand (warm neutrals plus orange).
- Mono uppercase overline [O].

**Hero.** Split [O], with a numbered five-step tab strip over a realistic PR-review mock [O].

**Docs (Mintlify-style).**
- 288 px sticky sidebar [V], product-area tabs, a centred `Search… Ctrl K` [V].
- A **Copy page** split button [V], breadcrumb [V].
- Reading column of 673 px at 18/28 [V].

**Weaknesses.**
- White on `#ff570a` is **3.17:1** [V]. That is the same orange-on-light trap Averforge's own `#F28C28` falls into (2.3:1 on light paper).
- Tertiary text at 3.64:1 [V].
- The header is not sticky [V].

### 3.4 UI UX Pro Max (uupm.cc official; ui-ux-pro-max-skill.com unofficial)

**What it shows.**
- Supported-agent logos as pills above the h1 [O].
- One install command in a typing terminal [O].
- Stat cards ("57 UI Styles") [O].
- A GitHub star count in the header [V].

**Palette and type.** Tailwind default slate and blue [V]. Space Grotesk headings and DM Sans body [V].

**Weaknesses.**
- Gradient wordmark, radial glows and a glass header (`blur(24px)`) [V/O].
- `transition: all` [V].
- Browser-default focus and no skip link on uupm.cc [V].
- The unofficial docs overflow to **616 px at 390 px** [V].
- The unofficial site carries third-party ads [O].

### 3.5 Additional references: one borrowable thing each

| Site | Borrow | Evidence |
|---|---|---|
| anthropic.com / claude.com | A warm, finely stepped neutral ramp (`#faf9f5` → `#141413`, 21 steps) and line-length tokens (`--text-width-body: 60ch`, `--text-width-prose: 80ch`) | [V] |
| linear.app | Separation by tone and hairline, no shadows (all `--shadow-*` = none); variable weights 510/590 for quiet emphasis | [V] |
| vercel.com | Tight display tracking (−0.06 em at 64 px) as the only typographic flourish | [V] |
| stripe.com | A visible 2.67 px focus outline on every Tab stop | [V] |
| github.com | Motion tokens by intent (`--motion-duration-micro/short/medium/long`) and the search shortcut hint ("/") | [V] |
| ui.shadcn.com | Docs anatomy: sticky 288 px sidebar, "Copy Page", Previous/Next | [V] |
| tailwindcss.com | Code blocks set in IBM Plex Mono 13/24 with generous padding (20 px) | [V] |

### 3.6 Skill-ecosystem repositories

Patterns worth carrying to the site:
- **Install for many agents.** Nine of ten repos start with the Claude Code plugin pair (`/plugin marketplace add …`, `/plugin install …`), then per-agent variants.
- **List skills by workflow phase, not alphabet.** addyosmani's table per lifecycle phase; gstack's "Start with four skills … Stop there."
- **Claims with their evidence and their gaps.** gstack's dated "Measured" section ("not re-measured"); caveman's "Not measured yet"; ECC's capability matrix with limitation columns.
- **Avoid.** Badge walls, sponsor walls above the title, star-history charts, upsell tables.

## 4. Competitive comparison matrix

Primary references. Ratings are qualitative judgements **[E]** grounded in the [V]/[O] notes in §3.

| Dimension | Ponytail | Snyk | CodeRabbit | UI UX Pro Max (uupm.cc) |
|---|---|---|---|---|
| Visual identity | Strong and singular: persona, warm black, code texture | Corporate dark with gradient accents; generic-enterprise | Distinct: warm-mauve dark, orange mark, mono overlines | Generic AI aesthetic: slate, blue/orange glow, gradient text |
| Colour system | 3 tokens, disciplined; gradient text breaks it | 52+ brand colours, little discipline | Radix-style 12-step semantic scales; best system of the four | Tailwind defaults, no custom semantics |
| Typography | Mono display (JetBrains Mono 800) and system body; characterful, tiring at length | Geist 64/700; competent, interchangeable | Geist plus Hack; restrained weights | Space Grotesk plus DM Sans; fashionable, not chosen for content |
| Navigation | Floating pill, 8 anchors; no docs | Mega-menus, sticky; heavy | Clean, static (not sticky); docs nav is excellent | Glass sticky bar, ⌘K search (unofficial site) |
| Hero | Claim, lead and two CTAs beside a code portrait | Claim plus product in a browser frame | Split claim, then a numbered tab strip with a real-looking product | Agent pills, gradient title, typing terminal, stat cards |
| Content structure | Numbered sections, each proving one claim | Problem → platform → proof | Workflow steps → features → customers | Features grid → stacks → styles → premium |
| Feature presentation | Interactive demo (the ladder), benchmark charts | Screens in frames | Real-looking PR comment and diff | Stat cards, icon grids |
| Documentation UX | README only | Separate GitBook, different identity | Mintlify docs: tabs, copy page, breadcrumb, `llms.txt` | Unofficial docs site, overflows on mobile |
| Developer experience | Install in two lines, tabs per agent, copy buttons | Sales-led (book a demo) | Trial-led; CLI and IDE docs | One command up front; many agents |
| Mobile | Clean stack, menu button | Menu with `aria-expanded` | Menu button; docs adapt | uupm fine; unofficial docs overflow (616 px) |
| Interaction quality | Rich but heavy; Pause motion control | Smooth, 160 ms custom ease | Considered hover states (fill and border shift) | `transition: all`; hover not visible in computed style |
| Accessibility | No skip link, no `main`, default focus, low-contrast dim rows | Skip link and landmarks; low-alpha captions; weak docs focus | Skip link; orange CTA fails contrast; tertiary text fails | No skip link on uupm.cc; default focus |

**Opportunities none of them take:**
- The **standard itself** as browsable, addressable content.
- **Dependencies** between practices, shown as navigation.
- **Review-by dates** as a freshness signal.
- Docs and marketing with **one identity**.
- Full keyboard and focus quality on a dark *and* a light theme.

**Patterns to adopt:**
- Ponytail's numbered left-rail sections and logic-as-rows demo.
- CodeRabbit's semantic token layering, docs anatomy and "Copy page".
- Install tabs per agent.
- gstack's evidence-with-gaps.

**Patterns to reject:**
- Gradient text, glows and glass.
- Typing or scrambling text.
- Stat-card rows.
- Star counts and badge walls.
- Scroll-gated content.
- Orange fills with white text on light backgrounds.

## 5. Brand direction

| | |
|---|---|
| Audience | Senior and staff engineers, engineering managers, technical founders, AI engineers using Claude Code, Codex or any SKILL.md-reading agent; open-source contributors |
| Use | Now and then (lookup during work) plus marketing visits; docs read at length |
| Feel | exact, calm, workmanlike |
| Not | loud, playful, generic |
| Personality | A senior engineer's notebook made into a standard: it names things precisely, cites sources, and says what it doesn't know |
| Existing assets | Logo (`skills/averforge/assets/logo.svg`): tile `#1C1A17`, check stroke `#F28C28`, bar `#FFC06B` [V]. Codex brand colour `#F28C28` [V] |

**Voice.** Plain and specific, sentence case, no buzzwords (UI-12), no unsourced numbers (UI-13). Every count on the site is computed from the repository at build time.
- Example: "241 items, each with an ID, a phase and the sources behind it."
- Not: "Supercharge your AI agent with production-grade skills."

## 6. Selected visual direction

**Directions considered** (per `skills/averforge-frontend/references/design-brief.md` step 3; they differ in paper, display class and accent):

| # | Direction | Paper | Display | Accent | Verdict |
|---|---|---|---|---|---|
| 1 | **Hallmark** (custom; Workbench material, warmed) | Light and dark, warm-tinted | Archivo, expanded width (grotesque) | Forge orange (brand) | **Chosen** |
| 2 | Workbench as-is (`themes/workbench.md`) | Dark only | JetBrains Mono | Amber | Rejected. A mono display on warm black is ponytail's signature [V], so the site would read as derivative. Dark-only hurts long docs reading. Workbench's amber competes with the brand orange. |
| 3 | Editorial ledger | Light only | A serif (e.g. Source Serif 4) | Deep teal | Rejected. It drops the existing brand colours. A serif on warm paper sits next to Anthropic's own sites (anthropicSerif on `#faf9f5`) [V], which could suggest the project is an official Anthropic product. |

**Chosen: Hallmark.**
- **Material.** Warm paper and warm black (the logo's `#1C1A17` is the dark surface), neutrals tinted towards the brand rather than slate, and one forge-orange accent. Mono type for anything addressable.
- **Signature.** The hallmark stamp: a JetBrains Mono, uppercase, 12 px ID in a 1 px bordered box with a 2 px radius, used for Blueprint IDs (`API-04`), phases (`P2`), tiers (`MVP`), tags (`M`) and trust facts (`v2.1.0`, `MIT`, `REVIEW 2027-06`). It is the only decorative device on the site, and it is never decorative: every hallmark is data and most are links. Everything else stays quiet so the hallmarks lead.
- **Second identity cue: the forge block.** The install terminal is dark in both themes. It is the only dark object on a light page, as ink on paper.
- **Changed from Workbench, on purpose:**
  - added a light theme and made light the base;
  - display face changed from JetBrains Mono to Archivo expanded; mono is kept for IDs and code only;
  - accent changed from amber to brand orange, with amber kept as the dark-theme focus colour;
  - neutrals warmed from hue 250 to the logo's warm black;
  - density moved from compact to comfortable for reading, with compact kept for index rows.

## 7. Colour palette

### 7.1 Theme primitives

These names are checked by `averforge_check.py tokens-check`. HEX values are the source; the tokens file is [website/src/styles/tokens.css](website/src/styles/tokens.css).

| Token | Role | Light | Dark |
|---|---|---|---|
| `--paper` | Page background | `#FAF7F1` | `#14120F` |
| `--surface` | Panels, cards, code blocks, row hover | `#F2EDE4` | `#1C1A17` (logo tile) |
| `--raised` | Inputs, menus, popovers, dialogs | `#FFFFFF` | `#25221E` |
| `--ink` | Primary text | `#1C1A17` (logo tile) | `#F2EDE4` |
| `--muted` | Secondary text, metadata | `#5E564C` | `#ABA398` |
| `--rule` | Dividers, card borders (decorative) | `#D9D0C3` | `#3A352E` |
| `--rule-strong` | Control boundaries (inputs, checkboxes) | `#8A7F71` | `#7D7468` |
| `--accent` | Primary action, links, selection | `#A34A06` (deep forge) | `#F28C28` (brand orange) |
| `--accent-hover` | Hover/pressed accent | `#8C3F04` | `#F5A04F` |
| `--accent-ink` | Text on accent fills | `#FFFFFF` | `#1C1A17` |
| `--focus` | Focus ring | `#A34A06` | `#FFC06B` (logo amber) |
| `--success` | Meaning: passed, current | `#2F7445` | `#7CC48F` |
| `--warning` | Meaning: review due, conditional | `#8A6300` | `#E9C25A` |
| `--danger` | Meaning: error, destructive, overdue | `#B3362A` | `#F2836F` |
| `--info` | Meaning: note, neutral status | `#245F9E` | `#86B6E8` |

**Fixed in both themes:**
- **Brand constants:** `--brand-orange #F28C28`, `--brand-amber #FFC06B`, `--brand-tile #1C1A17`. Used for the logo only; never as text on light paper.
- **Terminal (forge block):** `--terminal-paper #14120F`, `--terminal-ink #F2EDE4`, `--terminal-muted #ABA398`, `--terminal-rule #3A352E`, `--terminal-accent #F28C28`, `--terminal-focus #FFC06B`.

### 7.2 Semantic aliases (the requested names)

| Alias | Points to | Alias | Points to |
|---|---|---|---|
| `--background` | `--paper` | `--primary` | `--accent` |
| `--foreground` | `--ink` | `--primary-hover` | `--accent-hover` |
| `--surface` | (primitive) | `--primary-foreground` | `--accent-ink` |
| `--surface-elevated` | `--raised` | `--secondary` / `--secondary-foreground` | `--surface` / `--ink` |
| `--border` | `--rule` | `--muted` / `--muted-foreground` | muted *text* (primitive) / `--muted` |
| `--border-strong` | `--rule-strong` | `--destructive` | `--danger` |
| `--success` `--warning` `--info` | (primitives) | `--ring` | `--focus` |

**Naming bridge to shadcn.**
- shadcn's `accent` means a *hover background*; here `--accent` is the *brand action colour*.
- shadcn's `muted` means a *muted background*; here `--muted` is *muted text*.

The Tailwind mapping in §18 resolves both: `bg-accent` and `bg-muted` become `--surface`, `text-muted-foreground` becomes `--muted`, and `bg-primary` becomes `--accent`. Components never reference primitives directly; they use the Tailwind colour names from §18.

### 7.3 Usage rules
1. **One accent** (UI-28). Primary buttons, links, the selected tab and nav marker, the focus ring (light), and the active filter count. Never for decoration, never for status.
2. **Status colours carry meaning only, and never alone** (UI-27). Always icon plus text label: "Review due", never a coloured dot alone.
3. **Separation by one means per element** (UI-32). Borders (`--rule`) on light; tonal steps plus borders on dark. Shadows only on overlays (menus, popovers, the dialog).
4. **Gradients: none.** No glass or backdrop blur except a solid sticky header (no blur needed).
5. The **brand orange never appears as text or as a fill with white text on light paper**: 2.3:1 [V-computed]. Light mode uses `--accent #A34A06`.

### 7.4 Verified contrast

`python skills/averforge/scripts/averforge_check.py tokens-check website` ran on 2026-12-13 → exit 0, "22 pairs checked (light 11, dark 11), all meet the minimum", no gamut problems. `ui-lint` on the same file: 0 findings.

| Pair (text ≥ 4.5, focus ≥ 3) | Light | Dark |
|---|---|---|
| ink / paper | 16.24 | 16.03 |
| ink / surface | 14.89 | 14.89 |
| muted / paper | 6.75 | 7.50 |
| muted / surface | 6.19 | 6.96 |
| accent / paper | 5.55 | 7.62 |
| accent-ink / accent | 5.93 | 7.08 |
| danger / paper | 5.65 | 7.35 |
| success / paper | 5.30 | 9.04 |
| warning / paper | 5.08 | 10.98 |
| focus / paper | 5.55 | 11.58 |
| focus / surface | 5.09 | 10.75 |

**Further pairs**, computed with the same formula but not covered by tokens-check:
- `info` / paper: 6.13 (light), 8.79 (dark).
- `rule-strong` against paper / surface / raised: 3.67 / 3.36 / 3.92 (light) and 4.07 / 3.78 / 3.45 (dark). All ≥ 3:1, as WCAG 1.4.11 requires for control boundaries.
- Terminal ink / terminal paper: 16.03; terminal muted: 7.50; terminal focus: 11.58.
- Syntax colours on `--surface`: all between 5.18 and 10.05.
- `--rule` is decorative (about 1.5:1), never the only boundary of a control.

### 7.5 Syntax colours (categorical)

| Token | Light (on `--surface`) | Dark (on `--surface`) |
|---|---|---|
| `--code-keyword` | `#9A4508` (5.58) | `#F0A868` (8.69) |
| `--code-string` | `#3F6E2A` (5.18) | `#A9CF8E` (9.92) |
| `--code-function` | `#1F5E94` (5.83) | `#8FC1E3` (9.02) |
| `--code-constant` | `#765700` (5.75) | `#E5C07B` (10.05) |
| `--code-comment` | `#675E53` (5.45) | `#A39B8F` (6.32) |

Use Shiki's `css-variables` theme mapped to these tokens at build time. No client-side highlighter.

### 7.6 Comparative colour table (references, verified)

| | Ponytail | Snyk | CodeRabbit | uupm.cc | **Averforge (light / dark)** |
|---|---|---|---|---|---|
| Page | `#070606` | `#000000` | `#121014` | `#0b0b10` | `#FAF7F1` / `#14120F` |
| Panel | white at 8% | `#18181b` | `#1a181d` | white at 5–8% | `#F2EDE4` / `#1C1A17` |
| Ink | `#efe9dd` | `#ffffff` | `#eeedf0` | `#f8fafc` | `#1C1A17` / `#F2EDE4` |
| Muted | `#9a9284` | white at 65% | `#b5b2b9` | `#94a3b8` | `#5E564C` / `#ABA398` |
| Border | white at 10% | white at 6–8% | `#322f37` | white at 10% | `#D9D0C3` / `#3A352E` |
| Accent | gradient | white CTA; purple `#441c99` | orange `#ff570a` (docs) | blue `#2563eb` | `#A34A06` / `#F28C28` |

## 8. Typography system

### 8.1 Families

| Role | Family | Licence | Verified |
|---|---|---|---|
| Display, headings, body, UI | **Archivo** (variable: `wght` 100–900, `wdth` 62–125%) | SIL OFL 1.1 (Omnibus-Type/Archivo `OFL.txt`) | Axes and licence fetched 2026-12-13 |
| IDs, hallmarks, overlines, code, commands, kbd | **JetBrains Mono** (variable: `wght` 100–800) | SIL OFL 1.1 (JetBrains/JetBrainsMono `OFL.txt`) | Licence fetched 2026-12-13 |

**Why Archivo.**
- It is a grotesque built for both screen and print.
- Its width axis lets one family do the display work at an expanded 112% (a sturdier, "struck" shape) and the reading work at 100%.
- It is not one of the faces that now make dev-tool sites look the same: Geist on 4 of the 13 inspected sites (Snyk, CodeRabbit, Vercel, shadcn), Inter on 2 (Linear, Tailwind) [V].

**Why JetBrains Mono.** Excellent code legibility, distinct `0/O` and `1/l/I`. It is used here only for addressable things, unlike ponytail, which uses it for headings [V].

**Loading.**
- Self-host both as WOFF2 with their licence files. Subset to Latin plus Latin Extended.
- Load with `next/font/local`, which works in a static export.
- `font-display: swap`, with a size-adjusted fallback (`system-ui`, `ui-monospace`).
- No third-party font service: it adds a request, a privacy question and a CSP entry.
- **Two families only** (UI-09).

### 8.2 Scale

Ratio 1.25 from a 16 px base. Tokens are `--type-*` (named to avoid Tailwind's `--text-*` namespace).

| Token | Size | Line height | Weight / width | Use |
|---|---|---|---|---|
| `--type-display` | clamp 36 → 61 px | `--line-tight` 1.1 | 750 / 112%, tracking −0.02em | Home hero h1 only |
| `--type-4xl` | 39 px | 1.1 | 750 / 112% | h1 on detail, directory and docs pages |
| `--type-3xl` | 31 px | 1.25 | 600 / 106% | h2 section titles |
| `--type-2xl` | 25 px | 1.25 | 600 / 100% | h3 |
| `--type-xl` | 20 px | 1.25 | 600 | h4, card titles on detail pages |
| `--type-lg` | 18 px | 1.6 | 400 | Lead paragraph |
| `--type-base` | 16 px | `--line-normal` 1.6 | 400; emphasis 600 | Body, docs prose |
| `--type-sm` | 14 px | 1.5 | 400/500 | UI labels, index-row descriptions, table cells, code blocks |
| `--type-xs` | 12 px | 1.33 | Mono 500, uppercase, tracking `--letter-overline` 0.08em | Hallmarks, overlines, kbd |

**Rules.**
- Body is never below 16 px in prose, nor below 14 px anywhere (Workbench rule). The one exception is 12 px uppercase mono for hallmarks, overlines and `kbd`: short labels, never sentences, always ≥ 4.5:1.
- Docs prose: lines of 60–75 characters, `max-width: var(--reading)` (42rem) (UI-30).
- Headings: sentence case; `text-wrap: balance` on h1–h3; `text-wrap: pretty` on paragraphs.
- Numbers in tables and counts use `font-variant-numeric: tabular-nums` (UI-29).
- Four weights only: 400 (body), 500 (UI labels, mono), 600 (h2–h4, emphasis) and 750 (display and h1). They map to `--weight-regular/medium/semibold/display`. One variable file serves all of them.
- Code: `--font-code` at 14 px / 1.6. Inline code at 0.9em in `--surface` with a 2 px radius.

### 8.3 Comparative type table (references, verified)

| | Display | Body | Mono | h1 desktop |
|---|---|---|---|---|
| Ponytail | JetBrains Mono 800 | system-ui 17/27.2 | JetBrains Mono | 57.6 px |
| Snyk | Geist 700 | Geist 16 (lead 18/300) | Geist Mono | 64 px |
| CodeRabbit | Geist 500 | Geist 16 | Hack | 44 px |
| uupm.cc | Space Grotesk 700 | DM Sans 16/24 | ui-monospace | 72 px |
| **Averforge** | Archivo 750 @112% | Archivo 16/25.6 | JetBrains Mono | 36–61 px |

## 9. Spacing system

A 4 px base (`--space-*`). Tailwind's `--spacing: 0.25rem` produces the same steps, so the `p-4` utility equals `--space-4`.

| Token | px | Typical use |
|---|---|---|
| `--space-1` | 4 | Icon-to-label gap inside hallmarks |
| `--space-2` | 8 | Gap between hallmarks; control inner gap |
| `--space-3` | 12 | Input horizontal padding; row inner padding |
| `--space-4` | 16 | Card padding (compact); paragraph spacing |
| `--space-6` | 24 | Card padding; gap between cards and rows of controls |
| `--space-8` | 32 | Gap between page regions |
| `--space-12` | 48 | Section heading to content |
| `--space-16` | 64 | Docs: h2 top margin (with `scroll-margin-top`) |
| `--space-section` | clamp 64 → 120 | Between home sections (references: 80–160 [V]) |

**Density.**
- Comfortable for prose and the home page.
- Compact for index rows (`--row-height` 44 px) and tables.
- Generous space only around the one command or claim the section is about.

## 10. Layout and grid

| Token | Value | Use |
|---|---|---|
| `--container` | 90rem (1440 px; was 75rem, see Appendix B) | Every page |
| `--container-wide` | 90rem (1440 px) | Directory (filter rail plus results) and docs (three columns) |
| `--reading` | 42rem (672 px) | Docs and detail prose column |
| `--gutter` | clamp 16 → 32 px | Page side padding |
| `--header-height` | 56 px | Sticky header (references: 45–84 [V]) |
| `--sidebar-width` | 16rem (256 px) | Docs nav, directory filters (references: 256–288 [V]) |
| `--toc-width` | 14rem (224 px) | On-page contents |

**Grid.**
- A 12-column grid inside the container, with a 24 px column gap (`--space-6`).
- Home uses an asymmetric 7/5 split for the hero (claim and install). Everything else is either one column or sidebar plus content.

**Section anatomy (home).** A left rail of 2 columns holds the section number and overline in mono (`01 / SKILLS`); content takes the other 10. Below 64rem the rail collapses into an overline above the heading. This adapts ponytail's numbered rail [O] and fits the "numbered, addressable" signature.

**Header.**
- Sticky, solid `--paper`, 1 px `--rule` bottom border, 56 px tall.
- Left: logo plus wordmark.
- Centre-left: primary nav.
- Right: search trigger (with `⌘K` / `Ctrl K` hint), GitHub, theme toggle.

**Vertical rhythm.**
- Section padding is `--space-section` top and bottom.
- A heading is followed by `--space-6` before its body and `--space-12` before a component.

## 11. Responsive design rules

**Breakpoints:** the Tailwind defaults (the most common set among the references [V]):

| Name | Min width | px |
|---|---|---|
| `sm` | 40rem | 640 |
| `md` | 48rem | 768 |
| `lg` | 64rem | 1024 |
| `xl` | 80rem | 1280 |
| `2xl` | 96rem | 1536 |

| Element | < 48rem (phone) | 48–64rem (tablet) | ≥ 64rem (desktop) |
|---|---|---|---|
| Header | Logo, search icon button, menu button; nav in a sheet (`aria-expanded`) | Same, plus wordmark | Full nav inline |
| Home hero | Claim → actions → forge block, stacked; the lead stays first | Stacked, wider | 7/5 split: claim and actions left, forge block right |
| Section rail | Overline above heading | Overline above heading | Left rail (2/12) |
| Skills index | One row per skill, hallmarks wrap under the title | Same | Row: hallmarks, name and description, facts, arrow |
| Directory | Filters in a bottom sheet ("Filters (3)") above results | Same | Filter rail (`--sidebar-width`) plus results |
| Skill detail | One column; "On this page" collapsed at the top | One column | Content plus sticky facts aside (`--toc-width`) |
| Docs | Nav in a sheet; TOC collapsed at the top | Nav sheet; TOC inline | Three columns at ≥ 80rem; TOC hidden 64–80rem |
| Tables | Scroll inside their container; first column sticky | Same | Full |
| Code and terminal | Scroll horizontally inside the block (no wrapping of commands) | Same | Same |

**Hard rules.**
- No horizontal page scroll from 320 px, nor at 200% zoom (UI-14).
- Font sizes never drop below 14 px, except the 12 px mono hallmarks and overlines (§8.2).
- On coarse pointers, touch targets are at least 44 × 44 px (`--target-min`).
- The lead element stays first at every width.

## 12. Component specifications

General rules for every component:
- tokens only, no raw values (UI-06/07/08);
- named transition properties, never `all` (UI-04);
- a `:focus-visible` ring: `outline: var(--focus-width) solid var(--ring); outline-offset: var(--focus-offset)` (UI-02, UI-17);
- every state designed (UI-23);
- Lucide icons at 1.5 px stroke, 16 px in controls and 20 px standalone (UI-31);
- no emoji (UI-10).

### 12.1 Button (shadcn `Button`)

| Variant | Fill | Text | Border | Hover | Use |
|---|---|---|---|---|---|
| `primary` | `--primary` | `--primary-foreground` | none | `--primary-hover` | One per view: "Install", "Search" |
| `secondary` | `--surface` | `--ink` | 1 px `--rule` | border `--rule-strong` | "View on GitHub", "Read the docs" |
| `ghost` | transparent | `--ink` | none | fill `--surface` | Toolbar, icon buttons |
| `link` | – | `--accent`, underline on hover | – | `--accent-hover` | Inline |
| `destructive` | `--danger` | `--accent-ink` (light: `#FFFFFF`) | – | – | Not expected on this site; defined for completeness |

**Sizes.**

| Size | Height | Padding | Text |
|---|---|---|---|
| `sm` | 32 px | 0 × 12 px | `--type-sm` |
| `md` (default) | 40 px | 0 × 16 px | `--type-sm` / 500 |
| `lg` | 48 px | 0 × 20 px | `--type-base` / 600 |
| `icon` | 40 × 40 | – | – |

On coarse pointers every size becomes at least 44 px tall.

**Shape.** `--radius-control` (6 px).

**States.**
- Hover: fill shift over `--duration-quick` with `--ease`.
- Active: fill `--accent-hover`.
- Focus-visible: ring.
- Disabled: 50% opacity, `cursor: not-allowed`, `aria-disabled`.
- Loading: label kept, a 16 px spinner replaces the leading icon, `aria-busy="true"`, width locked.

**Rules.** Labels name the outcome ("Copy command", not "Submit"). Leading icon optional; a trailing arrow only for navigation.

### 12.2 Input and select (shadcn `Input`, `Select`)

**Anatomy.**
- Height 40 px; `--raised` fill; 1 px `--rule-strong` border (≥ 3:1); radius 6 px; padding 0 × 12 px.
- Text `--type-sm`; placeholder in `--muted`. A placeholder is an example, never the label (UI-25).
- A visible `<label>` above the field, `--type-sm` / 500.

**States.**
- Hover: border `--ink` at 60%.
- Focus: ring (outline), and the border stays.
- Invalid: border `--danger`, an error message under the field with an icon (`aria-describedby`).
- Disabled: `--surface` fill.

### 12.3 Search and command palette (shadcn `Command` in `Dialog`)

**Triggers.** The header button (search icon plus "Search" plus a `kbd` hint showing `⌘K` on macOS and `Ctrl K` elsewhere), the `/` key and `⌘/Ctrl K`. The 404 page has an inline search field that opens the same palette with the typed text. The home hero has none: next to the header button it was the same control twice on one screen.

**Index.** Built at build time from `skills/` (see §19): 11 skills, 241 Blueprint items, UI rules UI-01…37 and reference documents. That is roughly 300 entries.

**Matching.**
- Prefix match on IDs (`api-0` → API-01…13).
- Substring match on titles and statements.
- Rank order: exact ID, then title start, then words.

At about 300 entries no search library is needed. If shadcn's `Command` (cmdk) is already in the project, use it; otherwise use a native `<dialog>` with a `role="combobox"` input and a `role="listbox"`.

**Result row** (44 px):
- type hallmark (`SKILL`, `ITEM`, `RULE`, `DOC`);
- ID in mono, for items and rules;
- title, truncated to one line;
- right side: owning skill in `--muted`.

Groups are headed by type. Arrow keys move, Enter opens, Esc closes and returns focus to the trigger.

**States.**
- Empty query: recent searches (localStorage) plus "Browse all 241 items".
- No results: "No skills or items match 'xyz'." with "Search the docs instead" and "Clear search".
- Loading the index (first open): skeleton rows, only if it takes over 300 ms.

### 12.4 Hallmark (signature) and badge (shadcn `Badge`, customised)

**Anatomy.**
- Inline-flex, height 20 px, padding 0 × 6 px.
- 1 px border `--rule-strong`, radius `--radius-hallmark` (2 px), transparent fill.
- Text `--font-code` `--type-xs` / 500, uppercase, tracking 0.04em, colour `--ink`.

**Variants.**

| Variant | Example | Style |
|---|---|---|
| `id` | `API-04` | Default |
| `phase` | `P2` | Default; the phase name is in `title` and the accessible name ("Phase 2: Build") |
| `tier` | `MVP` / `ENT` | Default |
| `tag` | `MANDATORY` / `SITUATIONAL` / `OPTIONAL` / `VARIES` | Default. The Blueprint defines M mandatory, S situational (mandatory once its trigger applies), O optional; a situational item shows its trigger on the detail page |
| `review tier` | `REVIEW TIER HIGH` | Text only, the same for every tier: a review tier is not a warning |
| `fact` | `v2.1.0`, `MIT`, `REVIEW 2027-06` | Default; the review fact switches to `--warning` text plus an icon within 60 days, and to `--danger` when overdue |
| `type` | `SKILL`, `ITEM` | `--surface` fill, no border |

**Rules.**
- When it links, the whole hallmark is the target (24 × 24 minimum via padding or spacing, UI-15). Hover sets the border to `--accent`.
- Hallmarks never use the accent fill.
- At most 5 per row; more collapse into "+3".

### 12.5 Card (shadcn `Card`)

**Use only for parallel items with the same parts** (layouts rule "no card rows by default"): collections and docs landing tiles.

**Anatomy.** `--surface` fill on light, or `--paper` with a 1 px `--rule` border on dark (one separation means). Radius `--radius-panel` (10 px); padding `--space-6`.

**Interactive cards.**
- The whole card is one link; the title is the anchor text, stretched with `::after`.
- Hover: border `--rule-strong`. No lift and no shadow.

### 12.6 Skill index row and skill card

**Index row** is the default skill presentation (home and directory): a ruled list, like a table of contents.

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│ [API][DATA][DOC][INT][SAAS]  averforge-backend                 RISK MEDIUM  49 items  → │
│                          REST/HTTP API, SQL database, multi-tenancy, billing…          │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

**Anatomy.**
- Area hallmarks (the Blueprint areas the skill owns).
- Name in `--type-base` / 600 (mono is not used for skill names; mono is for IDs).
- Description: one line, clamped, in `--muted` `--type-sm`.
- Facts on the right: the risk hallmark and the item count (tabular figures).
- Chevron.

**Size and states.**
- Height ≥ 64 px. Row separation is a 1 px `--rule` top border; no card.
- Hover: `--surface` fill and an accent chevron.
- Focus: the ring wraps the row.

**The umbrella `averforge` row** comes first. It is labelled "Coordinator. Uses all ten skills" and has a 3 px `--accent` left bar; this is the only accent on the row list.

**Skills that own no Blueprint items.** `averforge` and `averforge-review` own none [V]: review holds the rubric, scorecard and checklists. For these, the facts column shows "Coordinates all 241 items" or the reference-document count ("5 checklists") instead of "0 items".

**Counts on 2026-12-13** [V], computed from the reference tables; they sum to 241:

| Skill | Items | Skill | Items |
|---|---|---|---|
| operate | 52 | frontend | 12 |
| backend | 49 | compliance | 12 |
| deploy | 47 | plan | 10 |
| security | 28 | testing | 10 |
| design | 21 | review, averforge | 0 |

**Fields, and where each comes from** (all real, all from `skills/`):

| Field | Source | Shown on |
|---|---|---|
| Name | SKILL.md `name` | Row, card, detail |
| Description | SKILL.md `description`; first sentence on rows, full text on detail | Row, detail |
| Areas | ID prefixes of the tables in `references/` | Row, detail |
| Item count | Rows in those tables | Row, detail |
| Version | `metadata.version` | Detail facts |
| Review tier | `metadata.risk-tier` | Row, detail |
| Next review due | `metadata.review-by` | Detail facts |
| Licence | `license` | Detail facts |
| Compatibility / agents | `compatibility`; `agents/openai.yaml` for the umbrella | Detail ("Works with") |
| Repository link | `plugin.json` `repository` plus path | Detail |
| Install command | README **[confirm from repo]** | Detail, home |
| Last updated | Git log or CHANGELOG at build **[confirm from repo]** | Detail; directory sort |

**Never shown:** stars, downloads, ratings, "verified" or "popular" badges. None of these has a recorded source (UI-13).

### 12.7 Tabs (shadcn `Tabs`)

**Anatomy.**
- Text tabs: 40 px tall, padding 0 × 12 px, `--type-sm` / 500, `--muted`.
- Selected: `--ink` with a 2 px `--accent` underline (CodeRabbit and ponytail use the same underline pattern [V/O]).
- The tablist has a 1 px `--rule` bottom border.

**Behaviour.**
- Arrow keys move between tabs and Home/End jump; activation is automatic for content tabs and manual for install tabs.
- `aria-selected`, `aria-controls`, and panels with `tabindex="0"`.
- Install tabs remember the chosen agent in localStorage, and every install block on the site follows that choice.

### 12.8 Navigation header

- **Nav items** (desktop): `Skills`, `Blueprint`, `Collections`, `Docs`. `--type-sm` / 500, 40 px targets, `--muted` → `--ink` on hover.
- **Current page:** `--ink` plus `aria-current="page"` plus a 2 px accent underline aligned to the header's bottom border.
- **IA adaptation:** the brief's "Categories" becomes **Blueprint**. With 11 skills, categories of skills would just repeat the skills; the 25 Blueprint areas are the real categories.
- **Right side:** search trigger (secondary button style, 200 px wide on desktop, icon-only on mobile), GitHub (icon plus "GitHub" label on desktop, `aria-label` on mobile), theme toggle (icon button, `aria-label="Switch to dark theme"`, cycling system → light → dark with a menu).
- **Mobile:** a menu button opens a `Sheet` from the right with the same items in a list, 48 px rows. Focus is trapped while it is open and returns to the button on close.
- **Skip link:** the first focusable element. "Skip to content", visible on focus, targets `<main id="content">`.

### 12.9 Sidebar (docs and directory filters)

**Anatomy.**
- `--sidebar-width`, sticky at `top: calc(var(--header-height) + var(--space-6))`, scrolls on its own.
- Group label: mono `--type-xs` uppercase, `--muted`.
- Items: `--type-sm`, 32 px tall, padding 0 × 12 px.
- Current item: `--ink` / 600 with a 2 px `--accent` left bar and `aria-current="page"`. No wash fill.
- Nested groups use `<details>`/`<summary>` (native disclosure).

**Mobile.** The sidebar becomes a `Sheet` triggered by a "Menu" button under the header ("Docs menu").

### 12.10 Code block (docs)

**Anatomy.**
- `--surface` fill; 1 px `--rule` border on dark only; radius `--radius-panel`.
- Padding 16 × 20 px; `--font-code` 14 / 1.6.
- Horizontal scroll, no wrap. The scroll container has `tabindex="0"`, a `role="region"` and an `aria-label` naming the language, so keyboard users can scroll it.

**Header row** (optional): file name or language in mono `--type-xs` `--muted` on the left; Copy button on the right.

**Copy button.**
- Ghost icon button, 32 × 32 (44 on coarse pointers), Lucide `copy`.
- `aria-label="Copy code"`.
- On success the icon swaps to `check` and the label to "Copied" for 2 s, in place, announced through a visually hidden `aria-live="polite"` region (Workbench rule: confirm in place, not as a toast).
- On failure (clipboard blocked): "Couldn't copy. Select the text and press Ctrl C."

Line numbers are off by default. Highlighted lines get a `--raised` background plus a 2 px left bar in `--accent`.

### 12.11 Terminal / forge block (signature; install commands)

**Anatomy.**
- `--terminal-paper` in both themes, 1 px `--terminal-rule` border, radius `--radius-panel`.
- Top bar: agent tabs in `--terminal-muted`; the selected tab in `--terminal-ink` with a 2 px `--terminal-accent` underline. That token is brand orange `#F28C28` in both themes, 7.62:1 on the terminal; the light-theme `--accent` would be only 3.15:1 there.
- Commands: one per line, `--font-code` 14–15 px.
- The prompt `$` or `>` is drawn with CSS `::before` in `--terminal-muted`, so it isn't selected or copied (Workbench rule).
- Focus inside the block uses `--terminal-focus`.

**Per command:** a Copy button. **Per block:** "Copy all" when there are two or more lines.

**Below the block:** one line, "What happens next: …", in `--muted` (gstack and addyosmani explain next steps [O]).

**Content.** The commands come from a data file populated from the README **[confirm from repo]**. Never invent them.

**Tabs (verified that support exists):**
- `Claude Code`: a plugin manifest exists, `.claude-plugin/plugin.json` [V].
- `Codex`: `agents/openai.yaml` exists [V].
- `Other agents`: "Any agent that reads SKILL.md (agentskills.io)" [V].

**Not allowed.** No typing animation, no fake window dots, no glow.

### 12.12 Tables (Blueprint item lists)

**Anatomy.**
- Header row: mono `--type-xs` uppercase, `--muted`, 1 px `--rule-strong` bottom border.
- Rows: `--row-height` 44 px, `--type-sm`, 1 px `--rule` separators. Zebra striping is off.

**Columns for an item list:** ID (hallmark link), Item (statement, two-line clamp, full text on the detail page), Tag, Tier, Phase, Depends on (hallmark links). Counts are right-aligned with tabular figures (UI-29).

**Behaviour.**
- Sortable headers are buttons with `aria-sort`.
- Wide tables scroll inside a `role="region"` container with `tabindex="0"`; the first column is sticky (layouts.md responsive rule).

### 12.13 Modal dialog (shadcn `Dialog`)

**Anatomy.**
- Native `<dialog>` semantics via Radix.
- `--raised` fill, radius `--radius-panel`, `--shadow-dialog`, max-width 40rem.
- Backdrop `--ink` at 40% (light) or black at 60% (dark).

**Behaviour.**
- Title in an `h2` (`--type-xl`).
- Focus moves to the first field, or the dialog itself; it is trapped while open and returns to the trigger on close. Esc closes.
- Enter: 200 ms opacity plus a 4 px translateY with `--ease`. Exit: 150 ms with `--ease-exit`.

**Use.** Only for the search palette and keyboard-shortcut help (`?`).

### 12.14 Dropdown menu (shadcn `DropdownMenu`)

**Anatomy.**
- `--raised` fill, 1 px `--rule` border, `--shadow-overlay`, radius `--radius-control`, padding 4 px.
- Items 36 px tall, padding 0 × 8 px, `--type-sm`. Hover or highlight: `--surface` fill.

**Behaviour.** Roving focus with arrows; type-ahead; Esc closes. **Use:** the theme menu and "Copy page" options.

### 12.15 Tooltip (shadcn `Tooltip`)

**Anatomy.** `--ink` fill with `--paper` text (inverted), `--type-xs`, radius 4 px, max-width 20rem.

**Behaviour.**
- Shows on hover after 300 ms and on focus immediately; Esc dismisses (WCAG 1.4.13).
- It only *repeats* information that is also reachable another way: the phase name and the situational trigger, both also on the detail page (UI-26).
- Never on touch-only controls.

### 12.16 Alert / callout

**Anatomy.**
- `--surface` fill, a 3 px left border in the status colour, radius `--radius-control`, padding `--space-4`.
- Lucide icon (`info`, `circle-check`, `triangle-alert`, `octagon-alert`) in the status colour.
- A bold label word ("Note", "Passed", "Review due", "Error") plus text in `--ink`. Colour is never alone (UI-27).

**Variants:** `info`, `success`, `warning`, `danger`. Docs use `info` ("Note") and `warning` ("Caution") only.

### 12.17 Toast (shadcn `Sonner`)

**Rare.** Only for events with no on-screen location, such as "Search index updated; reload to see new items" after a deploy.

**Anatomy.**
- Bottom-right on desktop, bottom on phones.
- `--raised` fill, 1 px `--rule`, `--shadow-overlay`.
- `role="status"`; 6 s; pauses on hover and focus; has a close button.

Copy confirmations are **not** toasts (§12.10).

### 12.18 Filters (directory)

**Groups.** Each group is a `<fieldset>` with a `<legend>` (mono overline). Options are checkboxes (`--rule-strong` boundary, 16 × 16 box in a 32 px row) with labels and counts in `--muted`, using tabular figures.

**Groups and their real data:**

| Group | Options | Count |
|---|---|---|
| Type | Skill, Blueprint item, UI rule, Reference doc | 4 |
| Skill | One per skill | 11 |
| Area | API, ARCH, … | 25, collapsed after 8 with "Show all 25" |
| Phase | P0 Discover … P6 Operate and scale | 7 |
| Tier | MVP, Enterprise | 2 |
| Requirement | Mandatory, Situational, Optional, Varies (by tier) | 4 |
| Review tier | High, Medium, Low (skills only) | 3 |

**Deliberately omitted, with a note at the bottom of the rail** ("Why no language filter?"):
- Programming language, framework and platform: the skills are stack-agnostic, and nothing in `skills/` tags them by language.
- Supported agent: every skill states the same compatibility.
- Maintenance status: all are at v2.1.0 with review-by dates. The review-by fact is shown instead.

Add these filters only when the data exists.

**Behaviour.**
- Changes apply immediately, and the result count is announced (`aria-live="polite"`: "38 results").
- State lives in the URL query (`?area=API&phase=P2`) so links can be pasted into tickets (Workbench rule).
- Active filters show as removable chips above the results, plus "Clear all".
- On mobile, a "Filters (n)" button opens a bottom `Sheet` with "Show 38 results".

### 12.19 Pagination

Results are rendered in full: at most 300 rows, as ruled rows, virtualisation not needed. A long list gets a "Back to top" link. Pagination exists only in the docs, as Previous/Next (§15.5): two `secondary` link-buttons with the direction, plus the page title ("Next: Install for Codex").

### 12.20 Breadcrumbs

`nav aria-label="Breadcrumb"` with an `ol`, `--type-sm` `--muted`, and `/` separators drawn with CSS (`aria-hidden`). The current page is in `--ink` with `aria-current="page"`. Example: `Skills / averforge-backend / API-04`.

### 12.21 Table of contents ("On this page")

**Anatomy.** Mono overline, then h2 and h3 links in `--type-sm`, `--muted`. The current section is shown in `--ink` with a 2 px accent left bar.

**Behaviour.**
- The current section is tracked with `IntersectionObserver`, not scroll listeners (design-rules motion).
- Every heading has an anchor and `scroll-margin-top: calc(var(--header-height) + var(--space-4))`.

### 12.22 Empty, error and loading states

Each state says what happened and what to do next (UI-24, content-rules).

| Where | State | Copy | Action |
|---|---|---|---|
| Directory | No results | "No items match these filters." Suggest the filter to drop: "Removing *Tier: Enterprise* shows 12 results." | "Clear all filters" |
| Search | No results | "No skills or items match 'xyz'." | "Search the docs" |
| Any page | 404 | "There is no page at this address. It may have moved in v2.1.0." | Search field plus "Go to skills" |
| Copy | Clipboard blocked | "Couldn't copy. Select the text and press Ctrl C." | – |
| Collections | First run (future) | "Collections group skills for one job. The first ones are listed by phase below." | – |
| Community | Future slot | "Contributions open through GitHub. See the contribution guide." | Links only; no avatars or counts |

**Loading.** The site is a static export, so pages need no loading state. The search index loads on first open; if it takes over 300 ms, show three skeleton rows.

### 12.23 Skeleton

`--surface` blocks at the real row and line sizes, radius 2 px. No shimmer animation: a static block, or under motion-OK a 1.2 s opacity pulse between 100% and 60%. It is removed by `prefers-reduced-motion`.

## 13. Interaction patterns and motion

**Motion has a purpose or it goes** (UI-33). Durations come from the tokens; only `transform` and `opacity` animate (UI-34).

| Interaction | Property | Duration / easing |
|---|---|---|
| Hover and press on controls and rows | `background-color, border-color, color` | `--duration-quick` 120 ms, `--ease` |
| Menus, popovers, tooltips (enter / exit) | `opacity, transform` (4 px) | `--duration-base` 200 ms `--ease` / 150 ms `--ease-exit` |
| Dialog and sheet | `opacity, transform` | 200 ms enter, 150 ms exit |
| Tab underline | `transform` (translateX, scaleX) | 200 ms `--ease` |
| Copy → Copied | Icon swap, no motion | Instant; reverts after 2 s |
| Theme switch | None (no colour transition, to avoid a flash of mixed colours) | – |
| Disclosure (`details`) | `grid-template-rows` 0fr → 1fr | 200 ms; off under reduced motion |

**Not used:**
- scroll-triggered reveals (ponytail and Anthropic hide content until scrolled [O]; that breaks print, find-in-page and fast scanning);
- parallax;
- typing or scrambling text;
- auto-playing carousels;
- hover lift;
- page-transition animations.

**Reduced motion.** The tokens file sets both durations to 0 ms under `prefers-reduced-motion: reduce`, and the skeleton pulse stops. No content moves on its own, so no pause control is needed (unlike ponytail, which needs one [V]).

**Keyboard.**

| Key | Action |
|---|---|
| `/` or `⌘K` / `Ctrl K` | Search |
| `?` | Shortcut help dialog |
| `g s` | Skills |
| `g b` | Blueprint |
| `g d` | Docs |
| `[` / `]` | Previous / next doc page |

Shortcuts are off while focus is in a text field. They are listed in the `?` dialog.

**Copy actions** confirm in place. **Links** to external sites open in the same tab and show a Lucide `arrow-up-right` icon (12 px) with a visually hidden "(external)".

**Sticky header.** Solid `--paper`, so no blur. When the page has scrolled more than 8 px, the bottom border changes from transparent to `--rule` (via `IntersectionObserver` on a sentinel, not a scroll listener).

## 14. Accessibility guidelines

Target: **WCAG 2.2 AA**, checked by `averforge-frontend`'s rules UI-01…UI-37.

| Area | Requirement |
|---|---|
| Contrast | Text ≥ 4.5:1 (all token pairs verified, §7.4). Large text ≥ 3:1. Control boundaries and focus ≥ 3:1. Status is never colour alone (UI-27) |
| Focus | 2 px solid `--ring`, offset 2 px, on every interactive element via `:focus-visible` (UI-02). Never removed without a replacement. Not obscured by the sticky header (WCAG 2.4.11): `scroll-padding-top: calc(var(--header-height) + var(--space-4))` on `html` |
| Keyboard | Everything reachable and operable; no traps (UI-17). Tab order follows visual order. Tabs, menus, the palette and the dialog follow the WAI-ARIA APG patterns (Radix provides them) |
| Skip link | First focusable element; targets `<main id="content" tabindex="-1">` |
| Semantics | One `h1` per page and no skipped heading levels. Landmarks: `header`, `nav` (labelled: "Main", "Docs", "Breadcrumb", "On this page"), `main`, `aside` (facts), `footer`. Lists are `ul`/`ol`; ID lists are `dl` where they pair term and value |
| Names | Icon buttons have an `aria-label` (Search, Copy code, Switch theme, Open menu). Hallmarks have readable accessible names ("Phase 2: Build", "Tier: MVP", "Must"). Links say where they go (no "here") |
| Live regions | One polite region for "Copied", result counts and "Theme set to dark" |
| Targets | ≥ 24 × 24 px everywhere (UI-15, WCAG 2.5.8); 44 × 44 on coarse pointers |
| Zoom and reflow | No disabled zoom (UI-01). Reflows at 320 px and at 200% text (UI-14). Wide tables and code scroll in focusable regions |
| Motion | §13; no flashing (UI-37) |
| Language | `<html lang="en">`; code blocks have `translate="no"` |
| Images | Logo `alt="Averforge"`; decorative SVG `aria-hidden="true"` (UI-03). Diagrams have a text equivalent (the phase strip is real HTML, not an image) |
| Forms | The search field has a visible or `aria-label` label and results announced; filter fieldsets have legends |
| Forced colours | Under `@media (forced-colors: active)`, hallmark borders use `CanvasText` and the focus ring uses `Highlight`; no information is carried by background colour alone |

## 15. Page wireframes

Each page states its job and layout fingerprint (`skills/averforge-frontend/references/layouts.md`).

### 15.1 Homepage

**Fingerprint:** `L1 claim and proof; lead: claim + install; grid: asymmetric 7/5, then rail + content; separation: rules and space; action: top, repeated at end; imagery: type only + the forge block`

```
┌ HEADER (sticky 56) ─────────────────────────────────────────────────────────────────────┐
│ [logo] Averforge   Skills  Blueprint  Collections  Docs      [ Search…  ⌘K ] [GitHub] [◐] │
└──────────────────────────────────────────────────────────────────────────────────────────┘
 HERO (7/5)
 AVERFORGE BLUEPRINT · v2.1.0  (mono overline, facts computed at build)
 Plan, build, deploy and run a web app,          ┌ FORGE BLOCK (dark in both themes) ───┐
 with safety gates.            (display, 112%)   │ Claude Code │ Codex │ Other agents    │
                                                 │ $ {install.claudeCode[0]}   [copy]   │
 Eleven Claude skills on one 241-item            │ $ {install.claudeCode[1]}   [copy]   │
 engineering Blueprint. Every item has an ID,    └──────────────────────────────────────┘
 a phase and the sources behind it.              What happens next: {install.next}
 [ Search 11 skills and 241 items…        / ]
 [Install]  [Read the docs]

 PROOF LINE (one row of hallmarks, mono, links)
 [11 SKILLS] [241 ITEMS] [25 AREAS] [7 PHASES] [285 SOURCES] [MIT]
─────────────────────────────────────────────────────────────────────────────────────────── rule
 01        The eleven skills                                              [View directory →]
 SKILLS    ┃ averforge   Coordinator. Uses all ten skills…      REVIEW TIER HIGH   all 241     →
           │ [DISC] averforge-plan    Product discovery, PRD…   RISK LOW    10 items    →
           │ [ARCH][DOC][STACK] averforge-design   …            RISK LOW    21 items    →
           │ … (ruled index rows, §12.6; order follows the lifecycle, not the alphabet)
─────────────────────────────────────────────────────────────────────────────────────────── rule
 02        From idea to production
 PHASES    P0 Discover → P1 Foundation → P2 Build → P3 Harden → P4 Launch-ready → P5 Launch → P6 Operate
           Each step: phase hallmark, name, goal (one line), item count, "Gate: …" in muted, link to
           the directory filtered by that phase. Desktop: 7 columns ruled; phone: vertical list.
─────────────────────────────────────────────────────────────────────────────────────────── rule
 03        One item, end to end   (the "specimen": a real item rendered in full)
 SPECIMEN  [API-04] Errors as RFC 9457 Problem Details. No internals in responses
           [MANDATORY] [MVP] [P2]   Depends on [API-01]   Required by [ … computed … ]
           Sources: 48, 95 → titles and links from sources.md
           Owned by averforge-backend → "See all 13 API items"
─────────────────────────────────────────────────────────────────────────────────────────── rule
 04        Browse by area
 AREAS     Grid of 25 area hallmarks with counts: [API 13] [ARCH 11] [CICD 8] …  (5 × 5, links)
─────────────────────────────────────────────────────────────────────────────────────────── rule
 05        Install           Forge block (full) with per-agent tabs + "What happens next" steps
 INSTALL   + requirements: "Python 3 for the checks in averforge-frontend and the coordinator"
─────────────────────────────────────────────────────────────────────────────────────────── rule
 06        How quality is kept    (methodology, plain text + hallmarks, no scores)
 QUALITY   Sourced · Reviewed by a date · Risk-tiered · Checked by scripts · Versioned
           + "What we don't claim": no usage stats, no ratings, no third-party certification
─────────────────────────────────────────────────────────────────────────────────────────── rule
 07        Recently updated    (L6 rows from CHANGELOG/git at build [confirm from repo])
 CHANGES   2.1.0  {date}  {summary}   → changelog
─────────────────────────────────────────────────────────────────────────────────────────── rule
 08        Contribute     "Issues and pull requests on GitHub. Read the contribution guide first."
           [Contribution guide] [Open an issue]      (no avatars, no counts)
 END CTA   Search field again + [Install]
┌ FOOTER ──────────────────────────────────────────────────────────────────────────────────┐
│ [logo] Averforge — MIT licence · v2.1.0   Skills · Blueprint · Docs · Changelog · GitHub    │
│ Sources (285) · llms.txt · Theme: System/Light/Dark                                         │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

**How the requested sections map to real content:**

| Requested section | Becomes |
|---|---|
| Featured skills | §01, with the coordinator first |
| Popular categories | §04, "Browse by area". There is no popularity data, so it is not called "popular" |
| Production-grade collections | §02 phases, plus the Collections page |
| Recommended workflows | §02, the P0–P6 sequence with gates |
| Community | §08, a future slot without fabricated activity |

**Notes.**
- The h1 adapts the verified Codex short description ("Plan, build, deploy and run any web app, with safety gates").
- Item counts per skill are computed at build. The numbers in the sketch are the real counts on 2026-12-13 (§12.6).

### 15.2 Skills directory (`/skills`, also `/blueprint`)

**Fingerprint:** `L6 index list + filters (Find job); lead: search + results; grid: sidebar 256 + results; separation: rules; action: inline per row; imagery: type only`

```
 Skills / Blueprint                                   (breadcrumb)
 Directory                                           (h1, --type-4xl)
 Search the 11 skills and 241 Blueprint items. Filter by phase, area and tier.
┌ FILTERS (256, sticky) ┐  [ Search…                                    ]  Sort: [Lifecycle ▾]
│ TYPE                  │  38 results · Area: API ✕ · Phase: P2 ✕ · Clear all
│ ☑ Blueprint item 241  │  ─────────────────────────────────────────────────────────────
│ ☐ Skill 11            │  [API-03] Schema validation at every trust boundary…   [M][MVP][P2] →
│ SKILL                 │  [API-04] Errors as RFC 9457 Problem Details…           [M][MVP][P2] →
│ ☐ averforge-backend 49│  [API-05] Idempotency keys on retried unsafe ops…       [M][MVP][P2] →
│ AREA                  │   … ruled rows, 44–64 px, owning skill in muted under the title
│ ☑ API 13 ☐ ARCH 11 …  │
│ PHASE  ☑ P2 Build 82  │
│ TIER   ☐ MVP ☐ ENT    │
│ REQUIREMENT ☐ Must …  │
│ RISK (skills)         │
│ Why no language       │
│ filter? →             │
└───────────────────────┘
```

**Sort options:** Lifecycle (phase, then ID; default), ID, Area, Recently updated **[confirm from repo]**.

**Skill results** render as the skill index row (§12.6); **item results** as item rows.

On ≥ 80rem the page may show **A3 list and detail**: the selected item's detail in a right pane, with the URL updated. Below that, a row opens the item page.

### 15.3 Skill detail (`/skills/averforge-backend`)

**Fingerprint:** `D2 reference page; lead: name + what it covers + install; grid: content (reading) + facts aside; separation: rules; action: top (install); imagery: type only`

```
 Skills / averforge-backend
 averforge-backend                                         ┌ FACTS (aside, sticky) ───────┐
 Backend engineering, REST/HTTP API, SQL database,         │ [v2.1.0] [MIT] [RISK MEDIUM] │
 multi-tenancy, billing and integration rules.             │ NEXT REVIEW DUE 2027-06-30   │
 [API][DATA][DOC][INT][SAAS]                                │ Works with: any agent that   │
 ┌ FORGE BLOCK: Claude Code │ Codex │ Other agents ┐        │ reads SKILL.md (agentskills) │
 │ $ {install…}                           [copy]  │        │ Requires: nothing extra      │
 └────────────────────────────────────────────────┘        │ Source: skills/averforge-…   │
 On this page: Overview · Use when · Items · References    │ Changelog →                  │
 ── Overview         (full SKILL.md description)           └──────────────────────────────┘
 ── Use when / Not for  (from the description's "Use when…" and "Not for…" sentences)
 ── Blueprint items (49)  table §12.12 grouped by area, with Tag/Tier/Phase/Depends on
 ── Reference documents   list of references/*.md with one-line purpose → docs pages
 ── Requirements and configuration   (compatibility text; dependencies from plugin.json)
 ── Changelog   (entries that touch this skill [confirm from repo])
 ── Related skills   (skills whose items this skill's items depend on: computed from Dep)
 [← Previous skill]                                                     [Next skill →]
```

The **Use when / Not for** content is real: the descriptions already contain these sentences, for example averforge-review's "Use when reviewing a git diff…", and averforge-frontend's "Not for reviewing a finished diff (averforge-review)…".

### 15.4 Blueprint item (`/blueprint/API-04`)

**Fingerprint:** `D2 reference page; lead: ID + statement; grid: reading column + facts aside; separation: rules; action: none (links); imagery: type only`

```
 Blueprint / API / API-04
 [API-04]  (large hallmark, 16 px mono)
 Errors as RFC 9457 Problem Details. No internals in responses   (h1, --type-4xl, balance)
 [MANDATORY] [MVP] [P2 BUILD]    Owned by averforge-backend →
 ── Detail          (the "# Detail" section of the reference file for this item)
 ── Depends on      [API-01] Contract first (OpenAPI 3.1/3.2)…
 ── Required by     (reverse of Dep, computed at build)
 ── Sources         48. {title}. {publisher}, {date}. ↗   95. …   (from sources.md)
 ── In phase P2     "Gate to exit: …" + link to all 82 P2 items
 [← API-03]                                                              [API-05 →]
```

### 15.5 Documentation (`/docs/...`)

**Fingerprint:** `D1 docs three-column; lead: task + first command; grid: sidebar 256 / reading 672 / TOC 224; separation: rules; action: copyable code; imagery: type only`

```
┌ HEADER ───────────────────────────────────────────────────────────────────────────────────┐
├ DOCS NAV (256) ┬ CONTENT (max 42rem) ───────────────────────────────┬ ON THIS PAGE (224) ┤
│ GET STARTED    │ Docs / Get started / Install                       │ ON THIS PAGE       │
│ ▸ Install      │ Install                         [Copy page ▾]      │ ┃ Claude Code      │
│   Quickstart   │ Lead: what you'll have at the end, in one line.    │   Codex            │
│ CONCEPTS       │ ## Claude Code                                     │   Other agents     │
│   Blueprint    │ [forge block]                                      │   Verify           │
│   Phases/gates │ ## Verify                                          │                    │
│   Roles        │ Code block + "What you should see"                 │ Edit on GitHub ↗   │
│ SKILLS (11)    │ > Note callout                                     │                    │
│ REFERENCE      │ [← Previous: Overview]          [Next: Quickstart →]│                    │
│   UI rules     │                                                    │                    │
│   Checkers     │                                                    │                    │
└────────────────┴────────────────────────────────────────────────────┴────────────────────┘
```

**"Copy page"** (CodeRabbit and shadcn pattern [V]) copies the page as Markdown. Its menu has "Open as Markdown" and "Copy link".

**Also publish `/llms.txt`**, listing every docs and skill page (CodeRabbit and Snyk docs pattern [V]). For a skills repository the readers include agents.

**Docs IA** follows Diátaxis, which is source 14 in the Blueprint's own sources.md:
- Get started: tutorials;
- How-to: tasks;
- Concepts: explanation;
- Reference: skills, Blueprint, UI rules, checkers.

**Below 80rem** the TOC moves to a collapsed "On this page" above the content. **Below 64rem** the nav moves to a "Docs menu" sheet.

### 15.6 Collections (`/collections`)

**Fingerprint:** `L5-lite grid of parallel cards; lead: the collections; separation: cards; action: inline`

**Collections are derived from data, not invented:**
- **one per phase (7):** the skills that own items in that phase, the item count and the gate;
- **one per tier (2):** MVP and Enterprise.

Maintainer-curated collections can be added later as data files (`content/collections/*.json`) with a required `why` field. Cards are used here because the items really are parallel (§12.5).

## 16. Dark mode

- **Two first-class themes.** Light is the base and the no-JS fallback; dark uses `[data-theme="dark"]` on `<html>`.
- **Choosing a theme.**
  - An inline script in `<head>` (under 400 bytes, before any CSS paints) reads `localStorage.theme` (`light` | `dark` | `system`, default `system`) and resolves `system` through `matchMedia('(prefers-color-scheme: dark)')`.
  - It then sets `data-theme` and `color-scheme`, and listens for system changes while the setting is `system`.
  - The script needs a CSP hash (§20).
  - Use `next-themes` only if it is already a dependency; otherwise the script is about 10 lines.
- **What changes between themes:** primitives only (§7.1). Components never branch on the theme.
  - Dark separates surfaces by tone (paper → surface → raised) plus borders.
  - Light separates by borders, with surface tints for panels.
- **Constant across themes:** the forge block (terminal tokens), the logo, and the hallmark structure.
- **Images:** product screenshots, if any are added, need light and dark variants through `<picture>` with `prefers-color-scheme`, as the mattpocock and ponytail READMEs use [O].
- **Shadows in dark:** only on overlays, at higher opacity (tokens).
- **Focus colour:** deep forge (light) or brand amber (dark). Both are verified above 3:1 on every surface.
- **Theme toggle:** icon button plus a menu (System, Light, Dark). The current choice is marked with `aria-checked`. Switching announces "Theme set to dark" through the live region and does not animate colours.

## 17. CSS design tokens

The full, verified file is [website/src/styles/tokens.css](website/src/styles/tokens.css). It has two layers: primitives with the names `tokens-check` validates, and semantic aliases with the requested names. Also in the file:
- type: `--font-ui`, `--font-code`, `--type-*`, `--line-*`, `--letter-*`, `--weight-*`;
- space: `--space-*`, `--space-section`;
- layout: `--container`, `--container-wide`, `--reading`, `--gutter`, `--header-height`, `--sidebar-width`, `--toc-width`, `--row-height`, `--target-min`;
- shape: `--radius-hallmark/control/panel`, `--focus-width/offset`, `--shadow-overlay/dialog`;
- motion: `--duration-quick/base`, `--ease`, `--ease-exit`;
- layers: `--z-header/overlay/toast`.

Excerpt:

```css
:root {
  --paper: #FAF7F1; --surface: #F2EDE4; --raised: #FFFFFF;
  --ink: #1C1A17; --muted: #5E564C; --rule: #D9D0C3; --rule-strong: #8A7F71;
  --accent: #A34A06; --accent-hover: #8C3F04; --accent-ink: #FFFFFF; --focus: #A34A06;
  --success: #2F7445; --warning: #8A6300; --danger: #B3362A; --info: #245F9E;
  --background: var(--paper); --foreground: var(--ink); --primary: var(--accent); /* … */
}
[data-theme="dark"] {
  --paper: #14120F; --surface: #1C1A17; --raised: #25221E;
  --ink: #F2EDE4; --muted: #ABA398; --rule: #3A352E; --rule-strong: #7D7468;
  --accent: #F28C28; --accent-hover: #F5A04F; --accent-ink: #1C1A17; --focus: #FFC06B;
  --success: #7CC48F; --warning: #E9C25A; --danger: #F2836F; --info: #86B6E8;
}
```

**Changing a token** is a design decision (brief rule). After any colour change, re-run:

```
python skills/averforge/scripts/averforge_check.py tokens-check website
```

## 18. Tailwind theme configuration

Tailwind CSS v4, CSS-first. The token names were chosen so they don't collide with Tailwind's namespaces (`--text-*`, `--leading-*`, `--tracking-*`, `--font-*`).

```css
/* app/globals.css */
@import "tailwindcss";
@import "../styles/tokens.css";

@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));

@theme inline {
  /* colours (shadcn-compatible names) */
  --color-background: var(--paper);
  --color-foreground: var(--ink);
  --color-surface: var(--surface);
  --color-surface-elevated: var(--raised);
  --color-card: var(--surface);
  --color-card-foreground: var(--ink);
  --color-popover: var(--raised);
  --color-popover-foreground: var(--ink);
  --color-primary: var(--accent);
  --color-primary-hover: var(--accent-hover);
  --color-primary-foreground: var(--accent-ink);
  --color-secondary: var(--surface);
  --color-secondary-foreground: var(--ink);
  --color-muted: var(--surface);            /* shadcn: muted = background */
  --color-muted-foreground: var(--muted);   /* muted text */
  --color-accent: var(--surface);           /* shadcn: accent = hover background */
  --color-accent-foreground: var(--ink);
  --color-destructive: var(--danger);
  --color-success: var(--success);
  --color-warning: var(--warning);
  --color-info: var(--info);
  --color-border: var(--rule);
  --color-input: var(--rule-strong);
  --color-ring: var(--focus);
  --color-terminal: var(--terminal-paper);
  --color-terminal-foreground: var(--terminal-ink);
  --color-terminal-muted: var(--terminal-muted);

  /* type */
  --font-sans: var(--font-ui);
  --font-mono: var(--font-code);
  --text-xs: var(--type-xs);   --text-xs--line-height: 1.33;
  --text-sm: var(--type-sm);   --text-sm--line-height: 1.5;
  --text-base: var(--type-base); --text-base--line-height: var(--line-normal);
  --text-lg: var(--type-lg);   --text-lg--line-height: var(--line-normal);
  --text-xl: var(--type-xl);   --text-xl--line-height: var(--line-snug);
  --text-2xl: var(--type-2xl); --text-2xl--line-height: var(--line-snug);
  --text-3xl: var(--type-3xl); --text-3xl--line-height: var(--line-snug);
  --text-4xl: var(--type-4xl); --text-4xl--line-height: var(--line-tight);
  --text-display: var(--type-display); --text-display--line-height: var(--line-tight);

  /* shape, motion, layout */
  --radius-sm: var(--radius-hallmark);
  --radius-md: var(--radius-control);
  --radius-lg: var(--radius-panel);
  --ease-out: var(--ease);
  --ease-in: var(--ease-exit);
  --container-reading: var(--reading);
}
```

**Notes.**
- `--spacing` stays at Tailwind's default `0.25rem`, which matches the 4 px scale. Use `p-6` and so on, not arbitrary values.
- Don't declare a Tailwind variable that references a same-named variable, because that creates a circular reference. The shadows already live in Tailwind's `--shadow-*` namespace under unique names (`--shadow-overlay`, `--shadow-dialog`), so use `shadow-[var(--shadow-overlay)]`.
- Remove Tailwind's default colour palette, so stray `bg-slate-*` can't appear: `@theme { --color-*: initial; }` *before* the inline block, then add only the colours above.
- shadcn/ui: run `shadcn init` with "CSS variables: yes". Then delete its generated `:root`/`.dark` colour blocks; this file and the `@theme inline` block replace them. Keep the components' class names (`bg-primary`, `text-muted-foreground`, `border-input`, `ring-ring`), which now resolve to the Averforge tokens.
- `ui-lint` checks raw colours, sizes and spacing (UI-06/07/08) only once `docs/design/brief.md` names the tokens file. Add the brief from Appendix A.

## 19. Component architecture

**Stack** (per the brief): Next.js (App Router, `output: "export"` for GitHub Pages), React, TypeScript, Tailwind v4, shadcn/ui (Radix) and Lucide.
- No new runtime dependencies beyond these, plus Shiki at build time only for highlighting.
- `basePath`: `/averforge` if served from the project Pages URL **[confirm from repo]**.

**Content pipeline (build time, no runtime fetching).**

```
skills/*/SKILL.md (frontmatter)  ─┐
skills/*/.claude-plugin/plugin.json ─┤
skills/*/references/*.md (ID tables + "# Detail") ─┤→ lib/content/build-index.ts → .generated/content.json
skills/averforge/references/phases.md, sources.md ─┤                          → public/search-index.json
skills/averforge-frontend/references/design-rules.md ─┘                       → public/llms.txt
```

`build-index.ts` (one file) does the following:
- parses the frontmatter;
- parses the Markdown table rows whose first cell matches `^[A-Z]{2,5}-\d{2,3}$`;
- splits `Dep` and `Refs` into ID and number lists;
- computes the reverse dependencies, the counts per area, phase and tier, and the days until each review-by date;
- **fails the build** if an ID referenced in `Dep` doesn't exist, or if the total of Blueprint items changes without a version change. That second check keeps the "241 items" claim true.

**Types** (`lib/content/types.ts`):

```ts
type Phase = "P0" | "P1" | "P2" | "P3" | "P4" | "P5" | "P6";
type Skill = { slug: string; name: string; description: string; version: string;
  riskTier: "low" | "medium" | "high"; reviewBy: string; license: string;
  compatibility: string; areas: string[]; itemIds: string[]; referenceDocs: string[];
  repositoryPath: string; install?: InstallSet /* from content/install.json [confirm] */ };
type BlueprintItem = { id: string; area: string; statement: string;
  tag: { kind: "M" | "S" | "O"; condition?: string }; tier: "MVP" | "ENT"; phase: Phase;
  dependsOn: string[]; requiredBy: string[]; sourceNumbers: number[]; skill: string; detail?: string };
type Source = { n: number; text: string; url: string };
```

**Component tree:**

```
components/
  ui/            shadcn primitives, restyled by tokens (button, input, badge, tabs, dialog,
                 dropdown-menu, tooltip, sheet, command, sonner, checkbox, separator)
  hallmark.tsx   Hallmark (variants: id | phase | tier | tag | risk | fact | type), optional href
  forge-block.tsx    Install terminal: agent tabs, per-line copy, "copy all", next steps
  code-block.tsx     Server-rendered Shiki output + CopyButton
  copy-button.tsx    Clipboard + in-place "Copied" + live-region announce + failure text
  site-header.tsx  site-footer.tsx  theme-toggle.tsx  skip-link.tsx
  search/command-palette.tsx  search/use-search.ts (plain scoring, ~40 lines)
  skills/skill-row.tsx  skills/skill-facts.tsx
  blueprint/item-row.tsx  blueprint/item-table.tsx  blueprint/phase-strip.tsx  blueprint/area-grid.tsx
  directory/filter-rail.tsx  directory/active-filters.tsx  directory/results.tsx
  docs/docs-nav.tsx  docs/toc.tsx  docs/prev-next.tsx  docs/breadcrumbs.tsx  docs/copy-page.tsx
  section.tsx    numbered section with mono rail (number + overline) and heading
app/
  page.tsx  skills/page.tsx  skills/[slug]/page.tsx  blueprint/page.tsx  blueprint/[id]/page.tsx
  collections/page.tsx  docs/[[...slug]]/page.tsx  not-found.tsx
```

**Rules.**
- Server components by default. Client components only for the palette, filters, tabs, copy, theme and TOC.
- Filter state lives in `useSearchParams`.
- `generateStaticParams` covers all 11 skills and all 241 items.
- One component per pattern. No wrapper components that only rename props.

## 20. Implementation guidelines

**Do.**
- Tokens only (§17–18). No raw colours or sizes in components (UI-06/07/08).
- Generate every count, date and version from the repository at build. A number that isn't computed doesn't ship (UI-13).
- Self-host fonts; preload Archivo's regular weight only.
- Static HTML first; JavaScript only where interaction needs it.
- Keep URLs stable and shareable: `/skills/<slug>`, `/blueprint/<ID>`, filters in the query string.
- Add an "Edit on GitHub" link on docs pages, and a `Source:` link to the exact file for each skill and item.

**Don't.**
- Gradients, glass or blur, glows, noise textures.
- Typing, scrambling or scroll-reveal animations. The one exception is the "How it works" animation (home §01, `/docs/how-it-works/`, README): a looping animated SVG that explains a sequence (who hands what to whom). On the site it has a Pause button (WCAG 2.2.2) and a transcript; under reduced motion it shows a still overview. No video.
- Stat-card rows, badge walls, star counts, logo walls, testimonials without a recorded source. The one exception: a 16 px one-colour agent mark, in the text colour, next to each agent's name inside the install tabs (`website/public/agent-icons/`); agents without a licensed mark show their name only.
- Pill-shaped everything: controls are 6 px; only hallmarks are 2 px.
- More than one accent colour.
- Emoji.
- Lorem ipsum.
- The brand orange as text on light.

**Performance budgets** (Averforge FE rules, Core Web Vitals):
- LCP ≤ 2.5 s and INP ≤ 200 ms on a mid-range phone; CLS ≤ 0.1.
- JavaScript on the home page ≤ 100 kB gzip **[E: budget proposal]**.
- Fonts ≤ 2 WOFF2 files on first paint.
- `public/search-index.json` lazy-loaded on first palette open, ≤ 120 kB gzip **[E]**.

**Security** (static site on GitHub Pages):
- CSP via `<meta http-equiv>`: `default-src 'self'; script-src 'self' 'sha256-<theme script hash>'; style-src 'self' 'unsafe-inline'` (Next.js inlines critical CSS; tighten if the build allows); `img-src 'self' data:`; `font-src 'self'`; `connect-src 'self'`.
- No third-party scripts or analytics without a recorded decision.

**SEO and agents.** Per-page `<title>` and description from the content, an OpenGraph image (the logo tile plus page title, rendered at build), `sitemap.xml`, `/llms.txt`, and canonical URLs.

## 21. Design QA checklist

Run at 320, 390, 768, 1280 and 1440 px, in light and dark, keyboard only, and at 200% zoom. Screenshots go to `test-results/design/<screen>-<width>-<state>.png`, per `design-brief.md`.

**Tokens and visual**
- [ ] `tokens-check` exits 0. `ui-lint` reports 0 Critical and 0 High (with `docs/design/brief.md` present).
- [ ] Only Archivo and JetBrains Mono load; only the weights listed in §8.2.
- [ ] One accent per theme. Status colours appear only with icon plus text.
- [ ] No gradients, blur, glow or emoji. No raw HEX outside `website/src/styles/tokens.css` and the logo SVG.
- [ ] Hallmarks: 2 px radius, mono, uppercase, and every one is data. Controls 6 px, panels 10 px.
- [ ] Each screen has one lead element (UI-20). Home sections are numbered in order.

**Content and honesty**
- [ ] Every number (11, 241, 25, 7, 285, per-skill counts, dates) comes from the build output, not a literal.
- [ ] No stars, downloads, ratings, "verified", "popular" or "#1" labels (UI-13).
- [ ] Install commands match the README **[confirm from repo]**.
- [ ] Copy is sentence case, plain and free of buzzwords (UI-12). Empty and error states say what to do next (UI-24).

**Accessibility**
- [ ] axe: 0 serious or critical issues on every template (UI-16).
- [ ] Skip link works. Landmarks present. One h1. Headings in order.
- [ ] Focus visible on every control in both themes, and not hidden under the sticky header.
- [ ] Palette, tabs, menus, sheet and dialog meet the APG keyboard patterns. Esc returns focus.
- [ ] Targets ≥ 24 px (≥ 44 px on touch).
- [ ] Reflow at 320 px and 200% zoom without page scroll. Code and tables scroll in focusable regions.
- [ ] `prefers-reduced-motion`: nothing moves. `forced-colors`: hallmarks and focus visible.
- [ ] Copy, filter counts and theme changes are announced through the live region.

**Responsive and interaction**
- [ ] Header collapses below 64rem. Docs TOC hides at 64–80rem. Filters move to a sheet below 64rem.
- [ ] Filter state survives reload and back/forward. A pasted URL reproduces the view.
- [ ] Copy shows "Copied" in place for 2 s, and the failure message when the clipboard is blocked.
- [ ] Theme: no flash of the wrong theme on load. System changes are followed while the setting is "System".
- [ ] Hover is never the only way to reach information (UI-26).

**Performance**
- [ ] Lighthouse mobile: LCP ≤ 2.5 s, CLS ≤ 0.1. Home JavaScript within budget. The search index loads lazily.

## 22. Research sources and evidence

**Websites** (inspected 2026-12-13):
- https://ponytail.dev/
- https://snyk.io/, https://snyk.io/plans/, https://docs.snyk.io/
- https://www.coderabbit.ai/, https://www.coderabbit.ai/pricing, https://docs.coderabbit.ai/, https://docs.coderabbit.ai/getting-started/quickstart
- https://ui-ux-pro-max-skill.com/, https://ui-ux-pro-max-skill.com/docs/getting-started/ (unofficial); https://uupm.cc/ (official)
- https://www.anthropic.com/, https://claude.com/
- https://linear.app/, https://vercel.com/, https://stripe.com/ (served /in), https://github.com/
- https://ui.shadcn.com/, https://ui.shadcn.com/docs/installation
- https://tailwindcss.com/, https://tailwindcss.com/docs/installation/using-vite

**Repositories** (GitHub REST API and README, 2026-12-13):
- anthropics/skills
- nextlevelbuilder/ui-ux-pro-max-skill
- mattpocock/skills
- obra/superpowers
- DietrichGebert/ponytail
- affaan-m/everything-claude-code (now affaan-m/ECC)
- addyosmani/agent-skills
- pbakaus/impeccable
- Leonxlnx/taste-skill
- garrytan/gstack
- JuliusBrussee/caveman (added)
- ComposioHQ/awesome-claude-skills (added)

**Fonts.**
- Google Fonts CSS2 API (axes): `Archivo:wdth,wght@62..125,100..900` and `JetBrains+Mono:wght@100..800`.
- Licences: https://github.com/Omnibus-Type/Archivo (OFL.txt) and https://github.com/JetBrains/JetBrainsMono (OFL.txt).

**Repository files used:**
- `skills/*/SKILL.md` and `skills/*/.claude-plugin/plugin.json`
- `skills/averforge/assets/logo.svg` and `skills/averforge/agents/openai.yaml`
- `skills/*/references/*.md` (Blueprint tables)
- `skills/averforge/references/phases.md` and `sources.md`
- `skills/averforge-frontend/references/` `design-rules.md`, `design-brief.md`, `layouts.md`, `content-rules.md`, `themes/index.md` and `themes/workbench.md`
- `skills/averforge/scripts/averforge_check.py` (`tokens-check`, `ui-lint`)

---

## Appendix A: design brief (repo format)

Copy to `docs/design/brief.md` so the repo's own `ui-lint`, rendered checks and design reviewer use it.

```markdown
# Design brief
Status: accepted (2026-12-13, by user); the live copy is website/docs/design/brief.md
Product and audience: Averforge skills website — engineers, engineering managers, technical founders and AI engineers who use Claude Code, Codex or any SKILL.md agent
Use: now and then (lookup) + marketing; docs read at length
Feel: exact, calm, workmanlike        Not: loud, playful, generic
References: CodeRabbit, borrow semantic token layering and docs "Copy page"; ponytail.dev, borrow numbered section rail and logic-as-rows demo; gstack README, borrow evidence with its gaps
Directions considered: 1 Hallmark (custom from Workbench) + hallmark stamps; 2 Workbench as-is + mono display; 3 Editorial ledger + serif display   Chosen: 1, by user (2026-12-13)
Theme: custom (from workbench); changed: light base added, display Archivo 112% instead of JetBrains Mono, accent brand orange instead of amber, neutrals warmed to logo black, comfortable density for prose
Signature: hallmark stamps (mono uppercase IDs in 1 px boxes, 2 px radius) on every ID, phase, tier and trust fact, because Averforge is an ID-addressed standard and every mark is data
Existing assets: skills/averforge/assets/logo.svg (#1C1A17, #F28C28, #FFC06B); openai.yaml brand_color #F28C28
Type: family Archivo (display 112% width, body 100%) + JetBrains Mono (IDs, code); scale ratio 1.25; body 16 px; weights 400/500/600/750; tabular figures
Colour: neutral ramp warm (paper #FAF7F1 / #14120F); accent #A34A06 light, #F28C28 dark (primary action, links, focus light); focus #FFC06B dark; semantic success/warning/danger/info; dark mode yes
Space: base 4 px, density comfortable (prose) / compact (index rows 44 px), content max width 75rem, reading 42rem
Shape and depth: radius 2 (hallmarks) / 6 (controls) / 10 (panels); separation by borders (light) and tone + borders (dark); elevation levels 3 (flat, overlay, dialog)
Icons: Lucide, 1.5 px stroke, 16/20 px
Motion: 120 ms hover, 200 ms overlays, ease cubic-bezier(0.2,0,0,1); only transform/opacity; none under reduced motion
Data display: rows 44 px, numbers right-aligned tabular, dates ISO (2027-06-30), IDs mono
States: empty and no-results say what to do next; errors next to cause; loading = static skeleton after 300 ms
Voice: plain, specific, sourced — "241 items, each with an ID, a phase and the sources behind it."
Tokens file: src/styles/tokens.css (relative to website/)

## Screens
| Screen | Job | Layout | States |
|---|---|---|---|
| Home | Persuade | L1; lead: claim + install; grid: asymmetric 7/5 then rail+content; separation: rules; action: top + end; imagery: type only | default |
| Directory | Find | L6 + filters (A3 ≥ 80rem); lead: search + results; grid: sidebar; separation: rules; action: inline; imagery: type only | default, no results, index loading |
| Skill detail | Learn (reference) | D2; lead: name + install; grid: reading + facts aside; separation: rules; action: top; imagery: type only | default |
| Blueprint item | Learn (reference) | D2; lead: ID + statement; grid: reading + facts; separation: rules; action: none; imagery: type only | default |
| Docs page | Learn | D1; lead: task + first command; grid: 256/672/224; separation: rules; action: copyable code; imagery: type only | default |
| How it works | Learn | Animated SVG (wide, or tall on phones); lead: the coordinator with ten skills around it; motion: loops, pausable; action: pause, transcript; imagery: the SVG | playing, paused, reduced motion |
| Collections | Find | L5-lite; lead: collections; grid: cards; separation: cards; action: inline; imagery: type only | default |
| 404 | Recover | L8; lead: message + search; action: inline | default |
```

## Appendix B: open items

Resolved on 2026-12-13, when the site was built in `website/`:

| # | Item | Resolution |
|---|---|---|
| 1 | Install commands per agent | Rendered from `scripts/agents.json` (12 install panels; the README table comes from the same file) |
| 2 | Changelog dates | Release versions and dates are parsed from `CHANGELOG.md` at build. Per-skill "last updated" is not shown: nothing records it |
| 3 | Fit with the existing `website/` | The old site had been deleted; the new one is a fresh Next.js 16 static export. Component names follow §19, with the search dialog split out to load on first open |
| 4 | `basePath` | `/averforge` (project Pages URL) |
| 5 | CI check status as a hallmark | Still open: not shown, because CI results aren't fetched at build. Maintainer decision |
| 6 | Direction sign-off | Hallmark chosen by the user; the accepted brief is `website/docs/design/brief.md` (v4) |

**Deviations found while building:**
- **Blueprint tags.** The Blueprint defines S as *situational*, not "should", so the tag hallmarks read Mandatory, Situational, Optional and Varies (§12.4 and §12.18 are corrected).
- **Home JavaScript.** The budget is 240 kB gzip, not the §20 estimate of 100 kB. React and the Next runtime alone are about 160 kB, and the user chose shadcn/Radix (§19).
- **CSP.** `style-src` uses `'unsafe-hashes'` with the hashes of the few style attributes Radix server-renders, instead of `'unsafe-inline'` (§20).
- **Rendering.** No Shiki: code in the reference docs is rendered as plain preformatted text.
- **One container.** `--container` is 90rem (1440 px), the same as `--container-wide`, so the header, main content and footer share one edge (§9). Text blocks keep their own reading widths.
- **Design critique.** These changes come from the critique:
  - Commands in the forge block wrap instead of scrolling.
  - Dark mode gives the terminal its own darker tone and an orange top rule.
  - In item rows, only the ID and the exceptions (Situational, Optional, Varies, ENT) are stamped. The common values (Mandatory, MVP, the phase) are plain text.
  - Reference tables take the full column, and become labelled cards below 48rem.
  - On the home page, the phases are ruled rows and the Contribute section has moved into the footer.
