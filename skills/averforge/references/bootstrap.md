# Bootstrap

Step 0 of the averforge skill, in full. Run it at the start of a session before loading the project state.

1. **Check the kit is complete.** The skills this one delegates to sit beside its folder: averforge-plan, averforge-design, averforge-backend, averforge-frontend, averforge-security, averforge-compliance, averforge-testing, averforge-deploy, averforge-operate and averforge-review (in Claude Code with the plugin, as `averforge:<name>`). If any is missing, say which and stop: "Averforge needs its other skills. Install them all with `npx skills add gujurialekha/averforge --skill '*'`, or install the averforge plugin." If a skill is listed twice (plugin and project copy, or a single-skill plugin) or `doctor` notes mixed versions, ask which to remove; never delete a skill folder yourself.
2. If `.averforge/state.md` doesn't exist, bootstrap:
   - Create `.averforge/plans/` and `.averforge/evidence/`, and `.averforge/.gitignore` with the lines `evidence/*/raw/` and `evidence/*/browser/`.
   - Copy [templates/state.md](../templates/state.md) to `.averforge/state.md` and [templates/checklist.md](../templates/checklist.md) to `.averforge/checklist.md`.
   - Tell the user what you created.
   - Ask which "Active triggers" in `state.md` apply, starting with multi-tenant. Tick only what the user confirms.
   - If the repository already has application code, run **assess** mode before anything else.
