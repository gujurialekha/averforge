# Security

## Reporting a vulnerability

Please report security problems privately through GitHub: open the **Security** tab of this repository and choose **Report a vulnerability**. Don't open a public issue.

Include what you found, how to reproduce it, and which tool you used it with (Claude Code, Codex, Copilot and so on). You should get a first reply within seven days.

Things worth reporting:
- a way to get a risky command or protected-file edit past `hooks/risk_gate.py`;
- a skill, role or agent instruction that leads an AI tool to push, deploy, delete data or read secrets without asking;
- a guardrail file in `guardrails/` that weakens a tool's defaults instead of tightening them.

## Supported versions

Only the latest release tag gets fixes. Pin a tag when you install, and update it when a fix ships.

## What the kit does and doesn't protect

- `hooks/risk_gate.py` is a safety net, not a sandbox. It reads each tool call before it runs and asks (or blocks, in tools that can't ask) before risky commands and edits to protected files. It can't see what a script does inside (`npm run deploy`).
- The skills and role files tell the AI tool what it may do. An AI tool can still make mistakes, so keep your tool's sandbox and permission settings on, and keep CI as the only path to production.
- The kit has no runtime dependencies, makes no network calls and collects no data. Every script uses only the Python standard library:
  - `hooks/risk_gate.py` reads one tool call from stdin and prints a decision. It writes nothing.
  - `scripts/averforge_check.py` reads files under the project folder and writes nothing.
  - `scripts/kit.py guard` copies files into the project you name and never overwrites an existing file. `kit.py build` writes only generated files inside this repository.
  - The CI templates run with read-only permissions and need no secrets.
  - The eval scaffold scripts write a few small files into an empty temporary folder, and run only when you pass `--scaffold`.
- Read `skills/`, `claude/`, `hooks/` and `guardrails/` before installing, as you would for any plugin.
