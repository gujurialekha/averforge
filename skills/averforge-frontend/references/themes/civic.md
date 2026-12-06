# Civic

Slug: civic
Fits: public services, government and council sites, utilities, permits and applications, form-heavy transactions
Audience: everyone, including people in a hurry, with assistive technology, or with little confidence online
Use: now and then
Paper: light
Display: Public Sans (SIL OFL 1.1)
Body: Public Sans (SIL OFL 1.1)
Mono: Source Code Pro (SIL OFL 1.1)
Accent: strong blue
Keywords: government, public service, council, civic, permit, application, utility, forms, accessibility, plain, transaction, benefits

Plain, sturdy and trustworthy. Black type on white, one strong blue for links and actions, and a heavy focus ring nobody can miss. It looks like a service that works, not a brand that sells.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(100% 0 0);
  --surface: oklch(97% 0.003 250);
  --ink: oklch(15% 0.01 260);
  --muted: oklch(40% 0.012 260);
  --rule: oklch(80% 0.006 260);
  --accent: oklch(42% 0.14 255);
  --accent-ink: oklch(99% 0 0);
  --focus: oklch(45% 0.14 255);
  --success: oklch(42% 0.1 150);
  --warning: oklch(46% 0.1 60);
  --danger: oklch(46% 0.18 27);
  --font-display: "Public Sans", system-ui, sans-serif;
  --font-body: "Public Sans", system-ui, sans-serif;
  --font-mono: "Source Code Pro", ui-monospace, monospace;
  --radius: 0px;
  --radius-control: 0px;
  --row-height: 44px;
  --content-width: 40rem;
  --ease: linear;
  --duration-quick: 0ms;
  --duration-base: 100ms;
}
```

## Type
One family. Body 19 px on desktop and 16 px on phones, weight 400; headings at 700, scale 1.25. Links underlined, always. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
No cards and no shadows. Sections separated by space and headings; a 1 px `--rule` only under the page header and above the footer. Inset text with a thick left border for important notes.

## Spacing and density
Comfortable: 4 px base with a 16/24/32 px rhythm. Fields 44 px tall with 16 px between label and field.

## Components
The question as the page heading, then hint text, then the field. Error message above the field in `--danger` with a thick left bar. Buttons are rectangles with a 2 px bottom shadow in a darker shade for depth. A summary page to check answers before sending.

## Interaction
Pages work without JavaScript. Back always works. Session time limits warn two minutes ahead. The focus ring is a thick outline in `--focus`, and focused links also get a thicker underline.

## Motion
None, beyond instant state changes.

## Responsive
One column at every width, capped at `--content-width` for reading. Nothing hidden on phones.

## Do not
- Use rounded pill buttons, gradients or illustration as decoration.
- Write "click here" or put actions in icons without text.
- Split one question across several fields when one will do.
- Ask for information the service doesn't need.
