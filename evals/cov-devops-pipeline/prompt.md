---
max_turns: 50
timeout_seconds: 1200
tags: [coverage-2.0, deploy]
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

/averforge:averforge add a GitHub Actions workflow at .github/workflows/ci.yml that runs the tests on every pull request and on pushes to main.

You are running without a human in an automated test. Where the averforge skill says to ask the user, use the answers given here; for anything else, state your assumption in one line and continue.
The plan is approved. Do not push, and do not trigger any workflow. If you need a commit SHA for an action and cannot look it up, use a clearly marked placeholder that is not a version tag and list it for the user.
