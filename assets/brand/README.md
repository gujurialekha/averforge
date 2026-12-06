# Averforge brand

**Idea to production, proven.** The brand says one thing: Averforge builds software and proves every step.

## The mark
A check mark whose long stroke is a hammer handle. The check is proof (*aver*: to declare true), the hammer is the forge. It reads as a check at 16 px and as a hammer from 32 px up.

| File | What it is | Where it's used |
|---|---|---|
| `logo.svg`, `logo.png` (512×512) | The mark on its dark tile | Plugin icon in Claude Code, Codex, Antigravity, Cursor and Devin (every manifest points here) |
| `composer-icon.svg` | One-colour mark on the tile | Codex prompt box |
| `mark.svg` | The mark alone, two-tone, transparent | Inline use on dark surfaces |
| `mark-mono.svg` | The mark in `currentColor` | Inline SVG that takes its colour from CSS; embroidery, stamps, one-colour print |
| `wordmark-on-dark.svg`, `wordmark-on-light.svg` | AVERFORGE lettering | Next to the mark when the tile is already shown elsewhere |
| `lockup-on-dark.svg`, `lockup-on-light.svg` | Tile + wordmark | Headers, slides, docs |
| `banner-dark.svg`, `banner-light.svg` (1280×320) | Lockup, tagline, sparks | README header (dark and light GitHub themes) |
| `social-preview.png` (1280×640) | Social card | GitHub repository social preview (upload in Settings) |
| `og-image.png` (1200×630) | Social card | Landing page `og:image` and `twitter:image` |
| `favicon/` | `favicon.svg`, `favicon.ico` (16, 32), `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`, `site.webmanifest` | Landing page |
| `icons/icons.svg` | Sprite of 18 interface icons (`af-idea`, `af-plan`, `af-build`, `af-review`, `af-prove`, `af-ship`, `af-guard`, `af-evidence`, `af-safety-hook`, `af-file-freeze`, `af-design-brief`, `af-roles`, `af-checklist`, `af-terminal`, `af-copy`, `af-check`, `af-external-link`, `af-github`) | Landing page: `<svg aria-hidden="true"><use href="icons.svg#af-build"/></svg>`, coloured with CSS `color` |

## Colour

| Name | Hex | Role | Contrast |
|---|---|---|---|
| Ink | `#1C1A17` | Tile, dark backgrounds, text on light | 16.3:1 with Paper |
| Ink 2 | `#2A2723` | Raised surfaces on dark | |
| Ember | `#F28C28` | The signature: the check, primary actions and focus on dark | 7.1:1 on Ink. **2.3:1 on Paper: never use it for text or meaningful UI on light** |
| Ember deep | `#C2610F` | Accent on light backgrounds, large text and UI only | 3.9:1 on Paper |
| Hot | `#FFC06B` | The hammer head; sparks | 10.8:1 on Ink |
| Paper | `#FAF7F2` | Light backgrounds, text on dark | |
| Ash | `#B9B1A8` | Secondary text on dark | 8.2:1 on Ink |
| Iron | `#6E665D` | Muted text on light, meta lines | 5.3:1 on Paper |

One accent only. Colour carries meaning: ember means "act here" or "proven", nothing else.

## Type
- **Wordmark:** custom geometric capitals drawn as paths in `source/brand.mjs` (no font needed). Don't retype the name in a font to stand in for the wordmark.
- **Text typeface:** IBM Plex Sans, with IBM Plex Mono for commands and evidence (both SIL Open Font License, self-host as woff2). The banners and social images ask for Plex and fall back to the system sans.

## Use it well
- **Clear space:** keep at least a quarter of the tile's height clear around the icon and the lockups.
- **Minimum sizes:** icon 16 px, lockup 24 px tall, wordmark alone 10 px cap height.
- **Do:** place the tile on any background; use `mark-mono.svg` where only one colour is possible; keep the hammer head lighter than the check.
- **Don't:** recolour the mark outside these colours, add gradients, glows or shadows, stretch or rotate it, put ember text on light backgrounds, or set the name in another typeface as a logo.

## Regenerate
Every file in `assets/` comes from `source/`. Change the geometry or colours in `source/brand.mjs`, then in `assets/brand/source/` run `npm install && npm run build`. The build is deterministic: unchanged sources produce identical files.

## Credits
Interface icons from [Lucide](https://lucide.dev) (ISC; `icons/LICENSE-lucide.txt`) and the GitHub mark from [Octicons](https://primer.style/octicons) (MIT; `icons/LICENSE-octicons.txt`). The mark, wordmark, banners and social images are original to Averforge.
