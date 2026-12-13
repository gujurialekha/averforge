// Averforge rendered UI checks. Copy this file into the project's Playwright test folder and list the routes
// (edit ROUTES below or set UI_ROUTES). It runs on the project's own Playwright; the kit installs nothing.
// Needs @playwright/test and @axe-core/playwright as dev dependencies, and a baseURL in playwright.config.
// If it can't run, don't skip it or call it a pass: record "Gate: ui-render -> not-assessed (<reason>)" and ask
// the user for a waiver. See "Rendered UI checks" in the testing skill's browser-qa reference.
//
// Settings (environment variables):
//   UI_ROUTES            comma-separated: "path", "screen=path" or "screen:state=path" (default "/")
//   UI_SCHEMES           colour schemes to check, "light" or "light,dark" (default "light")
//   UI_OUT               report folder (default test-results/ui-checks)
//   UI_SHOTS             review screenshot folder (default test-results/design)
//   UI_STRESS=1          also run the stress cases: long text, pseudo-locale +40%, RTL, 200% text, offline
//   UI_BASELINE=1        compare screenshots with stored baselines (create them with --update-snapshots)
//   UI_INVENTORY_BEFORE  folder of inventories taken before a redesign; lost links, fields, buttons or handlers fail
//   UI_INVENTORY_ALLOW   removals the user approved, as "kind:item" (for example "links:/old,fields:fax (text)")
import { test, expect, type Page } from '@playwright/test';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import * as path from 'node:path';

const env = process.env;
const list = (value: string | undefined, fallback: string) =>
  (value ?? fallback).split(',').map((s) => s.trim()).filter(Boolean);

const ROUTES = list(env.UI_ROUTES, '/').map(parseRoute);
const WIDTHS = [320, 375, 414, 768, 1024, 1280, 1440];
const REVIEW_WIDTHS = [320, 768, 1280];
const SCHEMES = list(env.UI_SCHEMES, 'light') as Array<'light' | 'dark'>;
const OUT = path.resolve(env.UI_OUT ?? 'test-results/ui-checks');
const SHOTS = path.resolve(env.UI_SHOTS ?? 'test-results/design');
const STRESS = env.UI_STRESS === '1';
const BASELINE = env.UI_BASELINE === '1';
const BEFORE = env.UI_INVENTORY_BEFORE;
const ALLOW = new Set(list(env.UI_INVENTORY_ALLOW, ''));
const MIN_TARGET = 24; // WCAG 2.2 SC 2.5.8, target size (minimum)
const MAX_TABS = 40;
const AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];
const STRESS_CASES = ['long-text', 'pseudo-locale', 'rtl', 'text-200', 'offline'];

