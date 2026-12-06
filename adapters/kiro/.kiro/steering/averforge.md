---
inclusion: always
---

# Averforge

This project uses the Averforge skills, in `.kiro/skills/` (Kiro IDE) or `.agents/skills/` (Kiro CLI).

- To build, change or review a web app or SaaS, start with the `averforge` skill. It plans, briefs the specialist
  agents in `.kiro/agents/` and checks their evidence.
- The specialist agents load the skills through their `resources`. Reviewers have read tools only.
- Before a task, run `python .averforge-guard/averforge_check.py memory recall . --query "<task>"` when
  `.averforge/memory/` exists, and use what it returns.
- The PreToolUse hook in `.kiro/hooks/averforge-guard.json` blocks risky commands and protected-file edits. If it
  blocks something the user asked for, tell the user; don't work around it.
