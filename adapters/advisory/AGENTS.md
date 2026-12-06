# Averforge safety rules

Advisory, not enforced: this agent has no pre-tool hook the averforge risk gate can use, so these rules hold only as
far as the agent follows them. Agents with a hook get the same rules enforced by `.averforge-guard/risk_gate.py`.

Stop and ask the user, and wait for a yes, before you:
- commit, push, merge, tag or release; deploy, publish a package or push an image;
- apply or destroy infrastructure (terraform, tofu, pulumi), change a cluster (kubectl, helm) or run a cloud CLI (aws, gcloud, az);
- run a database migration against anything but a local database, or send destructive SQL;
- delete recursively outside build output folders (`node_modules`, `dist`, `build`, `coverage`);
- add a new package (`npm install <name>`, `pip install <name>`, `cargo add`); restoring a lockfile is fine;
- read `.env` files, keys, certificates, cloud credentials or `~/.ssh`;
- edit `.git/`, `.averforge-guard/`, any coding agent's config folder, editor settings or an MCP server config;
- run a security scanner, or send a request that can change data, to a host that is neither local nor listed under
  `## Run` in `.averforge/state.md`.

Project memory in `.averforge/memory/` is written only through `averforge_check.py memory`, by the coordinator, after
a task's evidence passes.
