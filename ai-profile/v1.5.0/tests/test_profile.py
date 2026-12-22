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
        self.work = Path(self.temporary.name).resolve()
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


class InstallOperations(unittest.TestCase):
    """Global install per harness in a fake home; no harness binaries required."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="install-test-")
        self.work = Path(self.temporary.name).resolve()
        self.kit = self.work / "download dir" / "ai-profile-kit"
        shutil.copytree(ROOT, self.kit, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        checksums(self.kit)
        self.home = self.work / "home"
        self.home.mkdir()
        self.skill_names = [s["name"] for s in json.loads((self.kit / "manifest.json").read_text())["bundled_skills"]
                            if s.get("auto_install")]

    def tearDown(self):
        self.temporary.cleanup()

    def skill_names_for(self, target):
        return [s["name"] for s in profile.bundled_auto_skills(self.kit, set(), target)]

    def install(self, target, env=None, **kw):
        return profile.install(target, self.home, env or {}, cwd=self.work, root=self.kit, **kw)

    def test_each_harness_gets_one_block_pointing_at_stable_copy(self):
        expected = {"claude-code": (".claude/CLAUDE.md", ".claude/skills"),
                    "codex": (".codex/AGENTS.md", ".agents/skills"),
                    "omp": (".omp/agent/AGENTS.md", ".agents/skills"),
                    "hermes": (".hermes/SOUL.md", ".hermes/skills")}
        stable = self.home / ".ai-profile-kit" / profile.VERSION
        for target, (instruction, skills) in expected.items():
            with self.subTest(target=target):
                result = self.install(target)
                self.assertEqual(result["status"], "INSTALLED_FILE_ONLY", result)
                text = (self.home / instruction).read_text(encoding="utf-8")
                self.assertEqual(text.count(profile.BEGIN), 1)
                self.assertIn(f"# Kotori AI Profile {profile.VERSION}", text)
                self.assertIn(f"{stable.as_posix()}/modules/creative.md", text)
                self.assertIn(f"{stable.as_posix()}/skills/design-concept/SKILL.md", text)
                self.assertNotIn(self.kit.as_posix(), text)
                for name in self.skill_names_for(target):
                    self.assertTrue((self.home / skills / name / "SKILL.md").is_file())
                self.assertEqual(list((self.home / skills).glob(".profile-staging-*")), [])
        profile.verify_kit(stable)

    def test_second_install_is_no_change(self):
        self.install("claude-code")
        before = (self.home / ".claude/CLAUDE.md").read_bytes()
        result = self.install("claude-code")
        self.assertEqual(result["instruction_status"], "NO_CHANGE")
        self.assertTrue(all(s["status"] == "UNCHANGED" for s in result["skills"]))
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_bytes(), before)

    def test_upgrade_keeps_user_text_and_backs_up_changed_skill_outside_loading_path(self):
        claude = self.home / ".claude"
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("내 지침\n" + profile.BEGIN + "\n# Kotori AI Profile 1.2.1\nold\n"
                                          + profile.END + "\n끝\n", encoding="utf-8")
        old_skill = claude / "skills" / "design-concept"
        old_skill.mkdir(parents=True)
        (old_skill / "SKILL.md").write_text("---\nname: design-concept\n---\nold\n", encoding="utf-8")
        result = self.install("claude-code")
        text = (claude / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("내 지침\n") and text.endswith("끝\n"))
        self.assertNotIn("1.2.1", text)
        record = next(s for s in result["skills"] if s["name"] == "design-concept")
        self.assertEqual(record["status"], "INSTALLED")
        backup = Path(record["backup"])
        self.assertFalse(backup.is_relative_to(claude / "skills"))
        self.assertIn("old", (backup / "SKILL.md").read_text(encoding="utf-8"))

    def test_uninstall_restores_file_and_previous_skill(self):
        claude = self.home / ".claude"
        (claude / "skills" / "design-concept").mkdir(parents=True)
        (claude / "skills" / "design-concept" / "SKILL.md").write_text("previous\n", encoding="utf-8")
        (claude / "CLAUDE.md").write_text("mine\n", encoding="utf-8")
        result = self.install("claude-code")
        receipt = Path(result["install_receipt"])
        out = profile.uninstall(receipt, result["install_receipt_sha256"])
        self.assertEqual((claude / "CLAUDE.md").read_text(encoding="utf-8"), "mine\n")
        self.assertEqual((claude / "skills/design-concept/SKILL.md").read_text(encoding="utf-8"), "previous\n")
        self.assertFalse((claude / "skills/hardware-verification-plan").exists())
        self.assertEqual(out["instruction"]["status"], "RESTORED")

    def test_uninstall_keeps_skill_edited_after_install(self):
        result = self.install("claude-code")
        edited = self.home / ".claude/skills/design-concept/SKILL.md"
        edited.write_text(edited.read_text(encoding="utf-8") + "my note\n", encoding="utf-8")
        out = profile.uninstall(Path(result["install_receipt"]), result["install_receipt_sha256"])
        statuses = {s["name"]: s["status"] for s in out["skills"]}
        self.assertEqual(statuses["design-concept"], "KEPT_CHANGED_SINCE_INSTALL")
        self.assertTrue(edited.is_file())

    def test_codex_override_needs_decision_and_writes_nothing(self):
        codex = self.home / ".codex"
        codex.mkdir()
        (codex / "AGENTS.override.md").write_text("temporary rules\n", encoding="utf-8")
        with self.assertRaises(profile.NeedsDecision):
            self.install("codex")
        self.assertFalse((codex / "AGENTS.md").exists())
        self.assertFalse((self.home / ".ai-profile-kit").exists())

    def test_codex_override_used_when_user_selects_it(self):
        codex = self.home / ".codex"
        codex.mkdir()
        (codex / "AGENTS.override.md").write_text("temporary rules\n", encoding="utf-8")
        result = self.install("codex", config_dir=codex, file_name="AGENTS.override.md")
        self.assertEqual(result["instruction_file"], str(codex / "AGENTS.override.md"))
        self.assertEqual(self.install("codex")["instruction_status"], "NO_CHANGE")

    def test_named_profiles_need_explicit_config_dir(self):
        (self.home / ".omp/profiles/work").mkdir(parents=True)
        (self.home / ".hermes/profiles/coder").mkdir(parents=True)
        for target in ("omp", "hermes"):
            with self.subTest(target=target), self.assertRaises(profile.NeedsDecision):
                self.install(target)
        chosen = self.home / ".hermes/profiles/coder"
        result = self.install("hermes", config_dir=chosen)
        self.assertTrue((chosen / "SOUL.md").is_file())
        self.assertTrue((chosen / "skills/design-concept/SKILL.md").is_file())
        self.assertEqual(result["status"], "INSTALLED_FILE_ONLY")

    def test_environment_paths_are_honored(self):
        custom = self.work / "claude-config"
        self.install("claude-code", env={"CLAUDE_CONFIG_DIR": str(custom)})
        self.assertTrue((custom / "CLAUDE.md").is_file())
        self.assertFalse((self.home / ".claude").exists())

    def test_auto_detection_requires_one_signal(self):
        self.assertEqual(profile.detect_target({"CLAUDECODE": "1"}), "claude-code")
        self.assertEqual(profile.detect_target({"CODEX_SANDBOX": "seatbelt"}), "codex")
        with self.assertRaises(profile.NeedsDecision):
            profile.detect_target({"CODEX_HOME": "/x"})
        with self.assertRaises(profile.NeedsDecision):
            profile.detect_target({"CLAUDECODE": "1", "CODEX_SANDBOX": "x"})

    def test_legacy_profile_blocks_install_before_any_write(self):
        claude = self.home / ".claude"
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("## Engineering Profile v1\nold rules\n", encoding="utf-8")
        with self.assertRaisesRegex(profile.ProfileError, "legacy Engineering Profile"):
            self.install("claude-code")
        self.assertFalse((self.home / ".ai-profile-kit").exists())
        self.assertFalse((claude / "skills").exists())

    def test_legacy_comment_markers_need_a_decision_and_are_reported(self):
        # Shapes left by engineering-profile 1.1.0 adapters on the Linux host this release was built on.
        claude = self.home / ".claude"
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("# graphify\n\n<!-- BEGIN engineering-profile -->\n# Shared Engineering Contract\n"
                                          "<!-- END engineering-profile -->\n", encoding="utf-8")
        with self.assertRaises(profile.NeedsDecision):
            self.install("claude-code")
        self.assertFalse((claude / "skills").exists())
        omp = self.home / ".omp" / "agent"
        omp.mkdir(parents=True)
        (omp / "APPEND_SYSTEM.md").write_text("<!-- Managed by engineering-profile/adapters/omp/install.sh -->\nrules\n",
                                             encoding="utf-8")
        result = self.install("omp", dry_run=True)
        self.assertIn(str(omp / "APPEND_SYSTEM.md"), [f["path"] for f in result["other_files_with_core_blocks"]])

    def test_dry_run_writes_nothing(self):
        result = self.install("omp", dry_run=True)
        self.assertEqual(result["status"], "DRY_RUN")
        self.assertEqual([p for p in self.home.rglob("*")], [])

    def test_unsafe_skill_archive_is_rejected(self):
        staging = self.work / "staging"
        staging.mkdir()
        bad = self.work / "bad.skill"
        import zipfile
        with zipfile.ZipFile(bad, "w") as archive:
            archive.writestr("evil/../../escape.txt", "x")
        with self.assertRaisesRegex(profile.ProfileError, "Unsafe entry"):
            profile.stage_skill({"name": "evil", "path": "bad.skill"}, self.work, staging)
        self.assertFalse((self.work / "escape.txt").exists())

    def test_impeccable_variant_matches_harness(self):
        expect = {"claude-code": (".claude/skills", "user-invocable: true"),
                  "hermes": (".hermes/skills", ".hermes/skills/impeccable/scripts"),
                  "codex": (".agents/skills", ".agents/skills/impeccable/scripts")}
        for target, (skills, marker) in expect.items():
            with self.subTest(target=target):
                self.install(target)
                text = (self.home / skills / "impeccable" / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(marker, text)
                self.assertTrue((self.home / skills / "impeccable" / "LICENSE").is_file())

    def test_exec_bits_restored_for_shebang_scripts(self):
        launcher = self.kit / "skills/impeccable/scripts/impeccable"
        launcher.chmod(0o644)
        checksums(self.kit)
        self.install("codex")
        installed = self.home / ".agents/skills/impeccable/scripts/impeccable"
        self.assertTrue(os.access(installed, os.X_OK))

    def test_install_all_covers_detected_and_isolates_decisions(self):
        (self.home / ".claude").mkdir()
        (self.home / ".hermes").mkdir()
        codex = self.home / ".codex"
        codex.mkdir()
        (codex / "AGENTS.override.md").write_text("temporary\n", encoding="utf-8")
        result = profile.install_all(self.home, {}, cwd=self.work, root=self.kit, which=lambda name: None)
        statuses = {t: r["status"] for t, r in result["harnesses"].items()}
        self.assertEqual(statuses, {"omp": "NOT_DETECTED", "codex": "NEEDS_DECISION",
                                    "hermes": "INSTALLED_FILE_ONLY", "claude-code": "INSTALLED_FILE_ONLY"})
        self.assertEqual(result["status"], "PARTIAL")
        self.assertFalse((codex / "AGENTS.md").exists())
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())

    def test_install_all_detects_cli_on_path(self):
        found = profile.present_targets(self.home, {}, which=lambda name: "/usr/bin/omp" if name == "omp" else None)
        self.assertEqual(list(found), ["omp"])
        self.assertEqual(profile.install_all(self.home, {}, cwd=self.work, root=self.kit,
                                             which=lambda name: None)["status"], "NOTHING_DETECTED")

    def test_root_install_py_runs_all_mode(self):
        (self.home / ".claude").mkdir()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PATH="")
        for key in ("CLAUDE_CONFIG_DIR", "CODEX_HOME", "HERMES_HOME"):
            env.pop(key, None)
        done = subprocess.run([sys.executable, str(self.kit / "install.py"), "--home", str(self.home)],
                              text=True, capture_output=True, env=env, cwd=self.work)
        self.assertEqual(done.returncode, 0, done.stderr + done.stdout)
        out = json.loads(done.stdout)
        self.assertEqual(out["harnesses"]["claude-code"]["status"], "INSTALLED_FILE_ONLY")
        self.assertIn("claude-code", done.stderr)
        self.assertTrue((self.home / ".claude/skills/hardware-design-loop/SKILL.md").is_file())

    def test_cli_install_reports_next_session_check(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        for key in ("CLAUDE_CONFIG_DIR", "CODEX_HOME", "HERMES_HOME"):
            env.pop(key, None)
        done = subprocess.run([sys.executable, str(self.kit / "scripts/profile.py"), "install", "--target", "codex",
                               "--home", str(self.home)], text=True, capture_output=True, env=env, cwd=self.work)
        self.assertEqual(done.returncode, 0, done.stderr + done.stdout)
        out = json.loads(done.stdout)
        self.assertIn("new Codex session", out["next_session_check"])
        self.assertTrue((self.home / ".codex/AGENTS.md").is_file())


if __name__ == "__main__":
    unittest.main()
