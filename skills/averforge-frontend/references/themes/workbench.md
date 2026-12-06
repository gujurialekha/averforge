# Workbench

Slug: workbench
Fits: developer tools, CLIs with a web console, observability, infrastructure dashboards, API platforms
Audience: engineers who live in terminals and editors and want facts, commands and logs without decoration
Use: all day
Paper: dark
Display: JetBrains Mono (SIL OFL 1.1)
Body: Source Sans 3 (SIL OFL 1.1)
Mono: JetBrains Mono (SIL OFL 1.1)
Accent: amber
Keywords: developer, devtools, CLI, terminal, API, logs, observability, infrastructure, deploy, console, dark, code, platform

A dark workbench lit by one warm amber, like a terminal with good manners. Headings are set in the monospace face so commands, IDs and headings share one voice; body copy stays in a readable sans so documentation doesn't feel like a log file.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(16% 0.008 250);
  --surface: oklch(20% 0.01 250);
  --ink: oklch(92% 0.01 90);
  --muted: oklch(72% 0.012 90);
  --rule: oklch(32% 0.012 250);
  --accent: oklch(84% 0.15 85);
  --accent-ink: oklch(18% 0.02 85);
  --focus: oklch(86% 0.14 85);
  --success: oklch(80% 0.15 145);
  --warning: oklch(85% 0.11 75);
  --danger: oklch(72% 0.15 25);
  --font-display: "JetBrains Mono", ui-monospace, monospace;
  --font-body: "Source Sans 3", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --radius: 6px;
  --radius-control: 4px;
  --row-height: 30px;
  --content-width: 80rem;
  --ease: cubic-bezier(0.3, 0, 0, 1);
  --duration-quick: 90ms;
  --duration-base: 150ms;
}
```

## Type
Display in the mono face at weight 600, sizes kept modest (scale 1.2) so headings don't shout. Body 15 px at 400 and 600. Code blocks in the mono face at 13–14 px with a visible copy button and line wrapping off. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Tonal steps instead of borders: `--paper` for the page, `--surface` for panels, `--rule` for the few dividers. No shadows on a dark ground; dialogs get a 1 px `--rule` outline.

## Spacing and density
Compact: 4 px base. Log and table rows at `--row-height`. Generous space only around the one command or status the page is about.

## Components
Command blocks with a copy button and the shell prompt outside the selectable text. Status as text plus a coloured square, never colour alone. Tabs for environments. Primary button amber with dark ink; secondary is a `--rule` outline.

## Interaction
Every page reachable by URL with state in the query string, so links can be pasted into tickets. Keyboard shortcuts listed under `?`. Copy actions confirm in place ("Copied"), not in a toast.

## Motion
Only state changes: `--duration-quick` for hover and focus, a 150 ms fade for panels. Spinners only after 400 ms of waiting.

## Responsive
Wide content (logs, tables, code) scrolls inside its own container. The left navigation collapses to a menu button below 56rem. Font sizes don't drop below 14 px on small screens.

## Do not
- Use neon green on black or a fake terminal window as decoration.
- Put a command in an image or anywhere it can't be copied.
- Use the amber for anything except the primary action, links and focus.
- Animate log lines in.
