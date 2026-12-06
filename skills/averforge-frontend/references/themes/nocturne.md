# Nocturne

Slug: nocturne
Fits: premium consumer products, music and media, hospitality and bars, fashion, galleries, luxury services
Audience: people choosing on feeling and taste, often at night, often on a phone
Use: marketing
Paper: dark
Display: Cormorant Garamond (SIL OFL 1.1)
Body: Karla (SIL OFL 1.1)
Mono: DM Mono (SIL OFL 1.1)
Accent: brass
Keywords: premium, luxury, music, media, bar, restaurant, fashion, gallery, night, dark, elegant, events

A dark, warm room with brass fittings. A high-contrast classical serif for headlines, a plain grotesque for information, and brass for the few things you can act on. Darkness is the material; light is spent carefully.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(17% 0.01 60);
  --surface: oklch(21% 0.012 60);
  --ink: oklch(93% 0.012 80);
  --muted: oklch(74% 0.018 75);
  --rule: oklch(33% 0.015 65);
  --accent: oklch(80% 0.11 80);
  --accent-ink: oklch(18% 0.02 70);
  --focus: oklch(84% 0.12 85);
  --success: oklch(78% 0.13 150);
  --warning: oklch(84% 0.12 85);
  --danger: oklch(74% 0.14 25);
  --font-display: "Cormorant Garamond", Georgia, serif;
  --font-body: "Karla", system-ui, sans-serif;
  --font-mono: "DM Mono", ui-monospace, monospace;
  --radius: 0px;
  --radius-control: 0px;
  --row-height: 48px;
  --content-width: 80rem;
  --ease: cubic-bezier(0.65, 0, 0.35, 1);
  --duration-quick: 180ms;
  --duration-base: 400ms;
}
```

## Type
Display at 500–600, very large with tight leading, scale 1.414 on landing pages; never below 24 px (the hairlines vanish). Body 16–17 px at 400 with slightly open tracking on the dark ground. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Full-bleed photography and dark bands; thin brass rules (`--accent` at 1 px) as the only ornament. No shadows, no glass.

## Spacing and density
Spacious: 8 px base, 96–128 px between sections, narrow text columns.

## Components
Reservation or ticket forms with native controls styled in brass outlines. Event and menu lists as typographic rows. Primary button brass with dark ink, square corners.

## Interaction
Booking flows stay short and clear despite the mood: prices, times and policies in the plain sans, never in the display serif.

## Motion
Slow fades and image reveals at `--duration-base`; off under reduced motion.

## Responsive
Display sizes capped on phones; long words checked at 320 px. Photography cropped with `object-position`, not squashed.

## Do not
- Use the display serif for prices, times or form labels.
- Put grey text on the dark ground below 4.5:1.
- Use gold gradients or glow effects.
- Autoplay music or video with sound.
