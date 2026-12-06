# Atelier

Slug: atelier
Fits: editorial sites, magazines, publishers, essay and newsletter platforms, cultural institutions, long-form marketing
Audience: readers who arrived to read and will stay if the page respects the text
Use: marketing
Paper: light
Display: Fraunces (SIL OFL 1.1)
Body: Source Serif 4 (SIL OFL 1.1)
Mono: DM Mono (SIL OFL 1.1)
Accent: oxblood
Keywords: editorial, magazine, publishing, essay, newsletter, journal, culture, museum, reading, long-form, serif, warm

A printed page on warm paper. A soft, expressive display serif for headlines; a calm text serif for long reading; oxblood for links and the one action. Hierarchy comes from size and space, as in a good magazine, not from boxes.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(96.5% 0.012 80);
  --surface: oklch(98.5% 0.008 80);
  --ink: oklch(22% 0.02 40);
  --muted: oklch(44% 0.025 45);
  --rule: oklch(86% 0.02 70);
  --accent: oklch(40% 0.13 22);
  --accent-ink: oklch(98% 0.01 80);
  --focus: oklch(46% 0.15 22);
  --success: oklch(44% 0.1 150);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(46% 0.17 27);
  --font-display: "Fraunces", Georgia, serif;
  --font-body: "Source Serif 4", Georgia, serif;
  --font-mono: "DM Mono", ui-monospace, monospace;
  --radius: 2px;
  --radius-control: 2px;
  --row-height: 40px;
  --content-width: 38rem;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
  --duration-quick: 150ms;
  --duration-base: 300ms;
}
```

## Type
Display at large optical sizes, weight 500–700, scale ratio 1.333 for article pages. Body 19–20 px, line height 1.6, measure about 65 characters. Small caps or the mono face for bylines, dates and captions. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Rules, not boxes: a hairline `--rule` between stories, a thicker one under the masthead. No shadows. Pull quotes set large in the display face with no border.

## Spacing and density
Generous: 8 px base, 48–96 px between article sections, a narrow reading column with images allowed to break wider.

## Components
Article header with kicker, headline, standfirst and byline. Story lists as headline-plus-standfirst rows, not cards. Footnotes and captions in the smaller size. Subscribe form inline at the end of the article.

## Interaction
Reading comes first: no pop-ups before scrolling, no sticky bars covering text. Links underlined in oxblood with an offset underline.

## Motion
Slow and rare: a 300 ms fade for images as they load. Nothing parallax.

## Responsive
The column stays readable from 320 px; headlines scale with `clamp()` and a `rem` floor. Images full-bleed on phones.

## Do not
- Put every story in a card grid with identical thumbnails.
- Use the display face for body text or UI labels.
- Justify text on narrow screens.
- Interrupt an article with more than one promotion.
