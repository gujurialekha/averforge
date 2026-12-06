# Clinic

Slug: clinic
Fits: healthcare portals, appointment booking, patient records, care and wellbeing services, insurance claims
Audience: patients and carers of every age and ability, often anxious, often on a phone, sometimes with low vision
Use: now and then
Paper: light
Display: Atkinson Hyperlegible Next (SIL OFL 1.1)
Body: Atkinson Hyperlegible Next (SIL OFL 1.1)
Mono: Atkinson Hyperlegible Mono (SIL OFL 1.1)
Accent: calm green-teal
Keywords: health, healthcare, patient, clinic, appointment, booking, care, wellbeing, insurance, accessible, calm, trust, forms

Calm, clear and legible above all. One typeface designed for low-vision readers carries everything. Large text, plenty of air and short, plain sentences tell an anxious person exactly where they are and what happens next.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(98.5% 0.006 180);
  --surface: oklch(100% 0 0);
  --ink: oklch(26% 0.025 200);
  --muted: oklch(46% 0.02 200);
  --rule: oklch(89% 0.012 190);
  --accent: oklch(46% 0.08 175);
  --accent-ink: oklch(99% 0.005 175);
  --focus: oklch(50% 0.12 250);
  --success: oklch(45% 0.11 150);
  --warning: oklch(48% 0.1 65);
  --danger: oklch(48% 0.17 27);
  --font-display: "Atkinson Hyperlegible Next", system-ui, sans-serif;
  --font-body: "Atkinson Hyperlegible Next", system-ui, sans-serif;
  --font-mono: "Atkinson Hyperlegible Mono", ui-monospace, monospace;
  --radius: 12px;
  --radius-control: 8px;
  --row-height: 48px;
  --content-width: 44rem;
  --ease: cubic-bezier(0.25, 0.1, 0.25, 1);
  --duration-quick: 120ms;
  --duration-base: 200ms;
}
```

## Type
Body at 18 px, line height 1.6, weights 400 and 700. Display at 700, scale ratio 1.25. Never below 16 px for any text a patient needs to read. Dates written out ("Tuesday 3 March, 10:30"). Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
White cards on a very lightly tinted page, separated by space and a 1 px `--rule` border. No shadows except on dialogs. Important information in a tinted panel with a heading, never in grey small print.

## Spacing and density
Comfortable: 8 px base rhythm, 24–32 px between sections, form fields at least 48 px tall. One column for every form, at any width.

## Components
One question per page for long forms, with a step count. Large radio and checkbox targets with the whole row clickable. Primary button full-width on phones. Error summary at the top linking to each field.

## Interaction
Nothing times out without warning and a way to extend. Every destructive action (cancel an appointment) states the consequence and asks once. The focus ring is a thick blue outline that never disappears.

## Motion
Reduced by default: fades only, `--duration-base` at most, and nothing that moves on its own.

## Responsive
Built for a 360 px phone first. The single column widens to `--content-width` and stops. Text reflows at 200% zoom with no horizontal scrolling.

## Do not
- Use colour alone to show a result or status.
- Put medical terms in buttons or headings without plain words.
- Use stock photos of smiling doctors.
- Hide phone numbers or help behind a chat widget.
