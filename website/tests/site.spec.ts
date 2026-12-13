// Behaviour of the Averforge site: search, filters in the URL, copy, theme, install tabs, CSP and budgets.
import { test, expect, type Page } from "@playwright/test";
import { readFile, readdir } from "node:fs/promises";
import { execFileSync } from "node:child_process";
import { gzipSync } from "node:zlib";
import path from "node:path";

const OUT = path.resolve("out");
const content = async () => JSON.parse(await readFile(path.resolve("src/generated/content.json"), "utf8"));

function watchErrors(page: Page) {
  const errors: string[] = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(e.message));
  return errors;
}

test("pages load with no console errors or CSP violations", async ({ page }) => {
  const errors = watchErrors(page);
  for (const url of ["./", "skills/", "blueprint/API-04/", "docs/skills/averforge-backend/API/", "docs/how-it-works/", "collections/"]) {
    await page.goto(url);
    await page.waitForLoadState("networkidle");
  }
  expect(errors).toEqual([]);
});

test("one h1 per page and counts come from the content index", async ({ page }) => {
  const data = await content();
  await page.goto("./");
  await expect(page.locator("h1")).toHaveCount(1);
  await expect(page.getByRole("list", { name: "Averforge in numbers" })).toContainText(`${data.items.length} items`);
  await expect(page.locator("#skills li")).toHaveCount(data.skills.length);
});

test("search palette opens with / and Ctrl+K, finds an item by ID and returns focus on Escape", async ({ page }) => {
  await page.goto("./");
  const trigger = page.getByRole("button", { name: /^Search/ }).first();
  await trigger.click();
  const input = page.getByRole("combobox");
  await expect(input).toBeFocused();
  await input.fill("api-04");
  await expect(page.getByRole("option").first()).toContainText("API-04");
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await page.keyboard.press("Control+k");
  await expect(page.getByRole("combobox")).toBeVisible();
  await page.keyboard.press("Escape");
  await page.keyboard.press("/");
  await page.getByRole("combobox").fill("idempotency");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/blueprint\/[A-Z]+-\d+\/$/);
});

test("directory filters live in the URL and survive a reload", async ({ page }) => {
  await page.goto("blueprint/");
  await page.locator("summary").filter({ hasText: /^Area/ }).first().click(); // long facets start folded
  await page.getByRole("checkbox", { name: /^API/ }).first().click();
  await expect(page).toHaveURL(/area=API/);
  const status = page.getByRole("status").filter({ hasText: /results?$/ });
  const before = await status.textContent();
  await page.reload();
  await expect(page.getByRole("checkbox", { name: /^API/ }).first()).toBeChecked();
  await expect(status).toHaveText(before!);
  await page.getByRole("button", { name: "Clear all" }).click();
  await expect(page).not.toHaveURL(/area=/);
});

test("item-only filters show only while Blueprint items are listed", async ({ page }) => {
  const legend = (name: string) => page.getByRole("complementary", { name: "Filters" }).getByText(name, { exact: true });
  await page.goto("skills/");
  await expect(legend("Review tier (skills)")).toBeVisible();
  for (const name of ["Phase", "Tier", "Requirement"]) await expect(legend(name)).toHaveCount(0);
  await page.goto("blueprint/");
  for (const name of ["Phase", "Tier", "Requirement"]) await expect(legend(name)).toBeVisible();
  await expect(legend("Review tier (skills)")).toHaveCount(0);
});

test("no results names the filter to drop", async ({ page }) => {
  await page.goto("blueprint/?area=API&phase=P0");
  await expect(page.getByText(/Nothing matches/)).toBeVisible();
  await expect(page.getByText(/Removing/)).toBeVisible();
});

