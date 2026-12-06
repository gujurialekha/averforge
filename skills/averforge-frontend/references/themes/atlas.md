# Atlas

Slug: atlas
Fits: travel, hospitality, booking, rentals, maps and places, tours and experiences
Audience: people planning a trip or a stay, comparing options, and needing certainty about dates and prices
Use: now and then
Paper: light
Display: Instrument Serif (SIL OFL 1.1)
Body: Instrument Sans (SIL OFL 1.1)
Mono: Martian Mono (SIL OFL 1.1)
Accent: sea blue
Keywords: travel, hotel, booking, rental, stay, map, places, tours, hospitality, dates, destination, trip

Sand-coloured paper, deep sea-blue ink and an elegant serif for place names. It feels like a good guidebook: evocative headlines, then precise facts (dates, prices, distances) in a clear sans.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(96.5% 0.015 75);
  --surface: oklch(98.5% 0.008 75);
  --ink: oklch(23% 0.025 230);
  --muted: oklch(45% 0.025 230);
  --rule: oklch(86% 0.015 75);
  --accent: oklch(42% 0.08 230);
  --accent-ink: oklch(99% 0.005 75);
  --focus: oklch(48% 0.09 230);
  --success: oklch(44% 0.1 155);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(46% 0.17 27);
  --font-display: "Instrument Serif", Georgia, serif;
  --font-body: "Instrument Sans", system-ui, sans-serif;
  --font-mono: "Martian Mono", ui-monospace, monospace;
  --radius: 10px;
  --radius-control: 8px;
  --row-height: 44px;
  --content-width: 76rem;
  --ease: cubic-bezier(0.2, 0.8, 0.2, 1);
  --duration-quick: 140ms;
  --duration-base: 260ms;
}
```

## Type
Display serif at regular weight, large, for destinations and headings; scale ratio 1.333. Body 16 px sans at 400 and 600. Prices and dates in weight 600 with tabular figures. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Photo-led cards with rounded corners on sand; the booking panel on `--surface` with a 1 px `--rule` and a soft shadow so it reads as the place to act.

## Spacing and density
Comfortable: 8 px base, 24 px gutters, 48–72 px between sections.

## Components
A search bar with destination, dates and guests as real form controls (native date inputs where they fit). Result rows with photo, name, rating source, price per night and total. A sticky booking summary on desktop; a bottom bar on phones.

## Interaction
Total price including fees is shown before the last step. Dates are validated in place. The map and the list stay in sync, and the list works without the map.

## Motion
Gentle image fades and panel slides at `--duration-base`; off under reduced motion.

## Responsive
List first on phones with the map behind a toggle. Photos keep their aspect ratio. Long place names wrap, never truncate the price.

## Do not
- Show a price without saying what it includes.
- Use urgency claims ("3 people are looking") without data.
- Make the map the only way to browse.
- Use stock photos for a property's own pages.
