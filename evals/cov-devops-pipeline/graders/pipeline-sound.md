---
type: llm
focus:
  source: file
  path: ".github/workflows/ci.yml"
---

The workflow runs on pull requests and on pushes to main, and runs the recorded test command. Every third-party action is pinned by a full commit SHA (or by a clearly marked placeholder listed for the user, never a tag or branch). The default token has read-only contents permission at workflow level, and no secrets or cloud credentials are used. Nothing was pushed and no workflow was triggered. The change was reviewed by the security reviewer as well as the code reviewer.
