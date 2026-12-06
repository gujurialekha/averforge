# Primer

Slug: primer
Fits: education, learning platforms, courses, schools, tutoring, children's and family services
Audience: learners of mixed ages and reading levels, and the parents and teachers who support them
Use: now and then
Paper: light
Display: Lexend (SIL OFL 1.1)
Body: Lexend (SIL OFL 1.1)
Mono: Source Code Pro (SIL OFL 1.1)
Accent: clear blue with a coral focus
Keywords: education, learning, course, school, lesson, tutor, student, teacher, kids, family, progress, quiz

Bright, warm and easy to read. A typeface designed for reading fluency, a creamy page, a clear blue for actions and a coral focus ring that is impossible to lose. Progress is always visible and celebrated quietly.

## Tokens
Copy into the brief's tokens file. Every text pair meets 4.5:1 and the focus colour 3:1 (tested).

```css
:root {
  --paper: oklch(98% 0.012 95);
  --surface: oklch(100% 0 0);
  --ink: oklch(24% 0.03 270);
  --muted: oklch(45% 0.03 270);
  --rule: oklch(88% 0.015 90);
  --accent: oklch(48% 0.15 255);
  --accent-ink: oklch(99% 0.005 255);
  --focus: oklch(52% 0.16 30);
  --success: oklch(44% 0.11 150);
  --warning: oklch(47% 0.1 65);
  --danger: oklch(47% 0.17 27);
  --font-display: "Lexend", system-ui, sans-serif;
  --font-body: "Lexend", system-ui, sans-serif;
  --font-mono: "Source Code Pro", ui-monospace, monospace;
  --radius: 16px;
  --radius-control: 12px;
  --row-height: 48px;
  --content-width: 60rem;
  --ease: cubic-bezier(0.34, 1.2, 0.64, 1);
  --duration-quick: 140ms;
  --duration-base: 260ms;
}
```

## Type
One family. Body 18 px at 400 with wide letter-spacing as designed; headings at 600, scale 1.25. Short lines (about 60 characters). Self-host the fonts with their licence file; don't load them from a third-party font service.

## Surfaces, borders and shadows
Rounded cards on cream with a 2 px `--rule` border; the current lesson card in white with the accent border. No drop shadows.

## Spacing and density
Comfortable: 8 px base, large targets (48 px), 32 px between blocks.

## Components
Lesson cards with title, duration and progress. A progress bar with text ("3 of 8"). Quiz answers as large radio rows with clear right and wrong feedback in words and icons. Primary button blue; secondary outlined.

## Interaction
Feedback is immediate and kind: what was right, what to try. Nothing is timed unless the teacher sets it. Work saves automatically and says so.

## Motion
A small, springy confirmation on completed steps; off under reduced motion.

## Responsive
Phone and tablet first. Two columns of lesson cards from 40rem; one below.

## Do not
- Use colour alone for right and wrong answers.
- Use childish clip art for every age.
- Count down timers by default.
- Show leaderboards that rank children publicly.
