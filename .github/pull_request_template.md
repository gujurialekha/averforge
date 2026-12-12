## What and why

<!-- One or two sentences. Link the issue. -->

## Checks

- [ ] `python scripts/kit.py build` left no generated file out of date
- [ ] `python scripts/kit.py check` passes
- [ ] `python -m unittest discover -s tests` passes
- [ ] `python hooks/risk_gate.py --self-test` passes

## If it applies

- [ ] Risk gate change: a new self-test case would have caught the problem
- [ ] Skill wording change: activation evals run (`evals/README.md`, "Skill activation"), or explain why not
- [ ] New tool support: its status in `scripts/agents.json` is `docs` until hook payloads are captured live
- [ ] User-visible change: a line under `## Unreleased` in `CHANGELOG.md`
