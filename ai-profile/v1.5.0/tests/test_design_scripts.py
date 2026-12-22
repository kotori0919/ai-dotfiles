"""Known-answer checks for design-concept scripts and harness detection; stdlib only."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


contrast = load("contrast_helper", ROOT / "skills/design-concept/scripts/contrast.py")
profile = load("profile_helper_ds", ROOT / "scripts/profile.py")


class ContrastFormats(unittest.TestCase):
    def test_selftest_passes(self):
        self.assertEqual(contrast.selftest(), 0)

    def test_equivalent_spellings_give_the_same_ratio(self):
        base = contrast.ratio("#808080", "#ffffff")
        for spelling in ("rgb(128 128 128)", "rgb(128, 128, 128)", "rgba(128,128,128,1)", "hsl(0 0% 50.1961%)"):
            self.assertAlmostEqual(contrast.ratio(spelling, "#ffffff"), base, places=2, msg=spelling)

    def test_oklch_known_answers(self):
        self.assertAlmostEqual(contrast.ratio("oklch(0 0 0)", "oklch(1 0 0)"), 21.0, places=2)
        self.assertAlmostEqual(contrast.ratio("oklch(0.5 0 0)", "#ffffff"), 6.0, places=2)
        self.assertAlmostEqual(contrast.relative_luminance("oklch(0.6279553606 0.2576833077 29.2338851923)"),
                               contrast.relative_luminance("#ff0000"), places=3)

    def test_percent_and_angle_units(self):
        self.assertAlmostEqual(contrast.relative_luminance("oklch(50% 0 0)"),
                               contrast.relative_luminance("oklch(0.5 0 0)"), places=6)
        self.assertAlmostEqual(contrast.relative_luminance("hsl(0.5turn 100% 50%)"),
                               contrast.relative_luminance("hsl(180deg 100% 50%)"), places=6)

    def test_bad_values_raise(self):
        for bad in ("oklch(0.5 0)", "rgb(1 2)", "hsl(x 0% 0%)", "notacolor"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    contrast.relative_luminance(bad)


class OmpDetection(unittest.TestCase):
    def test_observed_omp_variables_identify_omp(self):
        self.assertEqual(profile.detect_target({"OMPCODE": "1", "PI_SESSION_ID": "x"}), "omp")
        self.assertEqual(profile.detect_target({"PI_SESSION_ID": "x"}), "omp")

    def test_observed_hermes_variable_identifies_hermes(self):
        self.assertEqual(profile.detect_target({"HERMES_AGENT": "true", "HERMES_HOME": "/x"}), "hermes")

    def test_claude_code_still_identified_alone(self):
        self.assertEqual(profile.detect_target({"CLAUDECODE": "1"}), "claude-code")

    def test_two_harness_signals_need_a_decision(self):
        with self.assertRaises(profile.NeedsDecision):
            profile.detect_target({"CLAUDECODE": "1", "OMPCODE": "1"})


class KoreanTypographyWiring(unittest.TestCase):
    def test_reference_is_linked_from_checklist_template_and_module(self):
        ref = ROOT / "skills/design-concept/references/korean-typography.md"
        self.assertTrue(ref.is_file())
        text = ref.read_text(encoding="utf-8")
        for needle in ("U+AC00", "word-break: keep-all", "unicode-range", "font-display", "tabular-nums", "Reserved Font Name"):
            self.assertIn(needle, text)
        for rel in ("skills/design-concept/references/concept-checklist.md", "skills/design-concept/templates/DESIGN.md",
                    "modules/creative.md"):
            self.assertIn("korean-typography", (ROOT / rel).read_text(encoding="utf-8"), rel)

    def test_eval_b22_exists_with_observables(self):
        cases = {c["id"]: c for c in json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8"))["cases"]}
        self.assertGreaterEqual(len(cases["B22"]["expected_observable"]), 4)



class ProfileSkillLinks(unittest.TestCase):
    def test_profile_owned_skills_ship_every_file_they_name(self):
        # Skills are synced from live installs; a reference named in SKILL.md but left behind breaks on-demand loading.
        import re
        for name in ("design-concept", "hardware-design-loop"):
            skill = ROOT / "skills" / name
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            for rel in sorted(set(re.findall(r"`((?:references|scripts|templates)/[A-Za-z0-9._/-]+)`", text))):
                with self.subTest(skill=name, path=rel):
                    self.assertTrue((skill / rel).is_file())


if __name__ == "__main__":
    unittest.main()
