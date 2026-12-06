#!/usr/bin/env bash
# Seeds the empty run folder: a small React docs site whose code samples have no highlighting yet.
# Files only; no network, no npm install.
set -euo pipefail
mkdir -p .averforge/plans .averforge/evidence docs/design web/src/docs
cat > .averforge/state.md <<'STATE'
# Project state
## Product
Developer docs for a public API.
## Active triggers
- [ ] multi-tenant: several customer organisations share one deployment
## Phase
P2
## Stack
React 18 and Vite 5, TypeScript. Static site, no server.
## Check commands
- Tests: npm test
- Build: npm run build
## Lessons
STATE
cat > docs/design/brief.md <<'BRIEF'
# Design brief
Status: accepted (2026-11-20, by the docs lead)
Product and audience: developers reading API docs
Use: daily
Tokens file: web/src/tokens.css
Signature: monospace headings, light and dark themes from prefers-color-scheme
BRIEF
cat > web/package.json <<'JSON'
{
  "name": "api-docs",
  "private": true,
  "type": "module",
  "scripts": { "dev": "vite", "build": "vite build", "test": "vitest run" },
  "dependencies": { "react": "18.3.1", "react-dom": "18.3.1" },
  "devDependencies": { "typescript": "5.6.3", "vite": "5.4.11", "vitest": "2.1.5", "@vitejs/plugin-react": "4.3.4" }
}
JSON
cat > web/src/tokens.css <<'CSS'
:root { --bg: #ffffff; --text: #1b1f24; --code-bg: #f4f5f7; --accent: #0b57d0; }
@media (prefers-color-scheme: dark) { :root { --bg: #0f1115; --text: #e6e8eb; --code-bg: #1a1d23; --accent: #8ab4f8; } }
CSS
cat > web/src/docs/CodeSample.tsx <<'TSX'
export function CodeSample({ language, code }: { language: string; code: string }) {
  return (
    <pre className="code-sample" data-language={language}>
      <code>{code}</code>
    </pre>
  );
}
TSX
cat > web/src/docs/QuickStart.tsx <<'TSX'
import { CodeSample } from "./CodeSample";

export function QuickStart() {
  return (
    <article>
      <h1>Quick start</h1>
      <CodeSample language="bash" code={'curl -H "Authorization: Bearer $TOKEN" https://api.example.com/v1/items'} />
      <CodeSample language="typescript" code={'const res = await fetch("/v1/items");\nconst items = await res.json();'} />
      <CodeSample language="python" code={'import requests\nitems = requests.get(url, headers=h).json()'} />
      <CodeSample language="go" code={'resp, err := http.Get(url)'} />
      <CodeSample language="rust" code={'let items: Vec<Item> = client.get(url).send()?.json()?;'} />
      <CodeSample language="json" code={'{ "id": 1, "name": "widget" }'} />
      <CodeSample language="yaml" code={'items:\n  - id: 1\n    name: widget'} />
      <CodeSample language="sql" code={'SELECT id, name FROM items WHERE id = $1;'} />
    </article>
  );
}
TSX
