# Theme presets

Twelve starting points for a design brief. A theme is a material: colour, type, shape, density and motion. It never decides what a screen contains or how it is laid out; [../layouts.md](../layouts.md) does that, per screen and per page job. Picking a theme fills most of the brief, and the brief stays the one source of truth.

| Theme | Fits | Use | Paper | Display face | Accent |
|---|---|---|---|---|---|
| [Ledger](ledger.md) | Accounting, finance operations, back-office admin | all day | light, plus dark | IBM Plex Sans Condensed | deep teal |
| [Workbench](workbench.md) | Developer tools, observability, API platforms | all day | dark | JetBrains Mono | amber |
| [Lab](lab.md) | Research, data and analytics, ML tooling | all day | light, plus dark | Spectral | cobalt |
| [Clinic](clinic.md) | Healthcare, appointments, care services | now and then | light | Atkinson Hyperlegible Next | green-teal |
| [Civic](civic.md) | Public services, permits, form-heavy transactions | now and then | light | Public Sans | strong blue |
| [Atlas](atlas.md) | Travel, booking, rentals, places | now and then | light | Instrument Serif | sea blue |
| [Primer](primer.md) | Education, courses, family services | now and then | light | Lexend | blue, coral focus |
| [Commons](commons.md) | Non-profits, communities, memberships | now and then | light | Young Serif | plum |
| [Atelier](atelier.md) | Editorial, publishing, long-form | marketing | light | Fraunces | oxblood |
| [Harvest](harvest.md) | Food and drink, makers, small e-commerce | marketing | light | Bricolage Grotesque | terracotta |
| [Studio](studio.md) | Agencies, portfolios, launches | marketing | light | Syne | black, chartreuse |
| [Nocturne](nocturne.md) | Premium consumer, music, hospitality | marketing | dark | Cormorant Garamond | brass |

Every theme file has the same parts: who it fits, its type pairing (open-licence fonts only), OKLCH tokens, surfaces, spacing and density, components, interaction, motion, responsive notes and what not to do. The tokens are tested: each text pair meets WCAG 2.2 AA contrast (4.5:1), the focus colour meets 3:1, every colour is inside sRGB, and no two themes share a display face.

## Choosing
1. **Match the product, the audience and the use** from the PRD to the Fits, Audience and Use lines; the Keywords line helps. Use matters most: an all-day tool needs density and calm, a marketing page needs a voice.
2. **Offer two or three directions** when the brief is new ([../design-brief.md](../design-brief.md), step 3). Each direction is a theme, or a custom direction, plus its own signature choice. Directions must differ in at least two of: paper (light or dark), display class (serif, sans, mono, condensed) and accent hue. Three blues aren't three directions.
3. **The user picks.** The chosen direction goes into the brief; the others are recorded as considered.

## Applying
- **Copy the token block** into the brief's tokens file and fill the brief's Type, Colour, Space, Shape, Motion and Icons lines from the theme. Write `Theme: <slug>` in the brief, plus each change you made.
- **Keep the signature the product's own.** A theme is shared by many products; the brief's signature choice (step 3) is what makes this one recognisable. Change at least one thing on purpose and record it: an accent hue shift, a different display face of the same class, a density change.
- **Fonts:** self-host the files with their licence (all are SIL OFL 1.1) and subset them; a third-party font service is an extra request, a privacy question and a CSP entry.
- **Existing brand:** if the product has a brand guide, the brief records the brand instead. A theme can still supply what the brand guide doesn't cover (density, motion, states), with the brand's colours run through the same contrast checks.

## Custom direction
When no theme fits, write the brief from scratch with the same parts and the same token names, so `ui-lint`, the rendered checks and the design reviewer work unchanged. Check every text pair at 4.5:1 and the focus colour at 3:1 before the brief goes to the user.

## Not repeating yourself
Within one product, every screen uses the one brief; variety comes from layouts that follow each page's job ([../layouts.md](../layouts.md)), not from new colours. When the user says their other products already use a theme, start from a different one, or change two of paper, display class and accent hue.
