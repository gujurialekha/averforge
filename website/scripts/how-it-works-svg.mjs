// Draws the "How it works" story as self-contained, looping animated SVGs (CSS animation only, no script):
// - public/how-it-works/how-it-works-{light,dark}.svg: for the README, with the colours written in (committed);
// - src/generated/how-it-works-{wide,tall}.svg: inlined on the website, coloured with the site's CSS variables so
//   they follow its theme; wide from 48rem up, tall (stage above captions) on phones.
// One story file (src/content/how-it-works.json); colours from src/styles/tokens.css. Each file prefixes its classes
// and keyframes, so two inline copies on one page can't collide with each other or with the site's CSS.
// Usage: node scripts/how-it-works-svg.mjs [--check]   (--check: exit 1 when the committed README files are stale)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const story = JSON.parse(fs.readFileSync(path.join(root, "src/content/how-it-works.json"), "utf8"));
const tokens = fs.readFileSync(path.join(root, "src/styles/tokens.css"), "utf8");

// Timing (ms): about 75 s for the whole loop.
const LEAD = 500, HANDOFF = 1150, GATE = 800, HOLD = 2000;
const { cx, cy, width: SW, height: SH, you } = story.stage;
const STAMP_Y = cy - 140;
function timeline(scene) {
  let t = LEAD;
  const steps = scene.steps.map((s) => { const start = t; t += s.gate ? GATE : HANDOFF; return { ...s, start, end: t }; });
  return { steps, ms: t + HOLD };
}
const times = story.scenes.map(timeline);
const T = times.reduce((t, s) => t + s.ms, 0);
const pct = (ms) => `${Math.min(100, Math.max(0, (ms / T) * 100)).toFixed(3)}%`;

const at = (id) => (id === "averforge" ? { x: cx, y: cy } : id === "you" ? { x: you.x + 48, y: you.y + 18 } : story.stations.find((s) => s.skill === id));
/** Where a line between two places meets the edge of `id`: the hook ring for the coordinator, else the box. */
function edge(id, toward) {
  const p = at(id), q = at(toward), d = Math.hypot(q.x - p.x, q.y - p.y);
  const r = id === "averforge" ? 104 : id === "you" ? 52 : 44;
  return { x: +(p.x + ((q.x - p.x) / d) * r).toFixed(1), y: +(p.y + ((q.y - p.y) / d) * r).toFixed(1) };
}
const short = (id) => (id === "you" ? "you" : id === "averforge" ? "coordinator" : id.replace(/^averforge-/, ""));
export const stepText = (s) => (s.gate ? `Gate: ${s.gate}` : `${short(s.from)} → ${short(s.to)}: ${s.label}`);

