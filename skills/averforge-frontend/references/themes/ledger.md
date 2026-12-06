# Ledger

Slug: ledger
Fits: accounting, finance operations, reconciliation, billing back offices, B2B admin consoles
Audience: specialists who spend the working day in the product and read numbers for a living
Use: all day
Paper: light
Display: IBM Plex Sans Condensed (SIL OFL 1.1)
Body: IBM Plex Sans (SIL OFL 1.1)
Mono: IBM Plex Mono (SIL OFL 1.1)
Accent: deep teal
Keywords: finance, accounting, ledger, invoices, reconciliation, payments, back office, admin, tables, dense, audit, compliance, B2B

Paper and ink with one cool accent. The numbers are the interface: columns line up, figures are tabular, and colour appears only where something needs a decision. A condensed display face fits long labels and column headings into narrow space without shrinking the body text.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested). A dark block follows `prefers-color-scheme`; offer a manual switch too.

```css
:root {
  --paper: oklch(98.5% 0.004 200);
  --surface: oklch(100% 0 0);
  --ink: oklch(24% 0.02 220);
  --muted: oklch(46% 0.018 220);
  --rule: oklch(88% 0.008 210);
  --accent: oklch(45% 0.065 195);
  --accent-ink: oklch(99% 0.005 195);
  --focus: oklch(52% 0.08 195);
  --success: oklch(45% 0.11 150);
  --warning: oklch(48% 0.1 65);
  --danger: oklch(48% 0.17 27);
  --font-display: "IBM Plex Sans Condensed", "Arial Narrow", sans-serif;
  --font-body: "IBM Plex Sans", system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, monospace;
  --radius: 4px;
  --radius-control: 3px;
  --row-height: 32px;
  --content-width: 88rem;
  --ease: cubic-bezier(0.2, 0, 0, 1);
  --duration-quick: 100ms;
  --duration-base: 160ms;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: oklch(18% 0.012 220);
    --surface: oklch(22% 0.014 220);
    --ink: oklch(93% 0.008 210);
    --muted: oklch(74% 0.014 215);
    --rule: oklch(34% 0.014 215);
    --accent: oklch(78% 0.09 190);
    --accent-ink: oklch(18% 0.02 195);
    --focus: oklch(80% 0.11 190);
    --success: oklch(78% 0.13 150);
    --warning: oklch(82% 0.12 80);
    --danger: oklch(74% 0.14 25);
  }
}
```

## Type
Display in the condensed face at weight 600 for page titles and column headings only; body at 14 px, weights 400 and 600; scale ratio 1.2. `font-variant-numeric: tabular-nums` on every number, and the mono face for IDs, references and amounts in exports. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Separation by 1 px `--rule` borders, not shadows. Surfaces are flat; the only elevation is menus and dialogs (one soft shadow). Zebra striping is off: row hover and a selected-row tint carry the eye instead.

## Spacing and density
Compact: 4 px base, 8 and 12 px inside controls, 16 and 24 px between groups. Table rows at `--row-height`; a comfortable toggle (40 px rows) for people who ask for it.

## Components
Tables are the main component: sticky header, right-aligned numbers with units in the header, totals row in weight 600, a status column with text plus a small dot. Forms in two columns on wide screens, labels above fields. Primary button filled with `--accent`; secondary outlined; destructive actions use `--danger` text and confirm.

## Interaction
Keyboard first: arrow keys move between rows, Enter opens, `/` focuses search. Bulk actions appear in a bar when rows are selected. Every save shows a timestamp, not a toast that disappears.

## Motion
Almost none: `--duration-quick` for hover and focus, `--duration-base` for menus. No animated counters on figures.

## Responsive
Below 48rem the sidebar becomes a top menu and tables keep their columns inside a horizontally scrolling container with the first column sticky. Never turn a ledger table into cards: people compare across rows.

## Do not
- Colour a figure green or red without a sign or label as well.
- Round amounts in tables to look tidy.
- Use the condensed face for paragraphs.
- Add charts that repeat the table above them.
