export const meta = {
  name: 'review',
  description: 'Averforge Step 6: run the reviewers a task tier names, in parallel, on the diff and evidence the master already wrote',
  whenToUse: 'Called by the averforge skill after Step 5, with {task, tier, goal, criteria, checklist, screenshots, ui}. Review only: fix rounds and state stay with the master.',
  phases: [{ title: 'Review', detail: 'blind reviewers from skills/averforge/references/briefs.md' }],
}

// Briefs and verdicts follow skills/averforge/references/briefs.md and
// skills/averforge-review/references/review-rubric.md ("Output format") and design-scorecard.md. Keep them in step.
const usage = 'args: {task: "T3", tier: "lite"|"standard"|"enterprise", goal: "<one sentence>", ' +
  'criteria: ["AC-001 ..."], checklist: ["API-03 <row text>"], screenshots: true | "<waiver: who, date>" (omit if no screens), ' +
  'ui: ["<screen: states>"] (when triage says "Design review: required"; adds design-reviewer at any tier), ' +
  'models: {"code-reviewer": "opus"} (optional, from "Review models:" in state.md ## Setup)}'

let a = args
if (typeof a === 'string') {
  try { a = JSON.parse(a) } catch (e) { throw new Error(`review: args is not JSON. ${usage}`) }
}
if (!a || typeof a !== 'object') throw new Error(`review: no args. ${usage}`)
const { task, tier, goal, criteria, checklist = [], screenshots, ui, models = {} } = a
if (typeof task !== 'string' || !/^[\w.-]+$/.test(task)) throw new Error(`review: task must be a task ID like T3. ${usage}`)
if (!['lite', 'standard', 'enterprise'].includes(tier)) throw new Error(`review: tier must be lite, standard or enterprise. ${usage}`)
if (typeof goal !== 'string' || !goal.trim()) throw new Error(`review: goal is required. ${usage}`)
if (!Array.isArray(criteria) || !criteria.length) throw new Error(`review: criteria must list the acceptance criteria. ${usage}`)
if (ui !== undefined && (!Array.isArray(ui) || !ui.length)) throw new Error(`review: ui must list the screens and states. ${usage}`)
if (!models || typeof models !== 'object' || Array.isArray(models) || !Object.values(models).every(m => typeof m === 'string' && m)) throw new Error(`review: models must map reviewer names to model names. ${usage}`)

const ev = `.averforge/evidence/${task}`
const bullets = xs => xs.map(x => `- ${x}`).join('\n')

const VERDICT = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'pass with notes', 'fail', 're-triage'] },
    blocking: {
      type: 'array',
      items: {
        type: 'object',
        properties: { location: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' }, if_ignored: { type: 'string' } },
        required: ['location', 'problem', 'fix'],
      },
    },
    notes: { type: 'array', items: { type: 'string' } },
    gates: { type: 'array', items: { type: 'string' } },  // design-reviewer only: "G1 pass", "G3 n/a (...)"
    scores: { type: 'object', additionalProperties: { type: 'integer', minimum: 1, maximum: 5 } },  // design-reviewer only
    not_verified: { type: 'array', items: { type: 'string' } },
    finding_tags: { type: 'array', items: { type: 'string' } },
    checklist_satisfied: {
      type: 'array',
      items: { type: 'object', properties: { id: { type: 'string' }, evidence: { type: 'string' } }, required: ['id', 'evidence'] },
    },
  },
  required: ['verdict', 'blocking', 'notes', 'finding_tags', 'checklist_satisfied'],
}

const liteBrief = `Tier: Lite. Review the diff; open other files only to check a line the diff changes, or to grep the callers of a public signature, schema, route or contract it changes.
Change under review: ${goal}
Diff: ${ev}/diff.patch
Evidence: ${ev}/
Do not read .averforge/plans/ or agent reports.
Judge against: the averforge-review review rubric, plus the acceptance criteria below.
Acceptance criteria:
${bullets(criteria)}
If the diff changes anything other than docs, tests, copy, styles or images, or more than three files, return "re-triage" instead of a verdict.
Return the verdict in the rubric's output format.`

const waived = typeof screenshots === 'string' && screenshots.trim() ? screenshots.trim() : ''
const screens = ui
  ? 'New screens and visual changes: design-reviewer reviews them; skip rubric check 11.\n'
  : screenshots === true
    ? `New screens and visual changes: screenshots in ${ev}/browser/; apply rubric check 11 with the design scorecard's gates.\n`
    : waived ? `Screenshots waived for this task by ${waived}: judge the code and the brief.\n` : ''

const designBrief = `Change under review: ${goal}
Screens and states in scope:
${bullets(ui || [])}
Design brief: docs/design/brief.md
Screenshots: ${waived ? `waived for this task by ${waived}: judge the code and the brief.` : `${ev}/browser/ (<screen>-<width>-<state>.png at 320, 768 and 1280 px)`}
UI checks: the ui-lint output and any rendered-check output (axe, overflow, inventory diff) in ${ev}/
Diff: ${ev}/diff.patch
Do not read .averforge/plans/ or agent reports.
Judge against: the averforge-review design scorecard, plus the acceptance criteria below.
Acceptance criteria:
${bullets(criteria)}
Return the verdict in the scorecard's output format.`

const fullBrief = `Change under review: ${goal}
Checklist items in scope (row text pasted):
${bullets(checklist.length ? checklist : ['none'])}
Diff: ${ev}/diff.patch  (written by the master; read the changed files around it as needed)
Evidence: ${ev}/  (test, build, lint and scanner output captured by the master)
Codemap: .averforge/codemap.md, if it exists; use it to find the callers of anything public the diff changes.
${screens}Do not read .averforge/plans/ or agent reports. Judge only the diff, the code and the evidence.
Judge against: averforge-review review rubric, plus the acceptance criteria below.
Acceptance criteria:
${bullets(criteria)}
Return the verdict in the rubric's output format.`

const reviewers = {
  lite: [{ name: 'code-reviewer', brief: liteBrief, model: 'sonnet' }],
  standard: [{ name: 'code-reviewer', brief: fullBrief }],
  enterprise: [{ name: 'code-reviewer', brief: fullBrief }, { name: 'security-reviewer', brief: fullBrief }],
}[tier]
if (ui) reviewers.push({ name: 'design-reviewer', brief: designBrief })

phase('Review')
// A model named in state.md ("Review models:") wins over the tier default; record it on the summary's Review line.
const results = await parallel(reviewers.map(r => ({ ...r, model: models[r.name] || r.model })).map(r => () =>
  agent(r.brief, { label: `${r.name} ${task}`, phase: 'Review', agentType: `averforge:${r.name}`, schema: VERDICT, ...(r.model ? { model: r.model } : {}) })
    .then(v => v && { reviewer: r.name, model: r.model || 'default', ...v })))

const done = results.filter(Boolean)
const all = done.map(r => r.verdict)
const verdict = done.length < reviewers.length ? 'incomplete'
  : all.includes('fail') ? 'fail'
    : all.includes('re-triage') ? 're-triage'
      : all.includes('pass with notes') ? 'pass with notes' : 'pass'
if (verdict === 'incomplete') log(`review: ${reviewers.length - done.length} reviewer(s) did not return a verdict; run them again before closing ${task}`)

return { task, tier, verdict, reviews: done }
