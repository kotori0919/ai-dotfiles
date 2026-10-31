"""Behavioral file-operation checks in temporary homes; no installed runtime required."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("profile_helper", ROOT / "scripts" / "profile.py")
profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile)


def checksums(root: Path) -> None:
    paths = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name != "CONTENTS.sha256" and "__pycache__" not in p.parts)
    (root / "CONTENTS.sha256").write_text("".join(
        hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(root).as_posix() + "\n"
        for p in paths), encoding="utf-8")


class ProfileOperations(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="profile-test-")
        self.work = Path(self.temporary.name)
        self.kit = self.work / "package with spaces"
        shutil.copytree(ROOT, self.kit, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        checksums(self.kit)
        self.home = self.work / "home with spaces"
        self.home.mkdir()
        self.file = self.home / "AGENTS.md"

    def tearDown(self):
        self.temporary.cleanup()

    def save_plan(self, target="codex", file=None):
        plan = profile.build_plan(target, file or self.file, self.kit)
        path = self.work / "reviewed plan.json"
        path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path, profile.digest(path.read_bytes())

    def run_cli(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(self.kit / "scripts/profile.py"), *map(str, args)],
                              text=True, capture_output=True, env=env, cwd=self.work)

    def test_existing_crlf_content_mode_and_restore(self):
        original = "# Project\r\n사용자 지침은 유지한다.\r\n".encode("utf-8")
        self.file.write_bytes(original)
        self.file.chmod(0o640)
        plan, sha = self.save_plan()
        self.assertEqual(self.file.read_bytes(), original)
        result = profile.apply_plan(plan, sha)
        self.assertEqual(result["status"], "APPLIED_FILE_ONLY")
        installed = self.file.read_bytes()
        self.assertTrue(installed.startswith(original))
        self.assertNotIn(b"\n", installed.replace(b"\r\n", b""))
        self.assertEqual(stat.S_IMODE(self.file.stat().st_mode), 0o640)
        restored = profile.restore(Path(result["receipt"]), result["receipt_sha256"])
        self.assertEqual(restored["status"], "RESTORED")
        self.assertEqual(self.file.read_bytes(), original)
        self.assertEqual(stat.S_IMODE(self.file.stat().st_mode), 0o640)

    def test_repeat_apply_is_idempotent(self):
        self.file.write_text("Keep project instructions.\n", encoding="utf-8")
        plan, sha = self.save_plan()
        first = profile.apply_plan(plan, sha)
        before = self.file.read_bytes()
        backups = list(self.home.glob("*.bak"))
        second = profile.apply_plan(plan, sha)
        self.assertEqual(second["status"], "NO_CHANGE")
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual(self.file.read_text().count(profile.BEGIN), 1)
        self.assertEqual(list(self.home.glob("*.bak")), backups)
        self.assertTrue(Path(first["receipt"]).exists())

    def test_new_file_restore_removes_only_created_file(self):
        plan, sha = self.save_plan()
        result = profile.apply_plan(plan, sha)
        other = self.home / "keep.txt"
        other.write_text("unrelated", encoding="utf-8")
        profile.restore(Path(result["receipt"]), result["receipt_sha256"])
        self.assertFalse(self.file.exists())
        self.assertEqual(other.read_text(), "unrelated")

    def test_changed_instruction_blocks_apply(self):
        self.file.write_text("first", encoding="utf-8")
        plan, sha = self.save_plan()
        self.file.write_text("concurrent user edit", encoding="utf-8")
        with self.assertRaisesRegex(profile.ProfileError, "changed since planning"):
            profile.apply_plan(plan, sha)
        self.assertEqual(self.file.read_text(), "concurrent user edit")

    def test_later_user_edit_blocks_restore(self):
        self.file.write_text("original", encoding="utf-8")
        plan, sha = self.save_plan()
        result = profile.apply_plan(plan, sha)
        with self.file.open("a", encoding="utf-8") as out:
            out.write("\nLater user instruction.\n")
        current = self.file.read_bytes()
        with self.assertRaisesRegex(profile.ProfileError, "edited after apply"):
            profile.restore(Path(result["receipt"]), result["receipt_sha256"])
        self.assertEqual(self.file.read_bytes(), current)

    def test_modified_plan_destination_is_rejected_by_review_hash(self):
        self.file.write_text("same initial content", encoding="utf-8")
        other = self.home / "OTHER.md"
        other.write_bytes(self.file.read_bytes())
        plan, reviewed_sha = self.save_plan()
        value = json.loads(plan.read_text())
        value["instruction_file"] = str(other)
        plan.write_text(json.dumps(value), encoding="utf-8")
        with self.assertRaisesRegex(profile.ProfileError, "reviewed file hash"):
            profile.apply_plan(plan, reviewed_sha)
        self.assertEqual(other.read_text(), "same initial content")

    def test_inconsistent_receipt_cannot_delete_existing_file(self):
        self.file.write_text("original", encoding="utf-8")
        plan, sha = self.save_plan()
        result = profile.apply_plan(plan, sha)
        receipt = Path(result["receipt"])
        value = json.loads(receipt.read_text())
        value["before_exists"] = False
        receipt.write_text(json.dumps(value), encoding="utf-8")
        installed = self.file.read_bytes()
        with self.assertRaisesRegex(profile.ProfileError, "reviewed file hash"):
            profile.restore(receipt, result["receipt_sha256"])
        with self.assertRaisesRegex(profile.ProfileError, "missing source cannot"):
            profile.restore(receipt, profile.digest(receipt.read_bytes()))
        self.assertEqual(self.file.read_bytes(), installed)

    def test_plan_output_cannot_be_instruction_target(self):
        out = self.run_cli("plan", "--target", "codex", "--file", self.file,
                           "--out", self.home / ".." / self.home.name / "AGENTS.md")
        self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
        self.assertIn("different files", out.stderr)
        self.assertFalse(self.file.exists())

    def test_malformed_plan_type_has_controlled_error(self):
        plan, _ = self.save_plan()
        value = json.loads(plan.read_text())
        value["after_text"] = []
        plan.write_text(json.dumps(value), encoding="utf-8")
        out = self.run_cli("apply", "--plan", plan,
                           "--expect-sha256", profile.digest(plan.read_bytes()))
        self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
        self.assertIn("non-text output", out.stderr)
        self.assertNotIn("Traceback", out.stderr)
        self.assertFalse(self.file.exists())

    def test_symlink_leaf_and_parent_are_rejected(self):
        real = self.work / "real"
        real.mkdir()
        (real / "AGENTS.md").write_text("keep", encoding="utf-8")
        try:
            self.file.symlink_to(real / "AGENTS.md")
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable in this environment.")
        with self.assertRaises(profile.ProfileError):
            profile.build_plan("codex", self.file, self.kit)
        alias = self.work / "alias"
        alias.symlink_to(real, target_is_directory=True)
        with self.assertRaises(profile.ProfileError):
            profile.build_plan("codex", alias / "AGENTS.md", self.kit)
        self.assertEqual((real / "AGENTS.md").read_text(), "keep")

    def test_duplicate_markers_do_not_trigger_replacement(self):
        original = (profile.BEGIN + "\nold\n" + profile.END + "\n") * 2
        self.file.write_text(original, encoding="utf-8")
        with self.assertRaisesRegex(profile.ProfileError, "Duplicate or malformed"):
            profile.build_plan("codex", self.file, self.kit)
        self.assertEqual(self.file.read_text(), original)

    def test_replace_one_block_preserves_suffix_exactly(self):
        original = "Before\n" + profile.BEGIN + "\nold\n" + profile.END + "\nAfter\n"
        result = profile.merge_text(original, profile.BEGIN + "\nnew\n" + profile.END + "\n")
        self.assertEqual(result, "Before\n" + profile.BEGIN + "\nnew\n" + profile.END + "\nAfter\n")

    def test_changed_package_blocks_apply(self):
        plan, sha = self.save_plan()
        with (self.kit / "modules/learning.md").open("a", encoding="utf-8") as out:
            out.write("changed")
        with self.assertRaisesRegex(profile.ProfileError, "integrity check failed"):
            profile.apply_plan(plan, sha)
        self.assertFalse(self.file.exists())

    def test_inspect_reads_fake_home_without_mutation(self):
        root = self.home / ".codex"
        root.mkdir()
        file = root / "AGENTS.override.md"
        file.write_text("specific override", encoding="utf-8")
        before = {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()}
        result = profile.inspect("codex", self.home, self.home, use_environment=False)
        after = {p: p.read_bytes() for p in self.home.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(result["status"], "DISCOVERY_ONLY")
        self.assertIn(str(file), [x["path"] for x in result["candidate_files"]])

    def test_every_runtime_render_resolves_accessible_module_paths(self):
        for target in profile.TARGETS:
            text = profile.render(target, self.kit)
            self.assertEqual(text.count(profile.BEGIN), 1)
            self.assertNotIn("{{PROFILE_ROOT}}", text)
            for module in ("engineering", "research", "creative", "learning", "planning"):
                expected = self.kit / "modules" / (module + ".md")
                self.assertIn(expected.as_posix(), text)
                self.assertTrue(expected.is_file())

    def test_bundled_skill_must_be_present_and_in_checksum_inventory(self):
        relative = json.loads((self.kit / "manifest.json").read_text())["bundled_skills"][0]["path"]
        bundled = self.kit / relative
        self.assertTrue(bundled.is_file())
        bundled.unlink()
        checksums(self.kit)
        with self.assertRaisesRegex(profile.ProfileError, "missing required package files"):
            profile.verify_kit(self.kit)

    def test_bundled_skill_tampering_blocks_apply(self):
        plan, sha = self.save_plan()
        relative = json.loads((self.kit / "manifest.json").read_text())["bundled_skills"][0]["path"]
        with (self.kit / relative).open("ab") as out:
            out.write(b"tampered")
        with self.assertRaisesRegex(profile.ProfileError, "integrity check failed"):
            profile.apply_plan(plan, sha)
        self.assertFalse(self.file.exists())

    def test_upgrade_and_restore_preserve_custom_instructions(self):
        original = ("User preference before.\n" + profile.BEGIN +
                    "\n# Kotori AI Profile 1.2.0\nPrevious core.\n" + profile.END +
                    "\nUser preference after.\n").encode()
        self.file.write_bytes(original)
        plan, sha = self.save_plan()
        result = profile.apply_plan(plan, sha)
        installed = self.file.read_text()
        self.assertEqual(installed.count(profile.BEGIN), 1)
        self.assertNotIn("# Kotori AI Profile 1.2.0", installed)
        self.assertTrue(installed.startswith("User preference before.\n"))
        self.assertTrue(installed.endswith("User preference after.\n"))
        profile.restore(Path(result["receipt"]), result["receipt_sha256"])
        self.assertEqual(self.file.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
