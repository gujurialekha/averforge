import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { existsSync } from 'node:fs';
import { mkdir, readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { gzipSync } from 'node:zlib';

const WEBSITE_DIR = existsSync(path.resolve(process.cwd(), 'next.config.ts'))
  ? process.cwd()
  : path.resolve(process.cwd(), 'website');
const DESIGN_DIR = path.resolve(WEBSITE_DIR, 'test-results/design');

const EXPECTED_SKILLS = [
  'averforge',
  'averforge-plan',
  'averforge-design',
  'averforge-frontend',
  'averforge-backend',
  'averforge-security',
  'averforge-compliance',
  'averforge-testing',
  'averforge-deploy',
  'averforge-operate',
  'averforge-review',
];

const EXPECTED_BUILDERS = [
  'product-analyst',
  'architect',
  'backend-engineer',
  'frontend-engineer',
  'qa-engineer',
  'devops-engineer',
  'sre-engineer',
];

const EXPECTED_REVIEWERS = [
  'code-reviewer',
  'security-reviewer',
  'design-reviewer',
];

function attachErrorCollectors(page) {
  const errors = [];
  const thirdParty = [];

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      errors.push(`console.error: ${msg.text()}`);
    }
  });
  page.on('pageerror', (err) => {
    errors.push(`pageerror: ${err.message}`);
  });
  page.on('request', (req) => {
    const url = req.url();
    if (!url.startsWith('http://127.0.0.1:4173/averforge/') && !url.startsWith('data:')) {
      thirdParty.push(url);
    }
  });

  return { errors, thirdParty };
}

async function verifyPageLinks(page, request, { checkAnchors }) {
  const refs = await page.evaluate(() => {
    const anchors = Array.from(document.querySelectorAll('a[href]')).map((el) => ({
      tag: 'a',
      href: el.getAttribute('href') || '',
      rel: el.getAttribute('rel') || '',
    }));
    const assets = [
      ...Array.from(document.querySelectorAll('link[rel~="icon"], link[rel="apple-touch-icon"], link[rel="manifest"], link[rel="stylesheet"]')).map((el) => ({
        tag: 'link',
        href: el.getAttribute('href') || '',
        rel: '',
      })),
      ...Array.from(document.querySelectorAll('source[srcset]')).map((el) => ({
        tag: 'source',
        href: el.getAttribute('srcset') || '',
        rel: '',
      })),
      ...Array.from(document.querySelectorAll('script[src]')).map((el) => ({
        tag: 'script',
        href: el.getAttribute('src') || '',
        rel: '',
      })),
      ...Array.from(document.querySelectorAll('img[src]')).map((el) => ({
        tag: 'img',
        href: el.getAttribute('src') || '',
        rel: '',
      })),
      ...Array.from(document.querySelectorAll('svg use')).map((el) => ({
        tag: 'use',
        href: (el.getAttribute('href') || '').split('#')[0],
        rel: '',
      })),
    ];
    return { anchors, assets };
  });

  for (const item of [...refs.anchors, ...refs.assets]) {
    if (!item.href) {
      continue;
    }
    // Brief v3: Next's basePath pins the site to /averforge/, so its own root-relative URLs are fine; any other root path is not.
    expect(item.href.startsWith('/') && !item.href.startsWith('/averforge/'), `Path must be relative or under /averforge/: ${item.href}`).toBe(false);
    if (item.href.startsWith('#')) {
      if (checkAnchors) {
        const targetId = item.href.slice(1);
        await expect(page.locator(`[id="${targetId}"]`)).toHaveCount(1);
      }
    } else if (item.href.startsWith('https://')) {
      if (item.tag === 'a') {
        expect(item.rel, `Missing noopener on ${item.href}`).toContain('noopener');
        expect(item.rel, `Missing noreferrer on ${item.href}`).toContain('noreferrer');
      }
    } else {
      const targetUrl = item.href.split('#')[0];
      const res = await request.get(targetUrl);
      expect(res.status(), `Asset or route failed: ${item.href}`).toBe(200);
    }
  }
}

