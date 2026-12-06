# Studio

Slug: studio
Fits: creative agencies, portfolios, design and architecture studios, event and launch pages, music and art projects
Audience: people judging taste and confidence in seconds, then looking closely at the work
Use: marketing
Paper: light
Display: Syne (SIL OFL 1.1)
Body: Manrope (SIL OFL 1.1)
Mono: Space Mono (SIL OFL 1.1)
Accent: black with a chartreuse spark
Keywords: agency, studio, portfolio, creative, design, architecture, launch, event, bold, art, music, showcase

Black and white with nerve. An extended, idiosyncratic display face set very large, a crisp sans for everything else, and one chartreuse spark reserved for the call to action. The work is the colour; the interface stays monochrome around it.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(98% 0 0);
  --surface: oklch(100% 0 0);
  --ink: oklch(14% 0 0);
  --muted: oklch(40% 0 0);
  --rule: oklch(85% 0 0);
  --accent: oklch(14% 0 0);
  --accent-ink: oklch(92% 0.2 120);
  --focus: oklch(45% 0.2 300);
  --success: oklch(43% 0.12 150);
  --warning: oklch(46% 0.1 65);
  --danger: oklch(47% 0.18 27);
  --font-display: "Syne", system-ui, sans-serif;
  --font-body: "Manrope", system-ui, sans-serif;
  --font-mono: "Space Mono", ui-monospace, monospace;
  --radius: 0px;
  --radius-control: 999px;
  --row-height: 48px;
  --content-width: 96rem;
  --ease: cubic-bezier(0.7, 0, 0.2, 1);
  --duration-quick: 160ms;
  --duration-base: 420ms;
}
```

## Type
Display at weight 700–800, very large (`clamp()` up to about 9rem) with tight leading, scale ratio 1.5 on landing pages. Body 16–18 px at 400 and 600. Captions and indexes in the mono face, uppercase, small. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
No cards: full-bleed work images and black rules. Hover reveals captions; no shadows.

## Spacing and density
Dramatic: 8 px base, very large section gaps (96–160 px) and a strict 12-column grid with asymmetric placements.

## Components
A numbered project index (mono numbers, display titles). Case-study pages with a facts row (client, year, role). The primary button is black with chartreuse text, pill-shaped.

## Interaction
Cursor and hover effects are optional extras; every project link works by keyboard and touch with the same content.

## Motion
Confident and slow: 420 ms page and image reveals with a strong ease-in-out; all off under reduced motion.

## Responsive
The grid collapses to one column with the display size capped so no word overflows at 320 px; test the longest project name.

## Do not
- Add a second accent colour.
- Let the display face break words or overflow on phones.
- Hide navigation behind an animation that must finish first.
- Show client logos the studio has no permission to use.
