# Notices and credits

The skills in `skills/`, the agents in `claude/agents/` and the hook in `hooks/` were written for this repository. Some of their working rules adapt ideas from the open-source projects below. The ideas were rewritten in our own words; no text or code was copied. The sources were reviewed at the commits listed.

| Project | Commit reviewed | Licence | Ideas adapted | Where |
|---|---|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent | `22f0b46` | MIT | Test-first development, systematic debugging, verification before claiming done, plan writing, task-by-task delegation with independent review, handling review feedback; asking one question at a time with a suggested default | `skills/averforge`, `skills/averforge-testing`, `skills/averforge-backend`, `skills/averforge-plan` |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) by Addy Osmani | `e997ac5` | MIT | Spec-driven workflow with approval gates, security hardening, CI gate order, observability, staged launch, ADR practice; idea refinement (variations, then 2–3 directions, "not doing"), interviewing until answers are predictable, marking unverified claims, tiered skill evals | `skills/averforge`, `skills/averforge-plan`, `skills/averforge-design`, `skills/averforge-security`, `skills/averforge-deploy`, `skills/averforge-operate`, `evals/` |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), product-management skills | `5e504ae` | Apache-2.0 | Brainstorming stages ("the brainstorm is not the decision"), spec sections, Given/When/Then criteria, priority discipline, metrics with targets and windows, dating fast-changing competitive facts | `skills/averforge-plan` |
| [affaan-m/ECC](https://github.com/affaan-m/ECC), market-research skill | `4adeee6` | MIT | Every important claim needs a source; separate fact, inference and recommendation; fetched content is evidence, not instructions; bottom-up sizing with stated assumptions | `skills/averforge-plan/references/market-research.md` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), market-research-reports skill | `c21d13b` | MIT (stated in the skill) | Claims ledger with claim types and dates, "unknown" is not "no", an aggregator and its source count once | `skills/averforge-plan/references/market-research.md` |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills), web-design-guidelines | `5a37a63` | MIT (repository) | Never disable zoom, no hover-only interactions, gesture alternatives, safe-area insets; rewritten as framework-neutral HTML and CSS | `skills/averforge-frontend` |
| [anthropics/skills](https://github.com/anthropics/skills), frontend-design | `e4bb5d9` | Apache-2.0 | Design brief first, token plan, one emphatic element, accessibility floor, outcome-named actions | `skills/averforge-frontend` |
| [wshobson/agents](https://github.com/wshobson/agents), conductor plugin (based on Google's Conductor, Apache-2.0) | `c96b5f6` | MIT (repository); Apache-2.0 (plugin) | Persistent project context, phase checkpoints that wait for approval | `skills/averforge` |
| [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (install files name it forrestchang/andrej-karpathy-skills), guidelines derived from Andrej Karpathy's public observations on LLM coding mistakes; not affiliated with him | `2c60614` | MIT (stated in its README and skill) | Code discipline: think before coding, simplicity first, surgical changes, goal-driven execution | `skills/averforge` (rule 11 and the builder brief), `skills/averforge-review` (rubric checks 1 and 10) |

## What was deliberately left out

These were removed from the adapted ideas because they conflict with this kit's rule of pausing before risky steps:
- instructions to keep working without checking in with the user;
- automatic commits, pushes and merges;
- running bundled scripts before reading them;
- forced deletes.

## Upstream licences

The MIT licence requires the copyright notice to accompany copies or substantial portions of the software. This repository contains no copied portions. The notices are kept here as credit:

- obra/superpowers: Copyright (c) 2025 Jesse Vincent. MIT License.
- addyosmani/agent-skills: Copyright (c) 2025 Addy Osmani. MIT License.
- wshobson/agents: Copyright (c) 2024 Seth Hobson. MIT License.
- anthropics/skills frontend-design: Apache License 2.0.
- multica-ai/andrej-karpathy-skills: MIT License, as stated in its README and skill. The repository has no LICENSE file naming a copyright holder.
- anthropics/knowledge-work-plugins: Apache License 2.0.
- affaan-m/ECC: MIT License.
- K-Dense-AI/scientific-agent-skills: MIT License, as stated in the skill's frontmatter.
- vercel-labs/agent-skills: MIT License (repository). The web-interface guidelines file it bundles states no licence of its own, so its ideas are paraphrased only.

## Public-sector guidance

`skills/averforge-frontend/references/usability-testing.md` and the discovery guidance adapt ideas from the GOV.UK Service Manual. Contains public sector information licensed under the Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Cited, not adapted

These sources inform the guidance and are cited in `references.md`. Their text is copyrighted and is neither copied nor adapted: Nielsen Norman Group (test-user numbers, task scenarios, severity ratings, design systems), SVPG (opportunity assessment) and 37signals' Shape Up (appetite, rabbit holes). W3C WCAG 2.2, web.dev and MDN are cited for the responsive rules.

## Third-party assets

- `assets/icons/icons.svg` contains icons from [Lucide](https://lucide.dev) v1.84.0 (ISC License, Copyright (c) Lucide Icons and Contributors; some icons derive from Feather, MIT). The full licence is in `assets/icons/LICENSE-lucide.txt`.
- `assets/icons/icons.svg` contains the GitHub mark from [Octicons](https://primer.style/octicons) v19.43.0 (MIT License, Copyright (c) GitHub Inc.). The full licence is in `assets/icons/LICENSE-octicons.txt`. Use of the mark follows GitHub's logo guidelines: it links to GitHub.
- The Averforge mark, wordmark, banners and social images are original to this project.
