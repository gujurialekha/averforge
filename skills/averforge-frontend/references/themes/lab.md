# Lab

Slug: lab
Fits: science and research platforms, data and analytics products, ML tooling, bioinformatics, academic tools
Audience: researchers and analysts who need to trust the numbers and trace where they came from
Use: all day
Paper: light
Display: Spectral (SIL OFL 1.1)
Body: Red Hat Text (SIL OFL 1.1)
Mono: Red Hat Mono (SIL OFL 1.1)
Accent: cobalt
Keywords: science, research, data, analytics, ML, machine learning, experiment, lab, notebook, charts, academic, dataset

A clean bench with a faint green-grey cast, a scholarly serif for headings and a precise sans for data. Cobalt marks actions and selections; charts use their own categorical palette, never the accent.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested). A dark block follows `prefers-color-scheme`; offer a manual switch too.

```css
:root {
  --paper: oklch(97.5% 0.008 160);
  --surface: oklch(99.5% 0.004 160);
  --ink: oklch(22% 0.02 170);
  --muted: oklch(44% 0.02 170);
  --rule: oklch(87% 0.012 165);
  --accent: oklch(45% 0.15 265);
  --accent-ink: oklch(99% 0.002 265);
  --focus: oklch(50% 0.17 265);
  --success: oklch(44% 0.11 150);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(47% 0.17 27);
  --font-display: "Spectral", Georgia, serif;
  --font-body: "Red Hat Text", system-ui, sans-serif;
  --font-mono: "Red Hat Mono", ui-monospace, monospace;
  --radius: 6px;
  --radius-control: 4px;
  --row-height: 34px;
  --content-width: 90rem;
  --ease: cubic-bezier(0.2, 0, 0, 1);
  --duration-quick: 100ms;
  --duration-base: 180ms;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: oklch(17% 0.012 170);
    --surface: oklch(21% 0.014 170);
    --ink: oklch(93% 0.01 165);
    --muted: oklch(73% 0.014 165);
    --rule: oklch(33% 0.014 170);
    --accent: oklch(76% 0.12 265);
    --accent-ink: oklch(17% 0.02 265);
    --focus: oklch(78% 0.11 265);
    --success: oklch(78% 0.13 150);
    --warning: oklch(83% 0.12 80);
    --danger: oklch(74% 0.14 25);
  }
}
```

## Type
Display serif at 500–600 for page and section titles; scale 1.2. Body 15 px at 400 and 500. Numbers tabular; units always shown; the mono face for IDs, parameters and code. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Panels on `--surface` with 1 px `--rule` borders; charts sit on the panel, not on extra cards. One elevation for popovers.

## Spacing and density
Compact to medium: 4 px base, 12–16 px panel padding, 24 px between panels.

## Components
Data tables with sortable headers and column units. Charts with direct labels, axis titles and a data-table alternative. Run and experiment headers with status, owner and timestamps. Parameter forms in two columns with mono values.

## Interaction
Every chart and table can be exported or linked with its filters. Long jobs show progress and can be left and resumed. Comparisons keep the same axes.

## Motion
Data transitions under 200 ms; no animated chart entrances.

## Responsive
Desktop first in practice, but every page reads on a phone: charts reflow to one column and tables scroll inside their container.

## Do not
- Use the accent as a chart series colour.
- Truncate numbers or drop units to save space.
- Use dual-axis charts without labelling both axes.
- Animate charts on load.
