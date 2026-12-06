# Harvest

Slug: harvest
Fits: food and drink, restaurants, local shops, farm and maker stores, recipe sites, small-batch e-commerce
Audience: people buying something they will taste, cook or give, who trust makers more than brands
Use: marketing
Paper: light
Display: Bricolage Grotesque (SIL OFL 1.1)
Body: Figtree (SIL OFL 1.1)
Mono: Fira Code (SIL OFL 1.1)
Accent: terracotta
Keywords: food, drink, restaurant, shop, store, e-commerce, maker, farm, recipe, local, warm, product, craft

Warm cream paper, earthy ink and a terracotta action colour. A characterful grotesque for headlines gives the maker a voice; a friendly, plain sans does the selling. Real product photography carries the page.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(96% 0.02 85);
  --surface: oklch(98.5% 0.01 85);
  --ink: oklch(25% 0.03 50);
  --muted: oklch(45% 0.035 55);
  --rule: oklch(85% 0.03 75);
  --accent: oklch(52% 0.16 38);
  --accent-ink: oklch(99% 0.004 80);
  --focus: oklch(45% 0.15 38);
  --success: oklch(44% 0.11 145);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(46% 0.17 25);
  --font-display: "Bricolage Grotesque", system-ui, sans-serif;
  --font-body: "Figtree", system-ui, sans-serif;
  --font-mono: "Fira Code", ui-monospace, monospace;
  --radius: 14px;
  --radius-control: 999px;
  --row-height: 44px;
  --content-width: 72rem;
  --ease: cubic-bezier(0.34, 1.3, 0.64, 1);
  --duration-quick: 140ms;
  --duration-base: 240ms;
}
```

## Type
Display at weight 700–800, tight tracking at large sizes, scale ratio 1.25. Body 16–17 px, weights 400 and 600. Prices in weight 600 with tabular figures. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Rounded product cards on the cream page, separated by space; a soft warm shadow only on hover. Section bands alternate `--paper` and `--surface`.

## Spacing and density
Comfortable: 8 px base, 24 px gutters, 64 px between sections.

## Components
Product cards with photo, name, price per size and an Add button; out-of-stock sizes shown and disabled, never hidden. Pill-shaped primary buttons in terracotta. A visible basket count. Ingredients and allergens as real text near the price.

## Interaction
Add to basket confirms on the button ("Added") and updates the count; no redirect. Quantity steppers with 44 px targets.

## Motion
A small bounce on Add (`--ease`), card lift on hover; both off under reduced motion.

## Responsive
Two product columns on phones, three to four on desktop. The basket button stays reachable at the bottom on phones.

## Do not
- Invent reviews, ratings, "only 2 left" or sales counters.
- Use stock photos for products you sell.
- Put allergens only in an image.
- Hide delivery costs until checkout.
