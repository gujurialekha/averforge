// Builds every Averforge brand asset into the folder given as argv[2]. From assets/brand/source: npm install && npm run build
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { C, mark, tile, wordmark } from './brand.mjs';

const OUT = path.resolve(process.argv[2]);
const write = (rel, s) => { const f = path.join(OUT, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, s.trim() + '\n'); };
const svg = (vb, inner, title) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}"${title ? ' role="img"' : ''}>${title ? `<title>${title}</title>` : ''}${inner}</svg>`;
const FONT = `font-family="'IBM Plex Sans', 'Segoe UI', system-ui, -apple-system, Helvetica, Arial, sans-serif"`;

// ---- mark, icon, wordmark, lockups ----
const icon = (head = C.hot) => tile() + mark(C.ember, head);
write('logo.svg', svg('0 0 256 256', icon(), 'Averforge'));
write('composer-icon.svg', svg('0 0 256 256', tile() + mark(C.ember, C.ember), 'Averforge'));
write('mark.svg', svg('0 0 256 256', mark(), 'Averforge'));
write('mark-mono.svg', svg('0 0 256 256', mark('currentColor', 'currentColor'), 'Averforge'));

const wmDark = wordmark(C.paper), wmLight = wordmark(C.ink);
const wmBox = (w) => `-4 -6 ${w + 8} 112`;
write('wordmark-on-dark.svg', svg(wmBox(wmDark.width), wmDark.svg, 'Averforge'));
write('wordmark-on-light.svg', svg(wmBox(wmLight.width), wmLight.svg, 'Averforge'));
const lockupInner = (wm) => icon() + `<g transform="translate(300 78)">${wm.svg}</g>`;
const lockupW = 300 + wmDark.width + 4;
write('lockup-on-dark.svg', svg(`0 0 ${lockupW} 256`, lockupInner(wmDark), 'Averforge'));
write('lockup-on-light.svg', svg(`0 0 ${lockupW} 256`, lockupInner(wmLight), 'Averforge'));

// ---- banners and social images ----
const theme = {
  dark: { bg: C.ink, grid: '#FFFFFF', gridA: 0.045, wm: wmDark, title: C.paper, text: C.ash, muted: C.iron },
  light: { bg: C.paper, grid: C.ink, gridA: 0.06, wm: wmLight, title: C.ink, text: '#4A443E', muted: C.iron },
};
// Sparks: small hammer-head shaped embers rising from the lower right; fixed positions so builds are identical.
const SPARKS = [[0.80, 0.78, 14, .9], [0.84, 0.62, 10, .75], [0.88, 0.48, 8, .6], [0.91, 0.70, 12, .8], [0.86, 0.34, 6, .45],
  [0.93, 0.40, 9, .55], [0.95, 0.58, 7, .5], [0.89, 0.22, 5, .35], [0.97, 0.30, 6, .4], [0.82, 0.46, 6, .5]];
const sparks = (W, H, x0 = 0) => SPARKS.map(([x, y, s, o], i) =>
  `<rect x="${-s}" y="${-s / 2.2}" width="${2 * s}" height="${s / 1.1}" rx="${s / 6}" fill="${i % 3 ? C.ember : C.hot}" opacity="${o}" transform="translate(${((x0 + (1 - x0) * x) * W).toFixed(1)} ${(y * H).toFixed(1)}) rotate(39.8)"/>`).join('');
const grid = (t, W, H, id) =>
  `<defs><pattern id="${id}" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="${t.grid}" stroke-opacity="${t.gridA}" stroke-width="1"/></pattern></defs>` +
  `<rect width="${W}" height="${H}" fill="${t.bg}"/><rect width="${W}" height="${H}" fill="url(#${id})"/>`;

function banner(mode) {
  const t = theme[mode], W = 1280, H = 320;
  return svg(`0 0 ${W} ${H}`,
    grid(t, W, H, 'g') + sparks(W, H, 0.42) +
    `<g transform="translate(80 52) scale(0.5)">${icon()}<g transform="translate(300 78)">${t.wm.svg}</g></g>` +
    `<text x="230" y="208" ${FONT} font-size="30" font-weight="600" fill="${t.title}">Idea to production, proven.</text>` +
    `<text x="230" y="250" ${FONT} font-size="19" fill="${t.text}">The AI engineering kit that plans, builds, reviews and ships, and proves every step.</text>`,
    'Averforge: idea to production, proven.');
}
write('banner-dark.svg', banner('dark'));
write('banner-light.svg', banner('light'));

