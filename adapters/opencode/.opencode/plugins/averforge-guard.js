// Averforge safety hook for OpenCode V2. Installed by `python scripts/kit.py guard opencode <project>`.
// OpenCode loads .js files in .opencode/plugins/ and calls the default export's setup()
// (opencode.ai/docs/build/plugins). Every permission check it makes for an allow or ask goes to
// .averforge-guard/risk_gate.py --target opencode, which can turn it into ask. This never allows what OpenCode
// would ask or deny. With no python3 or python, or if the gate fails, the call is denied (fail closed).
import { spawn } from "node:child_process"
import { fileURLToPath } from "node:url"

const SCRIPT = fileURLToPath(new URL("../../.averforge-guard/risk_gate.py", import.meta.url))
const NO_PYTHON = "averforge risk gate: python3 or python not found, so this tool call cannot be checked. Blocked."

function run(cmd, args, input, cwd) {
  return new Promise((resolve) => {
    let out = "", err = ""
    const p = spawn(cmd, args, { cwd, windowsHide: true })
    const timer = setTimeout(() => p.kill(), 15000)
    const done = (code, why = "") => { clearTimeout(timer); resolve({ code, out, err: err || why }) }
    p.on("error", (e) => done(-1, e.message))
    p.on("close", (code) => done(code ?? -1))
    p.stdout.on("data", (d) => (out += d))
    p.stderr.on("data", (d) => (err += d))
    p.stdin.on("error", () => {})
    p.stdin.end(input)
  })
}

let python
async function gate(check, cwd) {
  for (const p of python ? [] : ["python3", "python"]) {
    if ((await run(p, ["-c", ""], "", cwd)).code === 0) { python = p; break }
  }
  if (!python) return { effect: "deny", message: NO_PYTHON }
  const r = await run(python, ["-I", SCRIPT, "--target", "opencode"], JSON.stringify(check), cwd)
  if (r.code !== 0) return { effect: "deny", message: `averforge risk gate failed (${r.err.trim() || `exit ${r.code}`}). Blocked.` }
  if (!r.out.trim()) return {}
  try { return JSON.parse(r.out) } catch { return { effect: "deny", message: "averforge risk gate: its answer could not be read. Blocked." } }
}

export default {
  id: "averforge-guard",
  async setup(ctx) {
    const cwd = ctx.location.directory
    await ctx.permission.hook("evaluate", async (event) => {
      const answer = await gate({ action: event.action, resources: event.resources, agent: event.agent, cwd }, cwd)
      if (answer.effect === "deny" || answer.effect === "ask") {
        event.effect = answer.effect
        event.message = answer.message
      }
    })
  },
}
