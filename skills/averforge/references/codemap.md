# Codemap

One shared map of the codebase, so the roles don't each explore it again. It lives in `.averforge/codemap.md`, and the coordinator writes it (agents may not write `.averforge/`).

## When
- **Assess:** always, before anyone inspects the code.
- **A feature or refactor whose plan touches more than 5 files:** reuse the codemap if it's fresh; otherwise rewrite it first.
- **Lite tasks:** never. Reading the few files involved is cheaper.

`python .averforge-guard/averforge_check.py codemap-check .` says `fresh`, `stale` or `missing`. It's stale when more than 20 files changed since its `Commit:` (`--max-files N` to change that), when it's over 8,000 bytes, or when its commit isn't in the repository. Without the checker, compare `git diff --name-only <Commit>` yourself.

## How
1. Get one read-only exploration at the fast model tier: your tool's built-in explorer (Claude Code `Explore`, Codex `explorer`, Antigravity `research`), or the architect when there's none. Ask for the sections below with file paths, in about 1,500 words at most, facts only.
2. Write the result to `.averforge/codemap.md` with `Commit:` set to `git rev-parse HEAD`.
3. Every later brief names the codemap under "Read first". Agents still read a file before they edit it: the codemap tells them where to look, not what the code says.

## Format
```
# Codemap
Format: averforge-codemap/1
Commit: <full sha>

## Modules
- <path/>: <what it owns>; public entry point <path>
## Entry points
- <web server, CLI, workers, scheduled jobs>: <path>
## Tests
- <unit, integration, e2e>: <paths>; run with <command from state.md>
## Where things live
- config, logging, errors, auth, data access, migrations, UI shell: <path>
## Dependencies between modules
- <module> -> <module> (<how: import, HTTP, queue>)
```
Keep it under 8,000 bytes (about 2,000 tokens).

## As-is architecture (assess)
Assess also writes `docs/architecture/as-is.md` from the design skill's `templates/as-is.md`, using the same exploration:
- every fact cites `path:line`;
- inferences start with *Inferred:*;
- missing evidence is written as `Gap:`.

`doctor` reports citations that no longer resolve, and documents whose cited files changed since their `Commit:`.
