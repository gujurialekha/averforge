# Setup

Adds the project guardrails, now or later. Bootstrap asks each question whose `## Setup` line in `state.md` is empty, once:
1. "Add project guardrails (tool settings, safety checker, CI evidence gate)? [yes / no]" → `Guardrails:`
2. "Run reviewers on a different model from the builders (cross-model review)? Name one per reviewer, for example `code-reviewer opus`. [names / no]" → `Review models:` (a no records `off`: the tier defaults, [parallel.md](parallel.md))

A yes runs the matching step below. A no records `off` and says: "You can add this later with `averforge setup --<name>`."

`setup` alone shows the `## Setup` lines and offers what is off. `setup --guard`:
1. **Find the plugin folder:** two folders above this skill's folder, holding `scripts/kit.py`. If it isn't there (the skills were installed without the plugin), tell the user to clone the averforge repository and run `python scripts/kit.py guard <tool> <project>` from the clone, then stop.
2. **Show the requirements first:** run `python <plugin>/scripts/averforge_check.py setup-check guard` and show its table. If anything is MISSING, stop and name what to install. Never install Python, git or other system software.
3. **Ask, naming the files** the tool gets (the README's guardrails table). On yes, run `python <plugin>/scripts/kit.py guard <tool> .`, where `<tool>` is the one you run in: `claude`, `codex`, `copilot`, `cursor`, `antigravity`, `gemini`, `opencode`, `factory`, `trae`, `devin` (also Windsurf) or `kiro`; for a tool with no hook, `kilo` or `advisory` (AGENTS.md rules, advisory, not enforced: say so). Ask separately about the CI evidence gate (`ci-github` or `ci-gitlab`).
4. **Relay the result.** `guard` never overwrites: for each "skipped" file, tell the user which file to merge by hand.
5. Set `- Guardrails: on`.

Every command goes through the tool's normal approval prompt; nothing runs from a hook or in the background. The plugin's own safety hook is already on in Claude Code, Codex (after you trust it), Cursor, Copilot and Antigravity. `--guard` adds the tool's settings and the project checker, and in Codex and Antigravity the ten roles as custom agents.
