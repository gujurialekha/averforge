---
name: Host report
about: Tell us how Averforge worked in your tool (Codex, Cursor, Copilot, Gemini CLI, Antigravity, Kiro, Goose...)
title: "Host report: <tool> <version>"
labels: host-report
---

Most tools show "No, built from its docs" in the **Tested** column of the README's install table. A report from a real install is how one moves to "verified". Fill in what you tried; leave the rest blank.

**Tool and version:** <!-- for example: Cursor 2.4.1, Codex CLI 0.98 -->
**Operating system:** <!-- Windows 11 / macOS 15 / Ubuntu 24.04 -->
**Averforge version:** <!-- from the plugin manifest, for example 2.1.0 -->
**How you installed it:** <!-- marketplace, npx skills add, local folder... -->

## What worked and what didn't

| Check | Result (works / fails / not tried) | Notes |
|---|---|---|
| The skills load and `averforge` can be called | | |
| `averforge status` runs and changes nothing | | |
| Roles run as subagents (or are played in turn) | | |
| Reviewers are read-only (no edits possible) | | |
| The safety hook's raw input for one shell call (paste it below; it lets us add your tool's live fixture) | | |
| `kit.py guard <tool>` installs; the agent asking to run `terraform apply` is stopped | | |
| An edit outside the active task's files is stopped (`.averforge/active-task`) | | |
| The CI evidence gate (`kit.py guard ci-github` / `ci-gitlab`) runs on a pull request | | |

## Anything else

<!-- Error messages, hook output, payload field names your tool sends. Remove secrets, tokens and personal data before posting. -->
