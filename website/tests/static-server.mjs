// Serves out/ under /averforge/, as GitHub Pages does: directories map to index.html, unknown paths get 404.html.
import http from "node:http";
import { readFile, stat } from "node:fs/promises";
import path from "node:path";

const OUT = path.resolve(import.meta.dirname, "../out"); // npm run build first
const PREFIX = "/averforge";
const PORT = Number(process.env.PORT || 4173);
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8",
  ".md": "text/markdown; charset=utf-8", ".xml": "application/xml", ".webmanifest": "application/manifest+json" };

async function file(p) {
  try {
    const s = await stat(p);
    return s.isDirectory() ? file(path.join(p, "index.html")) : p;
  } catch {
    return null;
  }
}

http.createServer(async (req, res) => {
  const url = decodeURIComponent(new URL(req.url, "http://x").pathname);
  if (!url.startsWith(PREFIX)) { res.writeHead(302, { location: `${PREFIX}/` }).end(); return; }
  const target = path.join(OUT, url.slice(PREFIX.length));
  const found = target.startsWith(OUT) ? await file(target) : null;
  const served = found ?? path.join(OUT, "404.html");
  res.writeHead(found ? 200 : 404, { "content-type": TYPES[path.extname(served)] ?? "application/octet-stream" });
  res.end(await readFile(served));
}).listen(PORT, "127.0.0.1", () => console.log(`http://127.0.0.1:${PORT}${PREFIX}/`));
