# Design brief
Status: accepted v4 (2026-12-13, by user). Supersedes v3 (the dark-only cinematic landing page), which was removed with the old site.
Product and audience: Averforge website (`https://gujurialekha.github.io/averforge/`): the 11 skills, the 241-item Blueprint and the docs, for engineers, engineering managers, technical founders and AI engineers who use Claude Code, Codex or any SKILL.md agent. Next.js App Router static export (`output: "export"`, `basePath: "/averforge"`), built to `website/out/`; every page is generated from `skills/`, `averforge-blueprint.md`, `scripts/agents.json` and `CHANGELOG.md` at build time (`scripts/content.py`). No runtime server, no runtime API calls, no third-party requests.
Use: now and then (lookup) + marketing; docs read at length
Feel: exact, calm, workmanlike        Not: loud, playful, generic
References: CodeRabbit, borrow semantic token layering and docs "Copy page"; ponytail.dev, borrow the numbered section rail and logic-as-rows; gstack README, borrow evidence shown with its gaps. Full design system: ../../../design.md.
Directions considered: 1 Hallmark (custom from Workbench) + hallmark stamps; 2 Workbench as-is + mono display; 3 Editorial ledger + serif display   Chosen: 1, by user (2026-12-13)
Theme: custom (from workbench); changed: light base added, display Archivo at 112% width instead of JetBrains Mono, accent brand orange instead of amber, neutrals warmed to the logo's black, comfortable density for prose
Signature: hallmark stamps (mono uppercase IDs in 1 px boxes, 2 px radius) on every ID, phase, tier and trust fact, because Averforge is an ID-addressed standard and every mark is data. The install terminal ("forge block") stays dark in both themes.
Existing assets: assets/logo.svg (#1C1A17, #F28C28, #FFC06B), copied to public/img by `kit.py build`; openai.yaml brand_color #F28C28
Type: family Archivo (display 112% width, body 100%) + JetBrains Mono (IDs, code); both SIL OFL 1.1, self-hosted from @fontsource-variable (licences in public/fonts/); scale ratio 1.25; body 16 px; weights 400/500/600/750; tabular figures
Colour: neutral ramp warm (paper #FAF7F1 / #14120F); accent #A34A06 light, #F28C28 dark (primary action, links, focus light); focus #FFC06B dark; semantic success/warning/danger/info; dark mode yes (System / Light / Dark, no flash: inline script hashed into the CSP)
Space: base 4 px, density comfortable (prose) / compact (index rows 44 px), content max width 75rem (directory and docs 90rem), reading 42rem
Shape and depth: radius 2 (hallmarks) / 6 (controls) / 10 (panels); separation by rules (borders); elevation levels 3 (flat, overlay, dialog)
Icons: Lucide (lucide-react, ISC), 1.5 px stroke, 16/20 px; GitHub mark from Octicons (MIT)
Motion: 120 ms hover, 200 ms overlays, ease cubic-bezier(0.2,0,0,1); colour and border transitions only; none under reduced motion. Exception: the "How it works" animated SVG (spokes draw, artifacts travel, stamps press) loops with a Pause button and shows a still overview under reduced motion
Data display: rows 44 px, numbers right-aligned tabular, dates ISO (2027-06-30), IDs mono
States: empty and no-results say what to do next and name the filter to drop; the search index loads on first open with static skeleton rows; copy confirms in place, and says how to copy by hand when the clipboard is blocked
Voice: plain, specific, sourced, for example "241 items, each with an ID, a phase and the sources behind it."
Components: shadcn/ui (Radix primitives, MIT) chosen by the user for dialog, sheet, tabs, dropdown menu, checkbox and command (cmdk); restyled to these tokens in src/components/ui, default theme removed. Toasts are not used. Home JavaScript budget 240 kB gzip (React and Next are about 160 kB of it; the search dialog loads on first open).
Tokens file: src/styles/tokens.css

## Screens
| Screen | Job | Layout | States |
|---|---|---|---|
| Home (`/`) | Persuade | L1; lead: claim + install; grid: asymmetric 7/5 then rail + content; separation: rules; action: top + end; imagery: type only + the forge block | default |
| Directory (`/skills/`, `/blueprint/`) | Find | L6 + filters; lead: search + results; grid: sidebar 256 + results; separation: rules; action: inline; imagery: type only | default, items, no results |
| Skill detail (`/skills/<slug>/`) | Learn (reference) | D2; lead: name + install; grid: reading + facts aside; separation: rules; action: top; imagery: type only | default |
| Blueprint item (`/blueprint/<ID>/`) | Learn (reference) | D2; lead: ID + statement; grid: reading column; separation: rules; action: none (links); imagery: type only | default |
| Docs page (`/docs/...`) | Learn | D1; lead: task + first command; grid: 256 / reading / 224; separation: rules; action: copyable code; imagery: type only | default, install |
| How it works (home §01, `/docs/how-it-works/`) | Learn | Animated SVG (wide; tall on phones); lead: coordinator with the ten skills around it; motion: loops, pausable; action: pause, transcript; imagery: the SVG | playing, paused, reduced motion |
| Collections (`/collections/`) | Find | L5-lite; lead: collections; grid: cards; separation: cards; action: inline; imagery: type only | default |
| 404 | Recover | L8; lead: message + search; action: inline | default |