function parseRoute(entry: string) {
  const [name, url] = entry.includes('=') ? entry.split(/=(.*)/s, 2) : ['', entry];
  const [screen, state = 'default'] = name.split(':');
  const slug = url.replace(/[?#].*$/, '').replace(/\.html?$/, '').replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '');
  return { url, screen: screen || slug.toLowerCase() || 'home', state };
}

async function axeBuilder() {
  try {
    const mod: any = await import('@axe-core/playwright');
    return mod.AxeBuilder ?? mod.default?.default ?? mod.default;
  } catch {
    throw new Error('ui-checks needs @axe-core/playwright (npm i -D @axe-core/playwright). Do not skip the check: '
      + 'if it cannot run, record "Gate: ui-render -> not-assessed (<reason>)" and ask the user for a waiver.');
  }
}

async function open(page: Page, url: string, width: number, scheme: 'light' | 'dark') {
  await page.setViewportSize({ width, height: 900 });
  await page.emulateMedia({ colorScheme: scheme });
  await page.goto(url, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
}

// Horizontal overflow, text cut off by its box, and targets under 24 px (inline-link and spacing exceptions applied).
function measure(min: number) {
  const where = (el: Element) => el.tagName.toLowerCase() + (el.id ? `#${el.id}` : '')
    + (el.classList.length ? `.${[...el.classList].join('.')}` : '');
  const label = (el: Element) => (el.getAttribute('aria-label') || el.textContent || el.getAttribute('name') || '')
    .trim().replace(/\s+/g, ' ').slice(0, 60);
  const shown = (el: Element) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    // Local change (see .averforge/issues/ui-checks-template-counts-invisible-radix-inputs-as-small-targets.md):
    // an opacity-0, aria-hidden or pointer-events:none element is not something anyone can see or press.
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.opacity !== '0'
      && el.getAttribute('aria-hidden') !== 'true';
  };
  const clipped: string[] = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (!shown(el) || ![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent!.trim())) continue;
    const s = getComputedStyle(el);
    const cutX = /hidden|clip/.test(s.overflowX) && s.textOverflow !== 'ellipsis' && el.scrollWidth > el.clientWidth + 1;
    const cutY = /hidden|clip/.test(s.overflowY) && !(parseInt(s.webkitLineClamp) > 0) && el.scrollHeight > el.clientHeight + 1;
    if (cutX || cutY) clipped.push(`${where(el)} "${label(el)}"`);
  }
  const targets = [...document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, summary, '
    + '[role=button], [role=link], [role=checkbox], [role=radio], [role=switch], [role=tab], [role=menuitem], '
    + '[tabindex]:not([tabindex="-1"])')].filter(shown);
  const rects = targets.map((t) => t.getBoundingClientRect());
  const small: string[] = [];
  targets.forEach((t, i) => {
    const r = rects[i];
    if (r.width >= min && r.height >= min) return;
    const inSentence = t.tagName === 'A' && getComputedStyle(t).display === 'inline'
      && (t.parentElement?.textContent ?? '').trim().length > (t.textContent ?? '').trim().length;
    if (inSentence) return;
    const cx = r.left + r.width / 2;
    const cy = r.top + r.height / 2;
    const crowded = rects.some((o, j) => {
      if (j === i || t.contains(targets[j]) || targets[j].contains(t)) return false;
      const dx = Math.max(o.left - cx, 0, cx - o.right);
      const dy = Math.max(o.top - cy, 0, cy - o.bottom);
      if (Math.hypot(dx, dy) < min / 2) return true;
      const otherSmall = o.width < min || o.height < min;
      return otherSmall && Math.hypot(o.left + o.width / 2 - cx, o.top + o.height / 2 - cy) < min;
    });
    if (crowded) small.push(`${where(t)} "${label(t)}" ${Math.round(r.width)}x${Math.round(r.height)}`);
  });
  const doc = document.documentElement;
  let overflow = '';
  if (doc.scrollWidth > doc.clientWidth) {
    // Name the innermost elements past the right edge that no scroll container holds.
    const scrolls = (el: Element) => !/visible/.test(getComputedStyle(el).overflowX);
    const past = [...document.body.querySelectorAll('*')].filter((el) => shown(el)
      && el.getBoundingClientRect().right > doc.clientWidth + 1 && ![...ancestors(el)].some(scrolls));
    const inner = past.filter((el) => !past.some((o) => o !== el && el.contains(o)));
    overflow = `${doc.scrollWidth}px wide in ${doc.clientWidth}px (${inner.slice(0, 3).map(where).join(', ')})`;
  }
  function* ancestors(el: Element) {
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) yield a;
  }
  return { overflow, clipped, small };
}

