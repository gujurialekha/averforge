import { readFileSync } from "node:fs";
import path from "node:path";

// Page bodies are kept as the reviewed HTML they were before the move to Next (same markup, same classes, same
// relative URLs), read at build time. kit.py checks the install panels in landing.html against scripts/agents.json.
// ponytail: HTML fragments, not JSX; convert a section to JSX only when it needs React state.
export function content(name: "landing.html" | "not-found.html"): string {
  return readFileSync(path.join(process.cwd(), "src", "content", name), "utf8");
}