/** The colour tokens of one theme: the :root values, with the dark block's on top for "dark". */
function palette(theme) {
  const read = (block) => Object.fromEntries([...block.matchAll(/--([a-z-]+):\s*(#[0-9A-Fa-f]{6})/g)].map((m) => [m[1], m[2]]));
  const dark = tokens.search(/^\[data-theme="dark"\]\s*\{/m); // the rule, not the mention in the header comment
  const light = read(tokens.slice(tokens.search(/^:root\s*\{/m), dark));
  return theme === "dark" ? { ...light, ...read(tokens.slice(dark)) } : light;
}
const siteColours = new Proxy({}, { get: (_, name) => `var(--${String(name)})` });

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
/** Greedy word wrap by character count (the fonts aren't known on GitHub, so this stays conservative). */
function wrap(text, max) {
  const lines = [""];
  for (const word of text.split(" ")) {
    const line = lines[lines.length - 1];
    if (line && (line + " " + word).length > max) lines.push(word);
    else lines[lines.length - 1] = line ? line + " " + word : word;
  }
  return lines;
}

const SANS = "Archivo, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif";
const MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
// Wide: stage left, captions right. Tall: stage on top, larger captions below (read on a phone at about half size).
const LAYOUTS = {
  wide: { W: 1280, H: 720, stageY: 64, panel: [SW + 24, 148], bar: [SW + 24, 690, 1280 - SW - 60], titleWrap: 24, capWrap: 38,
    size: { over: 14, title: 34, caption: 22, step: 15, head: 26, sub: 16 }, lh: { title: 40, caption: 29, step: 25 } },
  tall: { W: 800, H: 1290, stageY: 96, panel: [36, 770], bar: [36, 1262, 728], titleWrap: 26, capWrap: 40,
    size: { over: 19, title: 46, caption: 31, step: 22, head: 34, sub: 21 }, lh: { title: 52, caption: 41, step: 34 } },
};

function svg(c, p, L) {
  const css = [], groups = [];
  const k = (name) => `${p}${name}`; // every class and keyframe name carries the file's prefix
  let t0 = 0;
  story.scenes.forEach((scene, n) => {
    const { steps, ms } = times[n], t1 = t0 + ms;
    const involved = new Set(steps.flatMap((s) => [s.from, s.to]).filter(Boolean));
    const pairs = [...new Map(steps.filter((s) => s.from).map((s) => [[s.from, s.to].sort().join("|"), [s.from, s.to]])).values()];
    const gates = steps.filter((s) => s.gate);
    css.push(`@keyframes ${k(`v${n}`)}{0%,${pct(t0)}{opacity:0}${pct(t0 + 1)},${pct(t1 - 1)}{opacity:1}${pct(t1)},100%{opacity:0}}`,
      `.${k(`s${n}`)}{animation:${k(`v${n}`)} ${T}ms linear infinite}`,
      `@keyframes ${k(`d${n}`)}{0%,${pct(t0)}{stroke-dashoffset:1}${pct(t0 + 500)},100%{stroke-dashoffset:0}}`,
      `.${k(`s${n}`)} .${k("spoke")}{animation:${k(`d${n}`)} ${T}ms linear infinite}`);
    const parts = [];
    for (const [a, b] of pairs) {
      const q1 = edge(a, b), q2 = edge(b, a);
      parts.push(`<line x1="${q1.x}" y1="${q1.y}" x2="${q2.x}" y2="${q2.y}" pathLength="1" class="${k("spoke")}"/>`);
    }
    for (const s of story.stations.filter((st) => involved.has(st.skill))) {
      parts.push(`<g transform="translate(${s.x} ${s.y})"><rect x="-80" y="-26" width="160" height="52" rx="8" class="${k("on")}"/>` +
        `<text y="-7" class="${k("prefix")} ${k("ink")}">averforge-</text><text y="16" class="${k("name")} ${k("ink")}">${esc(short(s.skill))}</text></g>`);
    }
    if (involved.has("you")) parts.push(`<g transform="translate(${you.x} ${you.y})"><rect width="96" height="36" rx="18" class="${k("on")}"/><text x="48" y="24" class="${k("you")} ${k("ink")}">You</text></g>`);
    if (involved.has("averforge")) parts.push(`<rect x="${cx - 62}" y="${cy - 62}" width="124" height="124" rx="22" class="${k("core-on")}"/>`);
    steps.forEach((s, j) => {
      const a = t0 + s.start, b = t0 + s.end, id = `${n}_${j}`;
      if (s.gate) {
        const next = gates[gates.indexOf(s) + 1], w = s.gate.length * 12 + 28, out = next ? t0 + next.start : t1;
        css.push(`@keyframes ${k(`g${id}`)}{0%,${pct(a)}{opacity:0;transform:scale(1.35)}${pct(a + 300)},${pct(out - 1)}{opacity:1;transform:scale(1)}${pct(out)},100%{opacity:${next ? 0 : 1}}}`,
          `.${k(`g${id}`)}{animation:${k(`g${id}`)} ${T}ms linear infinite}`);
        if (s.hook) parts.push(`<circle cx="${cx}" cy="${cy}" r="98" class="${k("hook-ask")}"/>`);
        parts.push(`<g transform="translate(${cx} ${STAMP_Y})"><g class="${k("stamp")} ${k(s.tone)} ${k(`g${id}`)}"><rect x="${-w / 2}" y="-18" width="${w}" height="36" rx="3"/><text y="6">${esc(s.gate)}</text></g></g>`);
        return;
      }
      const from = edge(s.from, s.to), to = edge(s.to, s.from), w = s.label.length * 9.8 + 24;
      const dx = +(from.x - to.x).toFixed(1), dy = +(from.y - to.y).toFixed(1);
      css.push(`@keyframes ${k(`h${id}`)}{0%,${pct(a)}{opacity:0;transform:translate(${dx}px,${dy}px)}${pct(a + 140)}{opacity:1}` +
        `${pct(a + HANDOFF * 0.72)}{opacity:1;transform:translate(0,0)}${pct(b)},100%{opacity:0;transform:translate(0,0)}}`,
        `.${k(`h${id}`)}{animation:${k(`h${id}`)} ${T}ms linear infinite}`);
      parts.push(`<g transform="translate(${to.x} ${to.y})"><g class="${k("token")} ${k(`h${id}`)}"><rect x="${-w / 2}" y="-13" width="${w}" height="26" rx="3"/><text y="5">${esc(s.label)}</text></g></g>`);
    });
    // The caption panel: scene, title, caption, then the steps, each lit when it happens.
    const cap = [`<text x="0" y="0" class="${k("over")}">SCENE ${n + 1} OF ${story.scenes.length} · ${esc(scene.role.toUpperCase())}</text>`];
    let y = L.size.title + 10;
    for (const line of wrap(scene.title, L.titleWrap)) { cap.push(`<text x="0" y="${y}" class="${k("title")}">${esc(line)}</text>`); y += L.lh.title; }
    y += 2;
    for (const line of wrap(scene.caption, L.capWrap)) { cap.push(`<text x="0" y="${y}" class="${k("caption")}">${esc(line)}</text>`); y += L.lh.caption; }
    y += L.lh.step * 0.6;
    steps.forEach((s, j) => {
      const a = t0 + s.start, id = `${n}_${j}`;
      css.push(`@keyframes ${k(`l${id}`)}{0%,${pct(a)}{fill-opacity:.45}${pct(a + 200)},100%{fill-opacity:1}}`, `.${k(`l${id}`)}{animation:${k(`l${id}`)} ${T}ms linear infinite}`);
      cap.push(`<text x="0" y="${y}" class="${k("step")} ${k(`l${id}`)}">${esc(stepText(s))}</text>`);
      y += L.lh.step;
    });
    groups.push(`<g class="${k("scene")} ${k(`s${n}`)}">${parts.join("")}<g transform="translate(${L.panel[0]} ${L.panel[1] - L.stageY})">${cap.join("")}</g></g>`);
    t0 = t1;
  });

  const base = [
    `<ellipse cx="${cx}" cy="${cy}" rx="285" ry="245" class="${k("orbit")}"/>`,
    ...story.stations.map((s) => `<g transform="translate(${s.x} ${s.y})"><rect x="-80" y="-26" width="160" height="52" rx="8" class="${k("off")}"/>` +
      `<text y="-7" class="${k("prefix")}">averforge-</text><text y="16" class="${k("name")}">${esc(short(s.skill))}</text></g>`),
    `<g transform="translate(${you.x} ${you.y})"><rect width="96" height="36" rx="18" class="${k("off")}"/><text x="48" y="24" class="${k("you")}">You</text></g>`,
    `<circle cx="${cx}" cy="${cy}" r="98" class="${k("hook")}"/>`,
    `<text x="${cx}" y="${cy + 86}" class="${k("prefix")}">safety hook</text>`,
    `<rect x="${cx - 62}" y="${cy - 62}" width="124" height="124" rx="22" class="${k("core")}"/>`,
    `<g transform="translate(${cx - 32} ${cy - 44}) scale(0.25)"><path d="M58 134 L106 182 L182 92" fill="none" class="${k("check")}" stroke-width="30" stroke-linecap="square"/>` +
      `<rect x="-44" y="-20" width="88" height="40" rx="6" transform="translate(186 80) rotate(39.8)" class="${k("hammer")}"/></g>`,
    `<text x="${cx}" y="${cy + 38}" class="${k("core-label")}">averforge</text>`,
  ];
  const overview = [`<text x="0" y="${L.size.title + 10}" class="${k("title")}">Plan, build, prove, ship</text>`,
    ...wrap("The coordinator briefs each skill and collects its output: plan, design, your approval, test-first build, security and privacy, blind review, verified evidence, your push, operations.", L.capWrap)
      .map((l, j) => `<text x="0" y="${L.size.title + 12 + L.lh.title + j * L.lh.caption}" class="${k("caption")}">${esc(l)}</text>`)].join("");
  const wide = L.W > L.H;
  const head = wide
    ? `<text x="36" y="44" class="${k("head")}">${esc(story.title)}</text><text x="${36 + story.title.length * 14.5 + 16}" y="44" class="${k("sub")}">${esc(story.example)}</text>`
    : `<text x="36" y="50" class="${k("head")}">${esc(story.title)}</text>`;

  const style = `
.${k("root")}{font-family:${SANS}}
.${k("bg")}{fill:${c.paper}}
.${k("orbit")}{fill:none;stroke:${c["rule-strong"]};stroke-opacity:.5;stroke-dasharray:4 6}
.${k("off")}{fill:${c.raised};stroke:${c["rule-strong"]}}
.${k("on")}{fill:${c.surface};stroke:${c.accent};stroke-width:2.5}
.${k("root")} text{text-anchor:middle;fill:${c.muted}}
.${k("root")} .${k("ink")}{fill:${c.ink}}
.${k("prefix")}{font-family:${MONO};font-size:12px}
.${k("name")}{font-size:21px;font-weight:600}
.${k("you")}{font-size:15px;font-weight:600}
.${k("hook")}{fill:none;stroke:${c["rule-strong"]};stroke-width:1.5;stroke-dasharray:2 5}
.${k("hook-ask")}{fill:none;stroke:${c.warning};stroke-width:3}
.${k("core")}{fill:${c["brand-tile"]};stroke:${c["rule-strong"]}}
.${k("check")}{stroke:${c["brand-orange"]}}
.${k("hammer")}{fill:${c["brand-amber"]}}
.${k("core-on")}{fill:none;stroke:${c.accent};stroke-width:3}
.${k("root")} .${k("core-label")}{font-family:${MONO};font-size:16px;fill:${c["terminal-ink"]}}
.${k("spoke")}{stroke:${c.accent};stroke-width:2.5;stroke-dasharray:1}
.${k("token")}{opacity:0}
.${k("token")} rect{fill:${c.raised};stroke:${c.ink};stroke-width:1.5}
.${k("root")} .${k("token")} text{font-family:${MONO};font-size:15px;fill:${c.ink}}
.${k("token")},.${k("stamp")}{transform-box:fill-box;transform-origin:center}
.${k("stamp")} rect{fill:${c.paper};stroke-width:2.5}
.${k("root")} .${k("stamp")} text{font-family:${MONO};font-size:18px;font-weight:600;letter-spacing:.06em}
.${k("ok")} rect{stroke:${c.success}}.${k("root")} .${k("ok")} text{fill:${c.success}}
.${k("ask")} rect{stroke:${c.warning}}.${k("root")} .${k("ask")} text{fill:${c.warning}}
.${k("info")} rect{stroke:${c.accent}}.${k("root")} .${k("info")} text{fill:${c.accent}}
.${k("root")} :is(.${k("over")},.${k("title")},.${k("caption")},.${k("step")},.${k("head")},.${k("sub")}){text-anchor:start}
.${k("root")} .${k("over")}{font-family:${MONO};font-size:${L.size.over}px;letter-spacing:.08em}
.${k("root")} .${k("title")}{font-size:${L.size.title}px;font-weight:700;fill:${c.ink}}
.${k("root")} .${k("caption")}{font-size:${L.size.caption}px;fill:${c.ink}}
.${k("root")} .${k("step")}{font-family:${MONO};font-size:${L.size.step}px;fill:${c.ink}}
.${k("root")} .${k("head")}{font-size:${L.size.head}px;font-weight:700;fill:${c.ink}}
.${k("root")} .${k("sub")}{font-size:${L.size.sub}px}
.${k("scene")}{opacity:0}
.${k("track")}{fill:${c.rule}}
.${k("bar")}{fill:${c.accent};transform-box:fill-box;transform-origin:left;animation:${k("bar")} ${T}ms linear infinite}
@keyframes ${k("bar")}{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.${k("overview")}{opacity:0}
${css.join("\n")}
@media (prefers-reduced-motion:reduce){.${k("root")} *{animation:none!important}.${k("scene")}{opacity:0}.${k("overview")}{opacity:1}}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${L.W} ${L.H}" width="${L.W}" height="${L.H}" class="${k("root")}" role="img" aria-labelledby="${k("t")} ${k("d")}">
<title id="${k("t")}">${esc(story.title)}</title>
<desc id="${k("d")}">${esc(story.example)}. ${esc(story.scenes.map((s, n) => `${n + 1}. ${s.title}: ${s.caption}`).join(" "))}</desc>
<style>${style}</style>
<rect width="${L.W}" height="${L.H}" class="${k("bg")}"/>
${head}
<g transform="translate(${wide ? 0 : 0} ${L.stageY})">${base.join("")}${groups.join("")}
<g class="${k("overview")}" transform="translate(${L.panel[0]} ${L.panel[1] - L.stageY})">${overview}</g>
</g>
<rect x="${L.bar[0]}" y="${L.bar[1]}" width="${L.bar[2]}" height="4" class="${k("track")}"/>
<rect x="${L.bar[0]}" y="${L.bar[1]}" width="${L.bar[2]}" height="4" class="${k("bar")}"/>
</svg>
`;
}

const files = [
  [path.join(root, "public/how-it-works/how-it-works-light.svg"), svg(palette("light"), "hw-", LAYOUTS.wide), true],
  [path.join(root, "public/how-it-works/how-it-works-dark.svg"), svg(palette("dark"), "hw-", LAYOUTS.wide), true],
  [path.join(root, "src/generated/how-it-works-wide.svg"), svg(siteColours, "hww-", LAYOUTS.wide), false],
  [path.join(root, "src/generated/how-it-works-tall.svg"), svg(siteColours, "hwt-", LAYOUTS.tall), false],
];
const check = process.argv.includes("--check");
let stale = 0;
for (const [file, body, committed] of files) {
  if (check) {
    if (committed && (!fs.existsSync(file) || fs.readFileSync(file, "utf8") !== body)) {
      stale++;
      console.error(`out of date: ${path.relative(root, file)} (run: node scripts/how-it-works-svg.mjs)`);
    }
    continue;
  }
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, body);
}
if (check && stale) process.exit(1);
console.log(check ? "how-it-works: README SVGs up to date" : `how-it-works: wrote 4 SVGs (loop ${Math.round(T / 1000)} s)`);