test("install tabs: three tabs plus a More menu reach every agents.json panel, arrow keys move, the choice is remembered", async ({ page }) => {
  const data = await content();
  await page.goto("docs/");
  const tabs = page.getByRole("tablist", { name: "Choose your coding agent" }).getByRole("tab");
  await expect(tabs).toHaveCount(3);
  const label = (p: { id: string; agents: { name: string }[] }) => (p.id === "panel-skillmd" ? "Other agents" : p.agents.map((a) => a.name).join(" / "));
  for (const [n, panel] of data.install.entries()) for (const a of panel.agents) {
    if (n < 3) await tabs.nth(n).click();
    else {
      await page.getByRole("button", { name: /more agents/i }).click();
      await page.getByRole("menuitemradio", { name: label(panel), exact: true }).click();
      await expect(page.getByRole("button", { name: /more agents/i })).toContainText(label(panel));
    }
    await expect(page.getByRole("tabpanel")).toContainText(a.name === "Any other tool that reads SKILL.md" ? "SKILL.md" : a.install.match(/`([^`]+)`/)?.[1] ?? a.install.slice(0, 20));
  }
  await tabs.first().focus();
  await page.keyboard.press("ArrowRight");
  await expect(tabs.nth(1)).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(tabs.nth(1)).toHaveAttribute("aria-selected", "true");
  await page.reload();
  await expect(page.getByRole("tablist", { name: "Choose your coding agent" }).getByRole("tab").nth(1)).toHaveAttribute("aria-selected", "true");
});

test("copy confirms in place", async ({ page, context }) => {
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.goto("docs/");
  const copy = page.getByRole("button", { name: /^Copy command/ }).first();
  await copy.click();
  await expect(page.getByRole("button", { name: /^Copied command/ }).first()).toBeVisible();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toMatch(/averforge/);
});

test("theme: the saved choice applies before paint and System follows the OS", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto("./");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByRole("button", { name: /Change theme/ }).click();
  await page.getByRole("menuitemradio", { name: "Light" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.reload();
  expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe("light");
});

// Budget: 240 kB gzip. React DOM and the Next runtime are about 160 kB of it and Radix (shadcn) about 37 kB;
// the search dialog loads on first open. Lower it when the framework baseline drops.
test("how it works: the animation plays and loops on its own, pauses on request, and the transcript has every step", async ({ page }) => {
  const story = JSON.parse(await readFile(path.resolve("src/content/how-it-works.json"), "utf8"));
  const errors = watchErrors(page);
  await page.goto("docs/how-it-works/");
  const art = page.locator("#how-it-works-art");
  const state = () => art.locator(".hww-bar").evaluate((el) => getComputedStyle(el).animationPlayState);
  await expect(art.locator("svg.hww-root")).toBeVisible();
  expect(await art.locator(".hww-bar").evaluate((el) => getComputedStyle(el).animationIterationCount)).toBe("infinite");
  expect(await state()).toBe("running"); // autoplays
  await page.getByRole("button", { name: "Pause" }).click();
  expect(await state()).toBe("paused");
  await page.getByRole("button", { name: "Play" }).click();
  expect(await state()).toBe("running");
  const transcript = await page.locator("#transcript + ol").innerText();
  for (const s of story.scenes) {
    expect(transcript).toContain(s.title);
    for (const step of s.steps) expect(transcript).toContain(step.gate ?? step.label);
  }
  expect(errors).toEqual([]);
});

test.describe("with reduced motion", () => {
  test.use({ reducedMotion: "reduce" });
  test("how it works: shows the still overview instead of the animation", async ({ page }) => {
    await page.goto("docs/how-it-works/");
    const overview = page.locator("#how-it-works-art .hww-overview");
    expect(await overview.evaluate((el) => getComputedStyle(el).opacity)).toBe("1");
    expect(await page.locator("#how-it-works-art .hww-bar").evaluate((el) => getComputedStyle(el).animationName)).toBe("none");
  });
});

test("the README's animated SVGs match the story", () => {
  execFileSync(process.execPath, [path.resolve("scripts/how-it-works-svg.mjs"), "--check"]); // throws when out of date
});

test("home JavaScript stays within the budget", async () => {
  const html = await readFile(path.join(OUT, "index.html"), "utf8");
  const scripts = [...html.matchAll(/<script[^>]+src="\/averforge\/([^"]+)"/g)].map((m) => m[1]);
  let total = 0;
  for (const s of scripts) total += gzipSync(await readFile(path.join(OUT, s))).length;
  console.log(`home JS: ${(total / 1024).toFixed(1)} kB gzip in ${scripts.length} files`);
  expect(total).toBeLessThan(240 * 1024);
});

test("every Blueprint item and skill has a page", async () => {
  const data = await content();
  const items = await readdir(path.join(OUT, "blueprint"));
  const skills = await readdir(path.join(OUT, "skills"));
  for (const i of data.items) expect(items).toContain(i.id);
  for (const s of data.skills) expect(skills).toContain(s.slug);
});
