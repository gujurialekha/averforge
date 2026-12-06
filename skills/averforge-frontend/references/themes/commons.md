# Commons

Slug: commons
Fits: non-profits, charities, community and membership organisations, co-operatives, campaigns, social platforms
Audience: supporters and members who want to see real people and real impact before they give time or money
Use: now and then
Paper: light
Display: Young Serif (SIL OFL 1.1)
Body: Work Sans (SIL OFL 1.1)
Mono: IBM Plex Mono (SIL OFL 1.1)
Accent: plum
Keywords: non-profit, charity, community, membership, co-operative, campaign, donate, volunteer, events, social, members, impact

Warm and human. A sturdy, friendly serif for headlines, an open sans for reading, and a deep plum for donating and joining. Real photos of real people; numbers about impact only with their source.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(97.5% 0.01 320);
  --surface: oklch(99.5% 0.004 320);
  --ink: oklch(23% 0.03 330);
  --muted: oklch(45% 0.03 330);
  --rule: oklch(87% 0.015 320);
  --accent: oklch(42% 0.12 340);
  --accent-ink: oklch(99% 0.005 340);
  --focus: oklch(48% 0.14 340);
  --success: oklch(44% 0.11 150);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(47% 0.17 27);
  --font-display: "Young Serif", Georgia, serif;
  --font-body: "Work Sans", system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, monospace;
  --radius: 8px;
  --radius-control: 6px;
  --row-height: 44px;
  --content-width: 68rem;
  --ease: cubic-bezier(0.25, 0.8, 0.25, 1);
  --duration-quick: 140ms;
  --duration-base: 240ms;
}
```

## Type
Display at its single weight, large, sentence case; scale 1.25. Body 17 px at 400 and 600. Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Photo sections and plain text sections alternate; cards only for events and stories, with a 1 px `--rule`. No shadows.

## Spacing and density
Comfortable: 8 px base, 64 px between sections.

## Components
A donate form with preset amounts as radio buttons plus an "other" field, the frequency choice, and what the money does. Event rows with date, place and a join button. Member areas with plain account settings.

## Interaction
Donating takes no more than two steps and states fees and Gift Aid (or local equivalent) plainly. Unsubscribe and cancel are as easy as joining.

## Motion
Light fades only.

## Responsive
One column on phones with the donate button reachable without scrolling far.

## Do not
- Show impact statistics without a source and a date.
- Use guilt or countdown pressure to drive donations.
- Make cancelling a membership harder than joining.
- Use stock photos of people presented as beneficiaries.
