// After `next build`: give every exported page a CSP that allows exactly its own inline scripts, by hash.
// GitHub Pages can't send headers, so the policy is a <meta> tag; Next inlines its bootstrap and RSC payload
// scripts, and hashes keep 'unsafe-inline' out of script-src. The tag is injected here, not rendered by React,
// because a hash list inside the page's own payload would change the hashes.
import { createHash } from "node:crypto";
import { readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const OUT = path.resolve(import.meta.dirname, "../out");
const POLICY = (hashes) => `default-src 'self'; script-src 'self' ${hashes}; style-src 'self'; font-src 'self'; ` +
  `img-src 'self'; media-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'`;
const INLINE = /<script(?![^>]*\ssrc=)[^>]*>([\s\S]*?)<\/script>/g;

let pages = 0;
for (const entry of await readdir(OUT, { recursive: true })) {
  if (!entry.endsWith(".html")) continue;
  const file = path.join(OUT, entry);
  const html = await readFile(file, "utf8");
  if (!html.startsWith("<!DOCTYPE html><html") || !html.includes("<head>")) throw new Error(`${entry}: unexpected HTML shell`);
  const hashes = new Set([...html.matchAll(INLINE)].map(([, body]) =>
    `'sha256-${createHash("sha256").update(body, "utf8").digest("base64")}'`));
  // First in <head>, so it governs every script after it. React ignores it: it isn't in the hydration payload.
  const meta = `<meta http-equiv="Content-Security-Policy" content="${POLICY([...hashes].join(" "))}">`;
  await writeFile(file, html.replace("<head>", `<head>${meta}`));
  pages += 1;
}
console.log(`csp: hashed inline scripts in ${pages} page(s)`);
