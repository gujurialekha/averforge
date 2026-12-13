# Agent icons

One-colour marks for the install tabs, named by the agent `id` in `scripts/agents.json`. An agent without a file here
is shown by name only (VS Code, Factory, Amp, Hermes Agent and "any other tool"). `website/scripts/content.py` keeps only each icon's
`viewBox` and path data and fails the build on any other markup.

| Files | Source | Licence |
|---|---|---|
| `zed.svg` | [Simple Icons](https://github.com/simple-icons/simple-icons) 16.41.0, `zedindustries` | CC0 1.0 (`LICENSE-simple-icons.txt`) |
| Every other `.svg` | [Lobe Icons](https://github.com/lobehub/lobe-icons) (`@lobehub/icons-static-svg` 1.107.0) | MIT, Copyright (c) 2023 LobeHub (`LICENSE-lobe-icons.txt`) |

The licences cover the drawings. The marks are trademarks of their owners, shown only to name the tool an install
command is for. Hermes Agent has no mark of its own in either set; the Nous Research company logo
(about 20 kB of path data) was left out. Lobe Icons' `amp` is the mark Amp used in 2025, not its current
wordmark, so Amp is left out too.