// Tab through the page; a stop that looks the same focused and blurred has no visible focus indicator.
async function focusProblems(page: Page) {
  const problems: string[] = [];
  const viewport = page.viewportSize()!;
  let stops = 0;
  for (let i = 0; i < MAX_TABS; i += 1) {
    await page.keyboard.press('Tab');
    const stop = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement | null;
      if (!el || el === document.body) return null;
      const w = window as any;
      w.__uiSeen ??= new WeakSet();
      if (w.__uiSeen.has(el)) return 'again';
      w.__uiSeen.add(el);
      const r = el.getBoundingClientRect();
      return { name: `${el.tagName.toLowerCase()} "${(el.getAttribute('aria-label') || el.textContent || '').trim().slice(0, 40)}"`,
        x: r.left, y: r.top, width: r.width, height: r.height };
    });
    if (stop === null || stop === 'again') break;
    stops += 1;
    const x = Math.max(0, stop.x - 8);
    const y = Math.max(0, stop.y - 8);
    const clip = { x, y, width: Math.min(viewport.width - x, stop.width + 16), height: Math.min(viewport.height - y, stop.height + 16) };
    if (clip.width <= 0 || clip.height <= 0) continue;
    const focused = await page.screenshot({ clip, animations: 'disabled' });
    await page.evaluate(() => (document.activeElement as HTMLElement).blur());
    const blurred = await page.screenshot({ clip, animations: 'disabled' });
    if (focused.equals(blurred)) problems.push(`${stop.name}: no visible focus indicator`);
  }
  if (!stops) problems.push('Tab reached no element');
  return { stops, problems };
}

// With reduced motion requested, nothing should still move or loop forever.
function motionProblems() {
  const moving = /transform|translate|rotate|scale|offset|^(top|left|right|bottom)$|margin|inset/i;
  return document.getAnimations().filter((a) => a.playState === 'running').flatMap((a) => {
    const effect = a.effect as KeyframeEffect;
    const props = (effect.getKeyframes?.() ?? []).flatMap((k) => Object.keys(k))
      .filter((p) => !['offset', 'easing', 'composite', 'computedOffset'].includes(p));
    const forever = effect.getComputedTiming().iterations === Infinity;
    const target = effect.target as Element | null;
    const name = (a as any).animationName ?? (a as any).transitionProperty ?? 'animation';
    return forever || props.some((p) => moving.test(p))
      ? [`${target ? target.tagName.toLowerCase() + (target.id ? '#' + target.id : '') : 'page'} ${name}`
        + `${forever ? ' (loops forever)' : ''} [${[...new Set(props)].join(', ')}]`]
      : [];
  });
}

// What the screen wires up: the redesign diff compares this before and after.
function inventory() {
  const text = (el: Element) => (el.getAttribute('aria-label') || el.textContent || (el as HTMLInputElement).value || '')
    .trim().replace(/\s+/g, ' ').slice(0, 80);
  const q = (s: string) => [...document.querySelectorAll(s)];
  return {
    headings: q('h1, h2, h3, h4, h5, h6').map((h) => `${h.tagName.toLowerCase()} ${text(h)}`),
    links: q('a[href]').map((a) => a.getAttribute('href')!),
    forms: q('form').map((f) => `${(f.getAttribute('method') || 'get').toLowerCase()} ${f.getAttribute('action') || ''}`.trim()),
    fields: q('input:not([type=submit]):not([type=button]):not([type=reset]):not([type=hidden]), select, textarea')
      .map((f) => `${f.getAttribute('name') || f.id || '?'} (${f.getAttribute('type') || f.tagName.toLowerCase()}`
        + `${(f as HTMLInputElement).required ? ', required' : ''})`),
    buttons: q('button, input[type=submit], input[type=button], [role=button]').map(text),
    testIds: q('[data-testid]').map((e) => e.getAttribute('data-testid')!),
    handlers: q('*').flatMap((e) => [...e.attributes].filter((a) => a.name.startsWith('on'))
      .map((a) => `${e.tagName.toLowerCase()} "${text(e)}" ${a.name.slice(2)}`)),
  };
}