function social(W, H) {
  const t = theme.dark, s = W / 1280;
  return svg(`0 0 ${W} ${H}`,
    grid(t, W, H, 's') + sparks(W, H) +
    `<g transform="translate(${88 * s} ${96 * s}) scale(${0.42 * s})">${icon()}<g transform="translate(300 78)">${t.wm.svg}</g></g>` +
    `<text x="${88 * s}" y="${330 * s}" ${FONT} font-size="${66 * s}" font-weight="700" fill="${t.title}">Idea to production, proven.</text>` +
    `<text x="${88 * s}" y="${392 * s}" ${FONT} font-size="${27 * s}" fill="${t.text}">The AI engineering kit that plans, builds, reviews and ships</text>` +
    `<text x="${88 * s}" y="${430 * s}" ${FONT} font-size="${27 * s}" fill="${t.text}">your software, and proves every step.</text>` +
    `<text x="${88 * s}" y="${548 * s}" ${FONT} font-size="${21 * s}" fill="${C.iron}">Agent Skills · Claude Code · Codex · Cursor · Antigravity · Gemini CLI</text>` +
    `<text x="${88 * s}" y="${584 * s}" ${FONT} font-size="${21 * s}" font-weight="600" fill="${C.ember}">github.com/gujurialekha/averforge</text>`);
}

// ---- favicon set ----
write('favicon/favicon.svg', svg('0 0 256 256',
  `<style>.t{fill:${C.ink}}@media (prefers-color-scheme:dark){.t{fill:${C.ink2}}}</style>` +
  `<rect class="t" width="256" height="256" rx="56"/>` + mark(), 'Averforge'));
write('favicon/site.webmanifest', JSON.stringify({
  name: 'Averforge', short_name: 'Averforge', description: 'Idea to production, proven.',
  icons: [{ src: 'icon-192.png', sizes: '192x192', type: 'image/png' }, { src: 'icon-512.png', sizes: '512x512', type: 'image/png' }],
  theme_color: C.ink, background_color: C.ink, display: 'browser',
}, null, 2));

// ---- landing-page icon sprite (Lucide, ISC; GitHub mark from Octicons, MIT) ----
const LUCIDE = { idea: 'lightbulb', plan: 'list-checks', build: 'hammer', review: 'scan-eye', prove: 'badge-check', ship: 'rocket',
  guard: 'shield-check', evidence: 'file-check', 'safety-hook': 'shield-alert', 'file-freeze': 'file-lock', 'design-brief': 'palette',
  roles: 'users', checklist: 'clipboard-list', terminal: 'terminal', copy: 'copy', check: 'check', 'external-link': 'external-link' };
const inner = (file) => fs.readFileSync(file, 'utf8').replace(/<!--[\s\S]*?-->/g, '').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '')
  .replace(/\s*\n\s*/g, '').trim();
const symbols = Object.entries(LUCIDE).map(([id, f]) =>
  `<symbol id="af-${id}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">${inner(`node_modules/lucide-static/icons/${f}.svg`)}</symbol>`);
symbols.push(`<symbol id="af-github" viewBox="0 0 24 24" fill="currentColor">${inner('node_modules/@primer/octicons/build/svg/mark-github-24.svg')}</symbol>`);
write('icons/icons.svg', `<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n${symbols.join('\n')}\n</svg>`);
fs.copyFileSync('node_modules/lucide-static/LICENSE', path.join(OUT, 'icons/LICENSE-lucide.txt'));
fs.copyFileSync('node_modules/@primer/octicons/LICENSE', path.join(OUT, 'icons/LICENSE-octicons.txt'));

// ---- PNG and ICO exports ----
const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 1 });
async function png(svgText, w, h, rel) {
  await page.setViewportSize({ width: w, height: h });
  const doc = svgText.replace('<svg ', `<svg width="${w}" height="${h}" `);
  await page.setContent(`<html><body style="margin:0;background:transparent">${doc}</body></html>`);
  const buf = await page.screenshot({ omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  if (rel) { const f = path.join(OUT, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, buf); }
  return buf;
}
const logo = svg('0 0 256 256', icon());
await png(logo, 512, 512, 'logo.png');
await png(logo, 192, 192, 'favicon/icon-192.png');
await png(logo, 512, 512, 'favicon/icon-512.png');
await png(svg('0 0 256 256', tile(C.ink, 0) + mark()), 180, 180, 'favicon/apple-touch-icon.png');  // square: iOS rounds it
await png(social(1280, 640), 1280, 640, 'social-preview.png');
await png(social(1200, 630), 1200, 630, 'og-image.png');
const ico = [await png(logo, 16, 16), await png(logo, 32, 32)];
const head = Buffer.alloc(6 + 16 * ico.length); head.writeUInt16LE(0, 0); head.writeUInt16LE(1, 2); head.writeUInt16LE(ico.length, 4);
let offset = head.length;
ico.forEach((b, i) => { const e = 6 + 16 * i, s = i ? 32 : 16; head.writeUInt8(s, e); head.writeUInt8(s, e + 1); head.writeUInt16LE(1, e + 4);
  head.writeUInt16LE(32, e + 6); head.writeUInt32LE(b.length, e + 8); head.writeUInt32LE(offset, e + 12); offset += b.length; });
fs.writeFileSync(path.join(OUT, 'favicon/favicon.ico'), Buffer.concat([head, ...ico]));
await browser.close();
console.log('built into', OUT);
