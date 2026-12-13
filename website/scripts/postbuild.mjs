// After `next build`, two fixes to the static export in out/:
// 1. Next 16 writes route-segment prefetch files nested (skills/x/__next.skills/$d$slug/__PAGE__.txt) but its
//    client requests them flat (skills/x/__next.skills.$d$slug.__PAGE__.txt). A static host has no rewrites, so
//    write the flat copy next to each nested one; without it every prefetch is a 404.
// 2. Give every exported page a CSP that allows exactly its own inline scripts, inline style attributes and inline
// <style> elements (the animated SVGs), by hash. GitHub Pages can't send headers, so the policy is a <meta> tag; Next inlines its bootstrap
// and RSC payload scripts and Radix server-renders a few style attributes. Hashes keep 'unsafe-inline' out of both
// script-src and style-src. The tag is injected here, not rendered by React, because a hash list inside the page's
// own payload would change the hashes.
import { createHash } from "node:crypto";
import { copyFile, readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const OUT = path.resolve(import.meta.dirname, "../out");
const sha = (text) => `'sha256-${createHash("sha256").update(text, "utf8").digest("base64")}'`;
const POLICY = (scripts, styles) => `default-src 'self'; script-src 'self' ${scripts}; ` +
  `style-src 'self'${styles ? ` 'unsafe-hashes' ${styles}` : ""}; font-src 'self'; img-src 'self'; connect-src 'self'; ` +
  `object-src 'none'; base-uri 'none'; form-action 'none'`;
const INLINE = /<script(?![^>]*\ssrc=)[^>]*>([\s\S]*?)<\/script>/g;
const STYLE_ATTR = /\sstyle="([^"]*)"/g;
const STYLE_EL = /<style(?:\s[^>]*)?>([\s\S]*?)<\/style>/g; // the inline "How it works" SVGs carry their own <style>
const decode = (s) => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");

let flat = 0;
for (const entry of await readdir(OUT, { recursive: true })) {
  const parts = entry.split(path.sep);
  const at = parts.findIndex((p) => p.startsWith("__next."));
  if (at === -1 || at === parts.length - 1 || !entry.endsWith(".txt")) continue;
  await copyFile(path.join(OUT, entry), path.join(OUT, ...parts.slice(0, at), parts.slice(at).join(".")));
  flat += 1;
}
console.log(`postbuild: ${flat} flat copies of nested prefetch files`);

let pages = 0;
for (const entry of await readdir(OUT, { recursive: true })) {
  if (!entry.endsWith(".html")) continue;
  const file = path.join(OUT, entry);
  const html = await readFile(file, "utf8");
  if (!html.startsWith("<!DOCTYPE html><html") || !html.includes("<head>")) throw new Error(`${entry}: unexpected HTML shell`);
  const scripts = new Set([...html.matchAll(INLINE)].map(([, body]) => sha(body)));
  const styles = new Set([...[...html.matchAll(STYLE_ATTR)].map(([, value]) => sha(decode(value))), ...[...html.matchAll(STYLE_EL)].map(([, body]) => sha(body))]);
  // First in <head>, so it governs every script after it. React ignores it: it isn't in the hydration payload.
  const meta = `<meta http-equiv="Content-Security-Policy" content="${POLICY([...scripts].join(" "), [...styles].join(" "))}">`;
  await writeFile(file, html.replace("<head>", `<head>${meta}`));
  pages += 1;
}
console.log(`postbuild: CSP hashes for inline scripts and style attributes in ${pages} page(s)`);
