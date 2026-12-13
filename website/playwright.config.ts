import { defineConfig } from "@playwright/test";


// Routes and schemes for tests/ui-checks.spec.ts (the averforge-testing template); one per screen in the brief.
process.env.UI_ROUTES ??= [
  "home=./", "directory=skills/", "directory:items=blueprint/?area=API", "directory:no-results=blueprint/?q=zzzz",
  "skill=skills/averforge-backend/", "item=blueprint/API-04/", "docs=docs/skills/averforge-backend/API/", "docs:install=docs/", "docs:how-it-works=docs/how-it-works/",
  "collections=collections/", "not-found=no-such-page/",
].join(",");
process.env.UI_SCHEMES ??= "light,dark";

// Runs against the static export (npm run build first), served under the GitHub Pages base path.
export default defineConfig({
  testDir: "./tests",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"]],
  use: { baseURL: "http://127.0.0.1:4173/averforge/", trace: "off" },
  projects: [{ name: "chromium", use: { browserName: "chromium" } }],
  webServer: {
    command: "node tests/static-server.mjs",
    url: "http://127.0.0.1:4173/averforge/",
    reuseExistingServer: !process.env.CI,
    timeout: 15000,
  },
});