// Listeners added with addEventListener, read through the Chromium DevTools protocol. Frameworks that delegate
// events to a root element (React, for example) show up as root listeners only; their E2E tests prove the wiring.
async function listeners(page: Page) {
  if (page.context().browser()?.browserType().name() !== 'chromium') return ['(not read: Chromium only)'];
  const cdp = await page.context().newCDPSession(page);
  const sel = 'a[href], button, input, select, textarea, form, summary, [role=button], [tabindex]';
  const count = await page.evaluate((s) => document.querySelectorAll(s).length, sel);
  const found: string[] = [];
  const targets = [['window', 'window'], ['document', 'document']]
    .concat([...Array(count).keys()].map((i) => [`document.querySelectorAll(${JSON.stringify(sel)})[${i}]`, '']));
  for (const [expression, fixed] of targets) {
    const { result } = await cdp.send('Runtime.evaluate', { expression });
    if (!result.objectId) continue;
    const { listeners: ls } = await cdp.send('DOMDebugger.getEventListeners', { objectId: result.objectId });
    if (!ls.length) continue;
    const name = fixed || (await cdp.send('Runtime.callFunctionOn', { objectId: result.objectId, returnByValue: true,
      functionDeclaration: 'function () { return this.tagName.toLowerCase() + (this.id ? "#" + this.id : " \\"" + '
        + '(this.getAttribute("aria-label") || this.textContent || this.name || "").trim().replace(/\\s+/g, " ").slice(0, 80) + "\\""); }' })).result.value;
    for (const l of ls) found.push(`${name} ${l.type}`);
  }
  await cdp.detach();
  return [...new Set(found)];
}

function stressScript(kind: string) {
  const texts = () => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes: Text[] = [];
    while (walker.nextNode()) {
      const n = walker.currentNode as Text;
      if (n.textContent!.trim() && !n.parentElement!.closest('script, style')) nodes.push(n);
    }
    return nodes;
  };
  if (kind === 'long-text') {
    for (const n of texts()) n.textContent = `${n.textContent} ${n.textContent} Rechtsschutzversicherungsgesellschaften`;
  } else if (kind === 'pseudo-locale') {
    const accents: Record<string, string> = { a: 'á', e: 'é', i: 'í', o: 'ó', u: 'ú', A: 'Á', E: 'É', I: 'Í', O: 'Ó', U: 'Ú' };
    for (const n of texts()) {
      const t = n.textContent!;
      const pad = ' ƒƒƒƒ'.repeat(Math.ceil((t.trim().length * 0.4) / 5));
      n.textContent = `[${t.replace(/[aeiouAEIOU]/g, (c) => accents[c])}${pad}]`;
    }
  } else if (kind === 'rtl') {
    document.documentElement.dir = 'rtl';
  } else if (kind === 'text-200') {
    document.documentElement.style.fontSize = '200%';
  }
}

async function compareInventory(key: string, after: Record<string, string[]>) {
  if (!BEFORE) return null;
  let before: Record<string, string[]>;
  try {
    before = JSON.parse(await readFile(path.join(BEFORE, `${key}.json`), 'utf8'));
  } catch {
    return { lost: [], added: [], note: 'no inventory from before: a new screen' };
  }
  const lost: string[] = [];
  const added: string[] = [];
  for (const kind of Object.keys(before)) {
    const now = new Set(after[kind] ?? []);
    const was = new Set(before[kind]);
    for (const item of was) if (!now.has(item) && !ALLOW.has(`${kind}:${item}`)) lost.push(`${kind}: ${item}`);
    for (const item of now) if (!was.has(item)) added.push(`${kind}: ${item}`);
  }
  return { lost, added };
}

test.describe.configure({ mode: 'parallel' });

