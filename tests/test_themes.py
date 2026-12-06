"""The design library in averforge-frontend: theme presets, the UI rule catalogue and the layout library.

Themes are checked the way a reviewer would check a palette: every text pair meets WCAG 2.2 AA contrast (4.5:1),
the focus colour meets the 3:1 non-text minimum, every colour is inside the sRGB gamut, fonts are open-licence, and no
two themes share a display face. The colour maths is the checker's own (tokens-check), so projects get the same test.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "skills" / "averforge-frontend"
REFS = FRONTEND / "references"
THEMES = REFS / "themes"
sys.path.insert(0, str(ROOT / "scripts"))
import averforge_check as wc  # noqa: E402

DECL = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
HEADER_FIELDS = ("Slug", "Fits", "Audience", "Use", "Paper", "Display", "Body", "Mono", "Accent", "Keywords")
SECTIONS = ("Tokens", "Type", "Surfaces, borders and shadows", "Spacing and density", "Components", "Interaction",
            "Motion", "Responsive", "Do not")
REQUIRED_TOKENS = ("--paper", "--surface", "--ink", "--muted", "--rule", "--accent", "--accent-ink", "--focus",
                   "--success", "--warning", "--danger", "--font-display", "--font-body", "--font-mono", "--radius",
                   "--radius-control", "--row-height", "--content-width", "--ease", "--duration-quick",
                   "--duration-base")
COLOUR_TOKENS = ("--paper", "--surface", "--ink", "--muted", "--rule", "--accent", "--accent-ink", "--focus",
                 "--success", "--warning", "--danger")
TEXT_PAIRS, NON_TEXT_PAIRS = wc.TEXT_PAIRS, wc.NON_TEXT_PAIRS
OPEN_LICENCES = ("SIL OFL 1.1", "Apache 2.0")


def oklch_to_linear_srgb(value):
    rgb = wc.linear_rgb(value)
    if rgb is None:
        raise ValueError(f"not an oklch() colour: {value}")
    return rgb


in_gamut, contrast = wc.in_gamut, wc.contrast


def theme_files():
    return sorted(p for p in THEMES.glob("*.md") if p.name != "index.md")


def parse_theme(path):
    text = path.read_text(encoding="utf-8")
    header = dict(re.findall(r"(?m)^([A-Z][a-z]+): (.+)$", text.split("\n## ", 1)[0]))
    sections = re.findall(r"(?m)^## (.+)$", text)
    css = re.search(r"(?s)## Tokens\n.*?```css\n(.*?)```", text)
    blocks = {}
    if css:
        light, _, dark = css.group(1).partition("@media (prefers-color-scheme: dark)")
        blocks["light"] = dict(DECL.findall(light))
        if dark:
            blocks["dark"] = {**blocks["light"], **dict(DECL.findall(dark))}
    return text, header, sections, blocks


class OklchTest(unittest.TestCase):
    """The converter itself, against values with known answers."""

    def test_known_values(self):
        for value, rgb in (("oklch(100% 0 0)", (1, 1, 1)), ("oklch(0% 0 0)", (0, 0, 0)),
                           ("oklch(62.8% 0.2577 29.23)", (1, 0, 0))):
            for got, want in zip(oklch_to_linear_srgb(value), rgb):
                self.assertAlmostEqual(got, want, places=2)
        self.assertAlmostEqual(contrast("oklch(0% 0 0)", "oklch(100% 0 0)"), 21.0, places=1)
        self.assertFalse(in_gamut(oklch_to_linear_srgb("oklch(70% 0.4 150)")))


class ThemeCatalogueTest(unittest.TestCase):
    def test_twelve_themes_listed_in_the_index(self):
        files = theme_files()
        self.assertEqual(len(files), 12, [f.name for f in files])
        index = (THEMES / "index.md").read_text(encoding="utf-8")
        for f in files:
            self.assertIn(f"]({f.name})", index, f"{f.name} missing from themes/index.md")
        for target in re.findall(r"\]\(([a-z0-9-]+\.md)\)", index):
            self.assertTrue((THEMES / target).exists(), f"index links to missing {target}")

    def test_every_theme_has_the_required_fields_sections_and_tokens(self):
        for f in theme_files():
            text, header, sections, blocks = parse_theme(f)
            with self.subTest(theme=f.name):
                for field in HEADER_FIELDS:
                    self.assertIn(field, header, f"{f.name}: no {field}: line")
                self.assertEqual(header["Slug"], f.stem)
                self.assertIn(header["Use"], ("all day", "now and then", "marketing"))
                self.assertIn(header["Paper"], ("light", "dark"))
                self.assertEqual([s for s in sections if s in SECTIONS], list(SECTIONS), f"{f.name}: sections")
                self.assertIn("light", blocks, f"{f.name}: no css token block")
                for token in REQUIRED_TOKENS:
                    self.assertIn(token, blocks["light"], f"{f.name}: no {token}")
                self.assertGreaterEqual(len(re.findall(r"(?m)^- ", text.split("## Do not", 1)[1])), 3,
                                        f"{f.name}: fewer than three do-nots")
                self.assertLessEqual(len(text.encode("utf-8")), 10_000)

    def test_contrast_and_gamut(self):
        for f in theme_files():
            _, _, _, blocks = parse_theme(f)
            for mode, tokens in blocks.items():
                for token in COLOUR_TOKENS:
                    with self.subTest(theme=f.name, mode=mode, token=token):
                        self.assertTrue(in_gamut(oklch_to_linear_srgb(tokens[token])),
                                        f"{f.name} {mode} {token} {tokens[token]} is outside sRGB")
                for pairs, minimum in ((TEXT_PAIRS, 4.5), (NON_TEXT_PAIRS, 3.0)):
                    for fg, bg in pairs:
                        ratio = contrast(tokens[fg], tokens[bg])
                        with self.subTest(theme=f.name, mode=mode, pair=f"{fg} on {bg}"):
                            self.assertGreaterEqual(ratio, minimum, f"{f.name} {mode}: {fg} on {bg} is {ratio:.2f}:1")

    def test_tokens_check_passes_every_theme(self):
        """What a project runs on its tokens file after `theme apply` agrees with the catalogue test."""
        for f in theme_files():
            result = wc.tokens_check(f)
            with self.subTest(theme=f.name):
                self.assertEqual(result["missing"], [])
                self.assertEqual(result["gamut"], [])
                self.assertTrue(result["pairs"] and all(p["ok"] for p in result["pairs"]))

    def test_open_licence_fonts_and_distinct_display_faces(self):
        faces = {}
        for f in theme_files():
            _, header, _, blocks = parse_theme(f)
            for role, token in (("Display", "--font-display"), ("Body", "--font-body"), ("Mono", "--font-mono")):
                with self.subTest(theme=f.name, role=role):
                    m = re.fullmatch(r"(.+?) \((.+)\)", header[role])
                    self.assertTrue(m, f"{f.name}: {role}: needs '<family> (<licence>)'")
                    self.assertIn(m.group(2), OPEN_LICENCES)
                    self.assertTrue(blocks["light"][token].strip().startswith(f'"{m.group(1)}"'),
                                    f"{f.name}: {token} must start with \"{m.group(1)}\"")
            display = header["Display"].split(" (")[0]
            self.assertNotIn(display, faces, f"{f.name} and {faces.get(display)} share the display face {display}")
            faces[display] = f.name


class DesignRulesTest(unittest.TestCase):
    RULES = REFS / "design-rules.md"

    def rows(self):
        text = self.RULES.read_text(encoding="utf-8")
        return {m.group(1): m.group(2) for m in re.finditer(r"(?m)^\| (UI-\d\d) \|[^|]+\| (\w+) \|", text)}

    def test_static_rules_match_ui_lint(self):
        rows = self.rows()
        for rule, (severity, _) in wc.UI_RULES.items():
            self.assertEqual(rows.get(rule), severity, f"{rule}: design-rules.md and ui-lint disagree")

    def test_ids_are_unique_and_severities_known(self):
        text = self.RULES.read_text(encoding="utf-8")
        ids = re.findall(r"(?m)^\| (UI-\d\d) \|", text)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 25)
        for rule, severity in self.rows().items():
            self.assertIn(severity, wc.SEVERITIES, rule)

    def test_generic_signs_list_lives_in_one_place(self):
        signs = "Signs of a generic AI interface"
        homes = [p for p in FRONTEND.rglob("*.md") if signs in p.read_text(encoding="utf-8")]
        self.assertEqual([p.name for p in homes], ["design-rules.md"])
        brief = (REFS / "design-brief.md").read_text(encoding="utf-8")
        self.assertIn("](design-rules.md", brief)
        self.assertNotIn("Purple-to-blue gradients", brief)


class LayoutsTest(unittest.TestCase):
    def test_every_layout_named_in_a_table_is_defined(self):
        text = (REFS / "layouts.md").read_text(encoding="utf-8")
        defined = set(re.findall(r"(?m)^\| \*\*([A-Z]\d+)\*\* ", text))
        self.assertGreaterEqual(len(defined), 12)
        used = set(re.findall(r"\b([LAD]\d+)\b", text))
        self.assertEqual(used - defined, set(), "layouts named but not defined")


if __name__ == "__main__":
    unittest.main()
