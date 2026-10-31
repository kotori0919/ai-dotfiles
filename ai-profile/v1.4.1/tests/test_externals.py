"""externals.py and only_targets checks in temporary homes; no network, no real tool runs."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("externals_helper", ROOT / "scripts" / "externals.py")
ext = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ext)
profile = ext.P


def checksums(root: Path) -> None:
    paths = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name != "CONTENTS.sha256" and "__pycache__" not in p.parts)
    (root / "CONTENTS.sha256").write_text("".join(
        hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(root).as_posix() + "\n"
        for p in paths), encoding="utf-8")


class FakeRun:
    def __init__(self, code=0):
        self.calls, self.code = [], code

    def __call__(self, cmd, **kwargs):
        self.calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, self.code, "", "boom" if self.code else "")


class ExternalsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="externals-test-")
        self.work = Path(self.tmp.name).resolve()
        self.kit = self.work / "kit"
        shutil.copytree(ROOT, self.kit, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        checksums(self.kit)
        self.home = self.work / "home"
        (self.home / ".omp" / "agent").mkdir(parents=True)
        self.mcp = self.home / ".omp" / "agent" / "mcp.json"
        self.mcp.write_text(json.dumps({"mcpServers": {"keep-me": {"type": "stdio", "command": "x", "args": []}}}, indent=2) + "\n")
        self.which = lambda name: None if name == "headroom" else f"/bin/{name}"

    def tearDown(self):
        self.tmp.cleanup()

    def apply(self, run=None, **kw):
        return ext.plan_or_apply("omp", self.home, kw.get("only", set()), kw.get("skip", set()),
                                 kw.get("dry_run", False), root=self.kit, which=kw.get("which", self.which),
                                 run=run or FakeRun())

    def status(self, result):
        return {e["id"]: e["status"] for e in result["externals"]}

    def test_dry_run_writes_nothing(self):
        before = self.mcp.read_bytes()
        result = self.apply(dry_run=True)
        self.assertEqual(result["status"], "DRY_RUN")
        self.assertEqual(self.mcp.read_bytes(), before)
        self.assertEqual(self.status(result)["context7"], "WILL_ADD")
        self.assertFalse((self.home / ".ai-profile-kit").exists())

    def test_install_adds_only_missing_servers_and_keeps_existing(self):
        run = FakeRun()
        result = self.apply(run=run)
        servers = json.loads(self.mcp.read_text())["mcpServers"]
        self.assertEqual(set(servers), {"keep-me", "context7"})
        self.assertEqual(servers["context7"]["args"], ["-y", "@upstash/context7-mcp@4.4.2"])
        self.assertEqual(run.calls, [["uv", "tool", "install", "headroom-ai==0.41.0"]])
        s = self.status(result)
        self.assertEqual((s["context7"], s["headroom"]), ("ADDED", "INSTALLED"))
        self.assertNotIn("playwright", s)
        self.assertEqual(s["omniroute"], "NOT_INSTALLED_BY_DESIGN")
        self.assertTrue(Path(result["install_receipt"]).is_file())

    def test_existing_server_is_not_overwritten(self):
        self.mcp.write_text(json.dumps({"mcpServers": {"context7": {"type": "stdio", "command": "mine", "args": []}}}))
        result = self.apply(only={"context7"})
        self.assertEqual(self.status(result), {"context7": "ALREADY_PRESENT"})
        self.assertEqual(json.loads(self.mcp.read_text())["mcpServers"]["context7"]["command"], "mine")

    def test_present_checks_report_without_installing(self):
        (self.home / ".omp" / "plugins").mkdir()
        (self.home / ".omp" / "plugins" / "omp-plugins.lock.json").write_text(json.dumps(
            {"plugins": {"ponytail": {"enabled": True}}}))
        result = self.apply(only={"ponytail", "context-mode"}, dry_run=True)
        s = self.status(result)
        self.assertEqual(s["ponytail"], "PRESENT")
        self.assertEqual(s["context-mode"], "MISSING_NOT_AUTO_INSTALLED")

    def test_missing_runner_is_skipped_not_failed(self):
        result = self.apply(which=lambda name: None, only={"context7", "headroom"})
        self.assertEqual({e["status"] for e in result["externals"]}, {"SKIPPED_MISSING_TOOL"})
        self.assertEqual(json.loads(self.mcp.read_text())["mcpServers"].keys(), {"keep-me"})

    def test_failed_cli_install_marks_partial(self):
        result = self.apply(run=FakeRun(code=1), only={"headroom"})
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(self.status(result)["headroom"], "FAILED")

    def test_uninstall_removes_only_added_and_keeps_edited(self):
        run = FakeRun()
        result = self.apply(run=run)
        config = json.loads(self.mcp.read_text())
        config["mcpServers"]["context7"]["args"].append("--debug")
        self.mcp.write_text(json.dumps(config))
        out = ext.uninstall(Path(result["install_receipt"]), result["install_receipt_sha256"], which=lambda n: f"/bin/{n}", run=run)
        s = {e["id"]: e["status"] for e in out["externals"]}
        self.assertEqual((s["context7"], s["headroom"]), ("KEPT_CHANGED_SINCE_INSTALL", "REMOVED"))
        servers = json.loads(self.mcp.read_text())["mcpServers"]
        self.assertEqual(set(servers), {"keep-me", "context7"})
        self.assertIn(["uv", "tool", "uninstall", "headroom-ai"], run.calls)

    def test_unpinned_server_in_manifest_is_rejected(self):
        manifest = json.loads((self.kit / "manifest.json").read_text())
        for item in manifest["externals"]:
            if item["id"] == "context7":
                item["server"]["args"] = ["-y", "@upstash/context7-mcp@latest"]
        (self.kit / "manifest.json").write_text(json.dumps(manifest))
        checksums(self.kit)
        with self.assertRaisesRegex(ext.ExternalsError, "pin"):
            self.apply(dry_run=True)

    def test_unsupported_target_is_refused(self):
        with self.assertRaises(ext.ExternalsError):
            ext.locations("codex", self.home)


class OnlyTargetsTests(unittest.TestCase):
    def test_caveman_and_styleseed_only_for_omp(self):
        names = lambda t: {s["name"] for s in profile.bundled_auto_skills(ROOT, set(), t)}
        extra = {"caveman", "caveman-commit", "caveman-review", "caveman-help", "styleseed"}
        self.assertTrue(extra <= names("omp"))
        for other in ("codex", "claude-code", "hermes"):
            self.assertTrue(extra.isdisjoint(names(other)), other)
        self.assertEqual(len(names("omp")), 11)
        self.assertEqual(len(names("codex")), 6)


if __name__ == "__main__":
    unittest.main()