for (const route of ROUTES) {
  test(`UI checks: ${route.screen} (${route.state}) at ${route.url}`, async ({ page, browser }) => {
    test.setTimeout(300_000);
    const key = `${route.screen}-${route.state}`;
    const AxeBuilder = await axeBuilder();
    const report: any = { route: route.url, screen: route.screen, state: route.state, widths: {}, pageErrors: [] };
    page.on('pageerror', (e) => report.pageErrors.push(e.message));
    await mkdir(SHOTS, { recursive: true });
    await mkdir(path.join(OUT, 'inventory'), { recursive: true });

    for (const scheme of SCHEMES) {
      const state = scheme === 'light' ? route.state : `${route.state}-${scheme}`;
      for (const width of WIDTHS) {
        await open(page, route.url, width, scheme);
        const m = await page.evaluate(measure, MIN_TARGET);
        const axe = await new AxeBuilder({ page }).withTags(AXE_TAGS).analyze();
        const violations = axe.violations.map((v: any) => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length,
          targets: v.nodes.slice(0, 3).map((n: any) => n.target.join(' ')) }));
        report.widths[`${width}-${scheme}`] = { ...m, axe: violations };
        const at = `${route.screen} ${state} ${width}px`;
        expect.soft(m.overflow, `horizontal overflow, ${at}`).toBe('');
        expect.soft(m.clipped, `text cut off, ${at}`).toEqual([]);
        expect.soft(m.small, `targets under ${MIN_TARGET}px, ${at}`).toEqual([]);
        expect.soft(violations.filter((v: any) => ['serious', 'critical'].includes(v.impact)),
          `serious or critical axe violations, ${at}`).toEqual([]);
        if (REVIEW_WIDTHS.includes(width)) {
          await page.screenshot({ path: path.join(SHOTS, `${route.screen}-${width}-${state}.png`), fullPage: true });
          if (BASELINE) {
            await expect.soft(page, `visual change from the baseline, ${at}`).toHaveScreenshot(
              `${route.screen}-${width}-${state}.png`, { fullPage: true, animations: 'disabled', maxDiffPixelRatio: 0.01 });
          }
        }
      }
    }

    await open(page, route.url, 1280, 'light');
    const focus = await focusProblems(page);
    report.focus = focus.problems;
    report.focusStops = focus.stops;
    expect.soft(report.focus, `focus not visible, ${route.screen}`).toEqual([]);

    const reduced = await browser.newPage({ reducedMotion: 'reduce', viewport: { width: 1280, height: 900 } });
    await reduced.goto(route.url, { waitUntil: 'load' });
    report.motion = await reduced.evaluate(motionProblems);
    await reduced.close();
    expect.soft(report.motion, `motion with prefers-reduced-motion: reduce, ${route.screen}`).toEqual([]);

    const inv = { ...(await page.evaluate(inventory)), listeners: await listeners(page) };
    await writeFile(path.join(OUT, 'inventory', `${key}.json`), JSON.stringify(inv, null, 2));
    const diff = await compareInventory(key, inv);
    if (diff) {
      report.inventoryDiff = diff;
      await writeFile(path.join(OUT, 'inventory', `${key}.diff.json`), JSON.stringify(diff, null, 2));
      expect.soft(diff.lost, `wiring lost since the inventory before, ${route.screen}`).toEqual([]);
    }

    if (STRESS) {
      report.stress = {};
      for (const kind of STRESS_CASES) {
        for (const width of [320, 1280]) {
          const stressed = await browser.newPage({ viewport: { width, height: 900 } });
          const errors: string[] = [];
          stressed.on('pageerror', (e) => errors.push(e.message));
          if (kind === 'offline') {
            await stressed.route('**/*', (r) => (['fetch', 'xhr', 'websocket', 'eventsource'].includes(r.request().resourceType())
              ? r.abort('internetdisconnected') : r.continue()));
          }
          await stressed.goto(route.url, { waitUntil: 'load' });
          await stressed.evaluate(stressScript, kind);
          await stressed.waitForTimeout(100);
          const m = await stressed.evaluate(measure, MIN_TARGET);
          await stressed.screenshot({ path: path.join(SHOTS, `${route.screen}-${width}-${route.state}-${kind}.png`), fullPage: true });
          await stressed.close();
          report.stress[`${kind}-${width}`] = { overflow: m.overflow, clipped: m.clipped, pageErrors: errors };
          const at = `${route.screen} ${kind} ${width}px`;
          expect.soft(m.overflow, `horizontal overflow, ${at}`).toBe('');
          expect.soft(m.clipped, `text cut off, ${at}`).toEqual([]);
          expect.soft(errors, `uncaught errors, ${at}`).toEqual([]);
        }
      }
    }

    expect.soft(report.pageErrors, `uncaught errors, ${route.screen}`).toEqual([]);
    await writeFile(path.join(OUT, `${key}.json`), JSON.stringify(report, null, 2));
  });
}
