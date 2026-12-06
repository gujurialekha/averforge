"""Runs the rendered UI check template (skills/averforge-testing/templates/ui-checks.spec.ts) for real, with the
Playwright already installed in website/node_modules, against the static pages in tests/fixtures/ui-app/.

Skipped, with the reason, when that Playwright, @axe-core/playwright, Node.js or the Chromium build is missing.
Set AVERFORGE_UI_EVIDENCE=<folder> to keep the screenshots, reports and inventories from each run there.
"""
import functools
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "skills" / "averforge-testing" / "templates" / "ui-checks.spec.ts"
APP = ROOT / "tests" / "fixtures" / "ui-app"
MODULES = ROOT / "website" / "node_modules"
CLI = MODULES / "@playwright" / "test" / "cli.js"
CONFIG = """module.exports = {
  testDir: './specs', outputDir: './results', reporter: [['line']], workers: 2,
  use: { browserName: 'chromium', baseURL: process.env.UI_BASE_URL },
};
"""


def missing():
    if not shutil.which("node"):
        return "Node.js is not installed"
    for need in (CLI, MODULES / "@axe-core" / "playwright"):
        if not need.exists():
            return f"{need.relative_to(ROOT).as_posix()} is missing (run npm ci in website/)"
    return None


def link_modules(link):
    """Points <run>/node_modules at website/node_modules, so the copied spec loads that one Playwright."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(MODULES), str(link))
    else:
        os.symlink(MODULES, link, target_is_directory=True)


@unittest.skipIf(missing(), f"rendered UI checks not run: {missing()}")
class UiRenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(APP))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.run_dir = Path(tempfile.mkdtemp(prefix="ui-render-"))
        (self.run_dir / "specs").mkdir()
        shutil.copy(SPEC, self.run_dir / "specs" / SPEC.name)
        (self.run_dir / "playwright.config.js").write_text(CONFIG, encoding="utf-8")
        self.link = self.run_dir / "node_modules"
        link_modules(self.link)

    def tearDown(self):
        keep = os.environ.get("AVERFORGE_UI_EVIDENCE")
        if keep:
            dest = Path(keep) / self.id().rsplit(".", 1)[-1]
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(self.run_dir, dest, ignore=shutil.ignore_patterns("node_modules", SPEC.name))
        # Remove the link itself first; never let the clean-up walk into website/node_modules.
        os.rmdir(self.link) if os.name == "nt" else os.unlink(self.link)
        if not self.link.exists():
            shutil.rmtree(self.run_dir, ignore_errors=True)

    def playwright(self, routes, *args, **extra):
        env = dict(os.environ, UI_BASE_URL=self.base, UI_ROUTES=routes, **extra)
        r = subprocess.run(["node", str(CLI), "test", "--config", "playwright.config.js", *args],
                           cwd=self.run_dir, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
        return r.returncode, r.stdout + r.stderr

    def report(self, key):
        return json.loads((self.run_dir / "test-results" / "ui-checks" / f"{key}.json").read_text(encoding="utf-8"))

    def test_clean_page_passes_every_check_and_its_baseline(self):
        code, out = self.playwright("members=/index.html", "--update-snapshots", UI_STRESS="1", UI_BASELINE="1")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.report("members-default")["stress"]), 10)
        code, out = self.playwright("members=/index.html", UI_BASELINE="1")
        self.assertEqual(code, 0, out)
        shots = self.run_dir / "test-results" / "design"
        for width in (320, 768, 1280):
            self.assertTrue((shots / f"members-{width}-default.png").is_file())
        self.assertTrue((shots / "members-320-default-pseudo-locale.png").is_file())
        self.assertTrue(list((self.run_dir / "specs").glob("*-snapshots/members-1280-default*.png")))
        report = self.report("members-default")
        self.assertEqual(sorted(report["widths"]), sorted(f"{w}-light" for w in (320, 375, 414, 768, 1024, 1280, 1440)))
        self.assertEqual(report["focus"], [])
        self.assertEqual(report["focusStops"], 8)  # 3 links, the table region, 2 buttons, 2 fields
        inventory = json.loads((self.run_dir / "test-results" / "ui-checks" / "inventory" / "members-default.json")
                               .read_text(encoding="utf-8"))
        self.assertIn("/billing.html", inventory["links"])
        self.assertIn("role (select)", inventory["fields"])
        self.assertIn("form#invite submit", inventory["listeners"])

    def test_planted_problems_each_fail(self):
        code, out = self.playwright("broken=/broken.html")
        self.assertEqual(code, 1, out)
        report = self.report("broken-default")
        narrow = report["widths"]["320-light"]
        self.assertIn("px wide in 320px", narrow["overflow"])
        self.assertTrue(any("Accountant" in c for c in narrow["clipped"]), narrow["clipped"])
        self.assertTrue(any('"Edit"' in s for s in narrow["small"]), narrow["small"])
        axe = {v["id"]: v["impact"] for v in narrow["axe"]}
        self.assertEqual(axe.get("color-contrast"), "serious")
        self.assertEqual(axe.get("image-alt"), "critical")
        self.assertTrue(any("Help" in f for f in report["focus"]), report["focus"])
        self.assertTrue(any("loops forever" in m for m in report["motion"]), report["motion"])
        for text in ("horizontal overflow", "text cut off", "targets under 24px", "axe violations",
                     "focus not visible", "prefers-reduced-motion"):
            self.assertIn(text, out)

    def test_redesign_that_drops_wiring_fails_and_changes_the_baseline(self):
        code, out = self.playwright("members=/index.html", "--update-snapshots", UI_BASELINE="1")
        self.assertEqual(code, 0, out)
        before = self.run_dir / "before"
        shutil.copytree(self.run_dir / "test-results" / "ui-checks" / "inventory", before)
        code, out = self.playwright("members=/redesign.html", UI_BASELINE="1", UI_INVENTORY_BEFORE=str(before))
        self.assertEqual(code, 1, out)
        lost = self.report("members-default")["inventoryDiff"]["lost"]
        self.assertIn("links: /billing.html", lost)
        self.assertIn("fields: role (select)", lost)
        self.assertIn("listeners: form#invite submit", lost)
        self.assertIn("visual change from the baseline", out)
        # Approved removals don't fail; the dropped handler still does.
        allow = "links:/billing.html,fields:role (select),buttons:,headings:,testIds:"
        code, out = self.playwright("members=/redesign.html", UI_INVENTORY_BEFORE=str(before), UI_INVENTORY_ALLOW=allow)
        self.assertEqual(code, 1, out)
        self.assertEqual(self.report("members-default")["inventoryDiff"]["lost"], ["listeners: form#invite submit"])


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == "__main__":
    unittest.main()