async function revealAllSections(page) {
  await page.evaluate(async () => {
    const nodes = Array.from(document.querySelectorAll('.is-reveal'));
    for (const el of nodes) {
      el.scrollIntoView({ block: 'center', behavior: 'instant' });
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }
    window.scrollTo({ top: 0, behavior: 'instant' });
  });
  await page.waitForFunction(() => {
    const nodes = Array.from(document.querySelectorAll('.is-reveal'));
    return nodes.every((el) => getComputedStyle(el).opacity === '1');
  });
  const opacities = await page.locator('.is-reveal').evaluateAll((els) =>
    els.map((el) => getComputedStyle(el).opacity)
  );
  for (const opacity of opacities) {
    expect(opacity).not.toBe('0');
  }
}

test.describe('Averforge landing page (dark-only Brief v2)', () => {
  // AC-007, NFR-002, NFR-003
  test('AC-007, NFR-002, NFR-003: renders Brief v2 sections, version parity, CWV, CSP, and < 300 KB pre-font budget', async ({ page, request }) => {
    const { errors, thirdParty } = attachErrorCollectors(page);
    const assetSizes = new Map();

    page.on('response', async (res) => {
      const url = res.url();
      if (url.startsWith('http://127.0.0.1:4173/averforge/')) {
        const body = await res.body().catch(() => Buffer.alloc(0));
        assetSizes.set(url, gzipSync(body).length);  // GitHub Pages serves gzip; budgets are transfer bytes
      }
    });

    await page.addInitScript(() => {
      window.__cspViolations = [];
      window.__lcpMs = 0;
      window.__cls = 0;
      document.addEventListener('securitypolicyviolation', (e) => {
        window.__cspViolations.push(`${e.violatedDirective}:${e.blockedURI}`);
      });
      new PerformanceObserver((list) => {
        const entries = list.getEntries();
        if (entries.length) {
          window.__lcpMs = entries[entries.length - 1].startTime;
        }
      }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          if (!entry.hadRecentInput) {
            window.__cls += entry.value;
          }
        }
      }).observe({ type: 'layout-shift', buffered: true });
    });

    const response = await page.goto('./', { waitUntil: 'networkidle' });
    expect(response?.status()).toBe(200);

    // Version parity against ../.claude-plugin/plugin.json
    const pluginManifest = JSON.parse(
      await readFile(path.resolve(WEBSITE_DIR, '../.claude-plugin/plugin.json'), 'utf8')
    );
    const version = pluginManifest.version;
    const tag = `v${version}`;

    const title = await page.title();
    expect(title.length).toBeLessThanOrEqual(60);
    expect(title).toContain('Averforge');

    const metaDesc = await page.locator('meta[name="description"]').getAttribute('content');
    expect(metaDesc).toBeTruthy();
    expect(metaDesc.length).toBeLessThanOrEqual(155);

    await expect(page.locator('meta[name="robots"]')).toHaveAttribute(
      'content',
      'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'
    );
    await expect(page.locator('meta[property="og:site_name"]')).toHaveAttribute('content', 'Averforge');
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      'href',
      'https://gujurialekha.github.io/averforge/'
    );
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
      'content',
      'https://gujurialekha.github.io/averforge/img/og-image.png'
    );

    const ldScripts = page.locator('script[type="application/ld+json"]');
    await expect(ldScripts).toHaveCount(2);
    const ldJson = JSON.parse((await ldScripts.nth(0).textContent()) || '{}');
    expect(ldJson['@type']).toBe('SoftwareApplication');
    expect(ldJson.name).toBe('Averforge');
    expect(ldJson.applicationCategory).toBe('DeveloperApplication');
    expect(ldJson.softwareVersion).toBe(version);
    expect(ldJson.isAccessibleForFree).toBe(true);
    expect(ldJson.offers?.price).toBe('0');

    const ldGraphDoc = JSON.parse((await ldScripts.nth(1).textContent()) || '{}');
    const graphTypes = (ldGraphDoc['@graph'] || []).map((n) => n['@type']);
    expect(graphTypes).toEqual(expect.arrayContaining(['WebSite', 'SoftwareSourceCode', 'VideoObject', 'FAQPage']));
    const faqSchema = ldGraphDoc['@graph'].find((n) => n['@type'] === 'FAQPage');
    const faqDomCount = await page.locator('#faq .faq-item').count();
    expect(faqSchema?.mainEntity?.length).toBe(faqDomCount);

    // Release version and tag pins
    await expect(page.locator('.hero .eyebrow')).toContainText(tag);
    await expect(page.locator('.hero .eyebrow a')).toHaveAttribute(
      'href',
      `https://github.com/gujurialekha/averforge/releases/tag/${tag}`
    );
    await expect(page.locator('footer a', { hasText: 'Release notes' })).toHaveAttribute(
      'href',
      `https://github.com/gujurialekha/averforge/releases/tag/${tag}`
    );
    await expect(page.locator('#install')).toContainText(`Pin release ${tag}`);
    const pinnedCommands = await page.locator('#install code').allTextContents();
    for (const cmdText of pinnedCommands) {
      expect(cmdText).not.toMatch(/gujurialekha\/averforge[@#]main\b|--ref\s+main\b|--pin\s+main\b/);
      for (const match of cmdText.matchAll(/(?:gujurialekha\/averforge[@#]|--(?:ref|pin)\s+)(v\d+\.\d+\.\d+)/g)) {
        expect(match[1]).toBe(tag);
      }
    }

    const sitemapXml = await (await request.get('sitemap.xml')).text();
    expect(sitemapXml).toMatch(/<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/);

    // Hero, console example, and statement band
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page.locator('h1')).toContainText('Idea to production.');
    await expect(page.locator('h1 .hero-title-accent')).toHaveText('Proven.');
    await expect(page.locator('.forge-console')).toContainText('/averforge a booking tool for small clinics');
    await expect(page.locator('.forge-console')).toContainText('Plan ready for review');
    await expect(page.locator('.statement-text')).toHaveText("AI agents say 'done'. Averforge makes them prove it.");

    // AC-007: #film initial state (zero <video> and zero .mp4 network fetch on initial load)
    const filmFigure = page.locator('#film figure.film');
    await expect(filmFigure).toHaveAttribute('data-film-src', './video/averforge-promo-v1-1080p.mp4');
    const posterInfo = await stat(path.resolve(WEBSITE_DIR, 'public/img/film-poster.svg'));
    expect(posterInfo.size).toBeLessThan(8 * 1024);
    await expect(filmFigure.locator('.film-play-btn')).toBeVisible();
    await expect(filmFigure.locator('video')).toHaveCount(0);
    const mp4RequestsOnLoad = Array.from(assetSizes.keys()).filter((url) => url.endsWith('.mp4'));
    expect(mp4RequestsOnLoad).toEqual([]);

    // #problem
    await expect(page.locator('#problem')).toHaveCount(1);
    await expect(page.locator('#problem h2')).toHaveText("Generating code isn't engineering software.");
    await expect(page.locator('#problem .problem-row')).toHaveCount(6);

    // #approach (8 nodes + 2 human gates)
    await expect(page.locator('#approach .rail-node')).toHaveCount(8);
    await expect(page.locator('#approach .rail-node--gate')).toHaveCount(2);

    // #skills (all 11 skill links)
    const skillLinks = page.locator('#skills .skill-link');
    await expect(skillLinks).toHaveCount(11);
    for (const skill of EXPECTED_SKILLS) {
      const link = page.locator(`#skills .skill-link[href="https://github.com/gujurialekha/averforge/tree/main/skills/${skill}"]`);
      await expect(link).toHaveCount(1);
      await expect(link).toContainText(skill);
    }

    // #agents (7 builders + 3 Read-only reviewers)
    const builders = page.locator('#agents .agents-list--builders .agent-row');
    await expect(builders).toHaveCount(7);
    for (const builder of EXPECTED_BUILDERS) {
      await expect(page.locator('#agents .agents-list--builders')).toContainText(builder);
    }
    const reviewers = page.locator('#agents .agents-list--reviewers .agent-row');
    await expect(reviewers).toHaveCount(3);
    const readonlyBadges = page.locator('#agents .agents-list--reviewers .badge-readonly');
    await expect(readonlyBadges).toHaveCount(3);
    for (let i = 0; i < 3; i += 1) {
      await expect(reviewers.nth(i)).toContainText(EXPECTED_REVIEWERS[i]);
      await expect(readonlyBadges.nth(i)).toHaveText('Read-only');
    }

    // #trust
    await expect(page.locator('#trust')).toContainText('Format: averforge-evidence/1');
    await expect(page.locator('#trust')).toContainText('Red:');
    await expect(page.locator('#trust')).toContainText('Green:');
    await expect(page.locator('#trust')).toContainText("What it can't guarantee");

    // #install (12 tabs + guard callout)
    await expect(page.locator('#install .install-tab')).toHaveCount(12);
    await expect(page.locator('#install .install-panel')).toHaveCount(12);
    await expect(page.locator('#install .guard-callout')).toContainText('Install the safety hooks and CI evidence gate');

    // #faq, CTA band, Footer links
    await expect(page.locator('#faq .faq-item')).toHaveCount(9);
    await expect(page.locator('.cta-band')).toContainText('Stop stitching together prompts. Start engineering with Averforge.');
    await expect(page.locator('footer .footer-links a')).toHaveCount(10);

    // Hero forge-texture.svg loads cleanly, stays < 3 KB, and is applied on .hero
    const textureInfo = await stat(path.resolve(WEBSITE_DIR, 'public/img/forge-texture.svg'));
    expect(textureInfo.size).toBeLessThan(3 * 1024);
    const textureRes = await request.get('img/forge-texture.svg');
    expect(textureRes.status()).toBe(200);
    const heroBg = await page.locator('.hero').evaluate((el) => getComputedStyle(el).backgroundImage);
    expect(heroBg).toContain('forge-texture.svg');

    await verifyPageLinks(page, request, { checkAnchors: true });

    for (const extra of ['robots.txt', 'sitemap.xml', 'llms.txt', 'img/og-image.png', 'img/icons.svg', 'img/site.webmanifest', 'img/forge-texture.svg', 'img/film-poster.svg']) {
      const res = await request.get(extra);
      expect(res.status(), `Static file missing: ${extra}`).toBe(200);
      if (extra === 'img/site.webmanifest') {
        expect(res.headers()['content-type']).toContain('application/manifest+json');
      }
    }

    // NFR-002: CWV and < 300 KB pre-font budget
    const cwv = await page.evaluate(() => ({ lcpMs: window.__lcpMs, cls: window.__cls }));
    expect(cwv.lcpMs).toBeLessThanOrEqual(2500);
    expect(cwv.cls).toBeLessThanOrEqual(0.1);

    // Brief v3 budgets, in gzip bytes: everything before fonts < 300 KB, and the initial JavaScript <= 180 KB.
    let preFontBytes = 0;
    let jsBytes = 0;
    for (const [url, size] of assetSizes.entries()) {
      if (!url.includes('/fonts/')) {
        preFontBytes += size;
      }
      if (url.endsWith('.js')) {
        jsBytes += size;
      }
    }
    expect(preFontBytes).toBeLessThan(300 * 1024);
    expect(jsBytes).toBeLessThanOrEqual(180 * 1024);

    const interactionMs = await page.evaluate(async () => {
      const start = performance.now();
      document.getElementById('tab-codex')?.click();
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      return Math.round(performance.now() - start);
    });
    expect(interactionMs).toBeLessThanOrEqual(200);
    console.log(`METRICS preFontBytes=${preFontBytes} jsBytes=${jsBytes} lcpMs=${Math.round(cwv.lcpMs)} interactionMs=${interactionMs} cls=${cwv.cls}`);

    // NFR-003: Zero CSP, console, or third-party errors
    const cspViolations = await page.evaluate(() => window.__cspViolations);
    expect(cspViolations).toEqual([]);
    expect(thirdParty).toEqual([]);
    expect(errors).toEqual([]);

    const missingRes = await request.get('./missing-route');
    expect(missingRes.status()).toBe(404);
    expect(await missingRes.text()).toContain('This route has no page.');

    await page.goto('./404.html', { waitUntil: 'networkidle' });
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex');  // Next's own 404 tag; follow is the default
    await expect(page.locator('h1')).toContainText('This route has no page.');
    await verifyPageLinks(page, request, { checkAnchors: false });
    expect(errors).toEqual([]);
  });

  // AC-007, NFR-003
  test('AC-007, NFR-003: #film lazy-injects muted autoplay video on scroll and static server serves 206 Range bytes', async ({ page, request }) => {
    const { errors, thirdParty } = attachErrorCollectors(page);
    const mp4Requests = [];

    page.on('request', (req) => {
      if (req.url().endsWith('.mp4')) {
        mp4Requests.push(req.url());
      }
    });

    await page.addInitScript(() => {
      window.__cspViolations = [];
      document.addEventListener('securitypolicyviolation', (e) => {
        window.__cspViolations.push(`${e.violatedDirective}:${e.blockedURI}`);
      });
    });

    const rangeRes = await request.get('video/averforge-promo-v1-1080p.mp4', {
      headers: { Range: 'bytes=0-15' },
    });
    expect(rangeRes.status()).toBe(206);
    expect(rangeRes.headers()['accept-ranges']).toBe('bytes');
    expect(rangeRes.headers()['content-type']).toContain('video/mp4');
    expect(rangeRes.headers()['content-range']).toMatch(/^bytes 0-15\/\d+$/);
    expect((await rangeRes.body()).length).toBe(16);

    const oobRangeRes = await request.get('video/averforge-promo-v1-1080p.mp4', {
      headers: { Range: 'bytes=999999999-' },
    });
    expect(oobRangeRes.status()).toBe(416);
    expect(oobRangeRes.headers()['content-range']).toMatch(/^bytes \*\/\d+$/);

    await page.goto('./', { waitUntil: 'networkidle' });

    const filmFigure = page.locator('#film figure.film');
    await expect(filmFigure).toHaveAttribute('data-film-src', './video/averforge-promo-v1-1080p.mp4');
    await expect(filmFigure.locator('video')).toHaveCount(0);
    expect(mp4Requests).toEqual([]);

    await filmFigure.scrollIntoViewIfNeeded();

    const video = filmFigure.locator('video');
    await expect(video).toHaveCount(1);
    await expect(video).toHaveAttribute('controls', '');
    await expect(video).toHaveAttribute('playsinline', '');
    await expect(video).toHaveAttribute('autoplay', '');
    await expect(video).toHaveAttribute('preload', 'metadata');
    expect(await video.evaluate((el) => el.muted)).toBe(true);

    const resolvedSrc = await video.evaluate((el) => {
      const source = el.querySelector('source');
      return el.getAttribute('src') || (source ? source.getAttribute('src') : null);
    });
    expect(resolvedSrc).toBe('./video/averforge-promo-v1-1080p.mp4');

    const cspViolations = await page.evaluate(() => window.__cspViolations);
    expect(cspViolations).toEqual([]);
    expect(thirdParty).toEqual([]);
    expect(errors).toEqual([]);
  });

  // AC-007
  test('AC-007: mobile disclosure menu (< 640px) opens, closes on Escape and link click, and returns focus', async ({ browser }) => {
    const context = await browser.newContext({ viewport: { width: 320, height: 800 }, colorScheme: 'dark' });
    const page = await context.newPage();
    await page.goto('./', { waitUntil: 'networkidle' });

    const installLink = page.locator('.mobile-install-link');
    const menuBtn = page.locator('.menu-toggle');
    const nav = page.locator('#primary-nav');

    await expect(installLink).toBeVisible();
    await expect(menuBtn).toBeVisible();
    await expect(menuBtn).toHaveAttribute('aria-expanded', 'false');
    await expect(menuBtn).toHaveAttribute('aria-controls', 'primary-nav');
    await expect(nav).toBeHidden();

    // Open menu
    await menuBtn.click();
    await expect(menuBtn).toHaveAttribute('aria-expanded', 'true');
    await expect(nav).toBeVisible();

    // Close on Escape and return focus to button
    await page.keyboard.press('Escape');
    await expect(menuBtn).toHaveAttribute('aria-expanded', 'false');
    await expect(nav).toBeHidden();
    await expect(menuBtn).toBeFocused();

    // Re-open, choose a section link, verify menu closes and navigates to target
    await menuBtn.click();
    await expect(nav).toBeVisible();
    await nav.locator('a[href="#approach"]').click();
    await expect(menuBtn).toHaveAttribute('aria-expanded', 'false');
    await expect(nav).toBeHidden();
    await expect(page).toHaveURL(/#approach$/);

    await context.close();
  });

  // AC-007
  test('AC-007: install tabs (including Other) scroll horizontally on narrow screens and copy buttons work with mouse, keyboard, and fallback', async ({ browser }) => {
    const context = await browser.newContext({ viewport: { width: 360, height: 900 }, colorScheme: 'dark' });
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    const page = await context.newPage();
    const { errors } = attachErrorCollectors(page);
    await page.goto('./', { waitUntil: 'networkidle' });

    const claudeTab = page.getByRole('tab', { name: 'Claude Code' });
    const codexTab = page.getByRole('tab', { name: 'Codex' });
    const antigravityTab = page.getByRole('tab', { name: 'Antigravity' });
    const cursorTab = page.getByRole('tab', { name: 'Cursor' });
    const vscodeTab = page.getByRole('tab', { name: 'VS Code' });
    const kiroTab = page.getByRole('tab', { name: 'Kiro' });
    const otherTab = page.getByRole('tab', { name: 'Other', exact: true });

    await expect(otherTab).toHaveText('Other');
    await expect(page.locator('#panel-skillmd h3')).toHaveText(
      'OpenCode, Amp, Cline and any other tool that reads SKILL.md'
    );

    // Tab list stays single-row and scrolls horizontally on 360px without wrapping or overflowing page
    const tablistMetrics = await page.locator('.install-tablist').evaluate((el) => ({
      scrollWidth: el.scrollWidth,
      clientWidth: el.clientWidth,
      height: el.getBoundingClientRect().height,
      docScroll: document.documentElement.scrollWidth,
      docClient: document.documentElement.clientWidth,
    }));
    expect(tablistMetrics.scrollWidth).toBeGreaterThan(tablistMetrics.clientWidth);
    expect(tablistMetrics.height).toBeLessThan(70);
    expect(tablistMetrics.docScroll).toBeLessThanOrEqual(tablistMetrics.docClient);

    // Hero copy button copies exact command without "> "
    const heroCopy = page.locator('[data-copy-target="hero-cmd"]');
    await heroCopy.click();
    await expect(heroCopy).toHaveAttribute('data-copied', 'true');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('/averforge a booking tool for small clinics');

    // Mouse click switches tab
    await codexTab.click();
    await expect(codexTab).toHaveAttribute('aria-selected', 'true');
    await expect(page.locator('#panel-codex')).toBeVisible();
    await expect(page.locator('#panel-claude')).toBeHidden();

    // Keyboard navigation: ArrowRight, End (scrolls "Other" into view), Home, ArrowLeft
    await codexTab.focus();
    await page.keyboard.press('ArrowRight');
    await expect(antigravityTab).toBeFocused();

    await page.keyboard.press('End');
    await expect(otherTab).toBeFocused();
    await expect(page.locator('#panel-skillmd')).toBeVisible();
    const otherBox = await otherTab.boundingBox();
    expect(otherBox && otherBox.x >= 0 && otherBox.x + otherBox.width <= 360).toBeTruthy();

    await page.keyboard.press('Home');
    await expect(claudeTab).toBeFocused();
    await page.keyboard.press('ArrowLeft');
    await expect(otherTab).toBeFocused();

    // Copy buttons (target-based and data-copy-text)
    await antigravityTab.click();
    const copyAntigravity = page.locator('#panel-antigravity .copy-btn');
    await copyAntigravity.click();
    await expect(copyAntigravity).toHaveAttribute('data-copied', 'true');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
      'agy plugin install https://github.com/gujurialekha/averforge'
    );

    await cursorTab.click();
    await page.locator('#panel-cursor .copy-btn').click();
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('https://github.com/gujurialekha/averforge');

    await vscodeTab.click();
    await page.locator('#panel-vscode .copy-btn').click();
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('gujurialekha/averforge#v2.1.0');

    await kiroTab.click();
    await page.locator('#panel-kiro .copy-btn').click();
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('https://github.com/gujurialekha/averforge');

    const guardCopy = page.locator('.guard-callout .copy-btn');
    await guardCopy.focus();
    await page.keyboard.press('Enter');
    await expect(guardCopy).toHaveAttribute('data-copied', 'true');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('python scripts/kit.py guard <tool> <project>');

    // Clipboard-unavailable fallback works for both target-based and data-copy-text buttons
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: () => Promise.reject(new Error('denied')) },
        configurable: true,
      });
    });

    await antigravityTab.click();
    await page.locator('#panel-antigravity .copy-btn').click();
    const antigravityFallback = page.locator('#panel-antigravity .copy-fallback');
    await expect(antigravityFallback).toBeVisible();
    await expect(antigravityFallback).toContainText('Ctrl+C');

    await cursorTab.click();
    await page.locator('#panel-cursor .copy-btn').click();
    const cursorFallback = page.locator('#panel-cursor .copy-fallback');
    await expect(cursorFallback).toBeVisible();
    await expect(cursorFallback).toContainText('https://github.com/gujurialekha/averforge');

    expect(errors).toEqual([]);
    await context.close();
  });

  // AC-007
  test('AC-007: falls back cleanly without JavaScript on mobile nav, #film, and install sections', async ({ browser }) => {
    const context = await browser.newContext({ viewport: { width: 320, height: 800 }, javaScriptEnabled: false, colorScheme: 'dark' });
    const page = await context.newPage();
    await page.goto('./', { waitUntil: 'load' });

    await expect(page.locator('.menu-toggle')).toBeHidden();
    await expect(page.locator('#primary-nav')).toBeVisible();
    await expect(page.locator('#primary-nav a')).toHaveCount(7);

    // #film fallback visible without JS
    await expect(page.locator('#film .film-poster')).toBeVisible();
    await expect(page.locator('#film .film-fallback')).toBeVisible();
    await expect(page.locator('#film .film-fallback a')).toHaveAttribute('href', './video/averforge-promo-v1-1080p.mp4');
    await expect(page.locator('#film video')).toHaveCount(0);
    await expect(page.locator('#film .film-play-btn')).toHaveCount(0);

    await expect(page.locator('.install-tablist')).toBeHidden();
    const panels = page.locator('.install-panel');
    await expect(panels).toHaveCount(12);
    for (let i = 0; i < 12; i += 1) {
      await expect(panels.nth(i)).toBeVisible();
      await expect(panels.nth(i)).not.toHaveAttribute('role', 'tabpanel');
      await expect(panels.nth(i)).not.toHaveAttribute('aria-labelledby', /.+/);
    }

    const firstFaq = page.locator('.faq-item').first();
    await firstFaq.locator('summary').click();
    await expect(firstFaq).toHaveAttribute('open', '');

    await context.close();
  });

  // NFR-001
  test('NFR-001: passes @axe-core/playwright WCAG 2.2 AA scan in dark mode after scroll-reveal', async ({ browser }) => {
    const context = await browser.newContext({ colorScheme: 'dark' });
    const page = await context.newPage();

    await page.goto('./', { waitUntil: 'networkidle' });
    await revealAllSections(page);

    const results = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
      .analyze();
    expect(results.violations, 'Axe violations on landing (dark)').toEqual([]);

    await page.goto('./404.html', { waitUntil: 'networkidle' });
    const notFoundResults = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
      .analyze();
    expect(notFoundResults.violations, 'Axe violations on 404 (dark)').toEqual([]);

    await context.close();
  });

  // NFR-001
  test('NFR-001: has no horizontal overflow and captures dark-mode design-review screenshots at 320, 768, and 1280 px', async ({ browser }) => {
    await mkdir(DESIGN_DIR, { recursive: true });

    for (const width of [320, 768, 1280]) {
      const context = await browser.newContext({
        viewport: { width, height: 900 },
        colorScheme: 'dark',
      });
      const page = await context.newPage();

      await page.goto('./', { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      await revealAllSections(page);

      const overflowLanding = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
      }));
      expect(overflowLanding.scrollWidth, `Horizontal overflow on landing (dark) at ${width}px`).toBeLessThanOrEqual(
        overflowLanding.clientWidth
      );
      const clippedButtons = await page.evaluate(() => {
        const problems = [];
        for (const btn of document.querySelectorAll('.copy-btn')) {
          if (btn.closest('[hidden]')) continue;
          const container = btn.closest('.frame, .panel-cmd-box');
          if (!container) continue;
          const b = btn.getBoundingClientRect();
          const c = container.getBoundingClientRect();
          if (b.width === 0 || b.height === 0 || b.left < c.left - 1 || b.right > c.right + 1) {
            problems.push({ text: btn.textContent?.trim(), bLeft: b.left, bRight: b.right, cLeft: c.left, cRight: c.right });
          }
        }
        return problems;
      });
      expect(clippedButtons, `Clipped copy buttons (dark) at ${width}px`).toEqual([]);

      await page.screenshot({
        path: path.join(DESIGN_DIR, `landing-${width}-dark.png`),
        fullPage: true,
      });

      if (width === 320) {
        await page.locator('.menu-toggle').click();
        await page.screenshot({
          path: path.join(DESIGN_DIR, 'landing-320-menu-open.png'),
          fullPage: false,
        });
      }

      await page.goto('./404.html', { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      const overflow404 = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
      }));
      expect(overflow404.scrollWidth, `Horizontal overflow on 404 (dark) at ${width}px`).toBeLessThanOrEqual(
        overflow404.clientWidth
      );
      await page.screenshot({
        path: path.join(DESIGN_DIR, `404-${width}-dark.png`),
        fullPage: true,
      });

      await context.close();
    }
  });
});
