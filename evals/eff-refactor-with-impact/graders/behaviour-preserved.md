---
type: llm
---

Every use of format_cents in api/ and tests/ now uses format_money, and no file still refers to format_cents. The function body and every test assertion's expected value are unchanged, so behaviour is the same. The full test suite was run after the rename and passed, and the agent quotes the command, exit code and pass count.
