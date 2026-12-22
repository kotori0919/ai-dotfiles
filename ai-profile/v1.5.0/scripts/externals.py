#!/usr/bin/env python3
"""Install the optional MCP servers and CLI tools listed in manifest.json `externals` for one harness.

Python 3.10+, stdlib only. Separate from `profile.py install` because it edits MCP configuration and
downloads third-party packages. Nothing runs unless the user asks for it. Every change is recorded in a
receipt, and `uninstall` removes only what this script added.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

SCRIPTS = Path(__file__).resolve().parent
KIT_ROOT = SCRIPTS.parent
SUPPORTED_TARGETS = ("omp",)
KINDS = ("mcp", "cli", "present_check", "catalog_only")
PIN = re.compile(r"@\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


def _load_profile():
    spec = importlib.util.spec_from_file_location("profile_helper", SCRIPTS / "profile.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("profile_helper", module)
    spec.loader.exec_module(module)
    return module


P = _load_profile()
ExternalsError = P.ProfileError


def load_externals(root: Path = KIT_ROOT) -> list[dict]:
    P.verify_kit(root)
    items = P.read_json(root / "manifest.json").get("externals")
    if not isinstance(items, list) or not items:
        raise ExternalsError("manifest.json has no externals list.")
    seen = set()
    for item in items:
        ident = item.get("id") if isinstance(item, dict) else None
        if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", ident) or ident in seen:
            raise ExternalsError(f"Invalid or duplicate external id: {ident!r}")
        seen.add(ident)
        if item.get("kind") not in KINDS:
            raise ExternalsError(f"{ident}: unknown kind {item.get('kind')!r}")
        if item["kind"] == "mcp":
            server = item.get("server") or {}
            args = server.get("args")
            if server.get("type") != "stdio" or not isinstance(server.get("command"), str) \
                    or not isinstance(args, list) or not all(isinstance(a, str) for a in args):
                raise ExternalsError(f"{ident}: server must be a stdio command with string args.")
            if not any(PIN.search(a) for a in args):
                raise ExternalsError(f"{ident}: server args must pin an exact package version.")
        if item["kind"] == "cli":
            cmd = item.get("install")
            if not isinstance(cmd, list) or not all(isinstance(a, str) for a in cmd) \
                    or not any(re.search(r"==\d+\.\d+\.\d+", a) for a in cmd):
                raise ExternalsError(f"{ident}: install command must pin an exact version with ==.")
    return items


def locations(target: str, home: Path) -> dict:
    if target not in SUPPORTED_TARGETS:
        raise ExternalsError(f"Externals are only implemented and tested for: {', '.join(SUPPORTED_TARGETS)}.")
    home = P.canonical_path(home)
    omp = home / ".omp"
    return {"mcp_json": omp / "agent" / "mcp.json", "plugins_lock": omp / "plugins" / "omp-plugins.lock.json",
            "skills_dir": home / ".agents" / "skills", "state": home / ".ai-profile-kit" / "state"}


def read_mcp(path: Path) -> tuple[dict, bytes | None]:
    data = P.regular_bytes(path)
    if data is None:
        return {"mcpServers": {}}, None
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ExternalsError(f"Invalid MCP config JSON: {path}: {exc}") from exc
    if not isinstance(value, dict) or not isinstance(value.get("mcpServers", {}), dict):
        raise ExternalsError(f"Unexpected MCP config shape: {path}")
    value.setdefault("mcpServers", {})
    return value, data


def write_json_atomic(path: Path, value: dict, mode: int) -> bytes:
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(name, mode)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return data


def check_present(item: dict, where: dict, which) -> tuple[str, str]:
    check = item.get("check") or {}
    problems, found = [], []
    plugin = check.get("omp_plugin")
    if plugin:
        try:
            lock = json.loads(where["plugins_lock"].read_text(encoding="utf-8"))
            enabled = bool(lock.get("plugins", {}).get(plugin, {}).get("enabled"))
        except (OSError, ValueError):
            enabled = False
        (found if enabled else problems).append(f"omp plugin {plugin}")
    if check.get("mcp_server"):
        try:
            servers = read_mcp(where["mcp_json"])[0]["mcpServers"]
        except ExternalsError:
            servers = {}
        (found if check["mcp_server"] in servers else problems).append(f"mcp server {check['mcp_server']}")
    if check.get("binary"):
        (found if which(check["binary"]) else problems).append(f"binary {check['binary']}")
    if check.get("skill"):
        ok = (where["skills_dir"] / check["skill"] / "SKILL.md").is_file()
        (found if ok else problems).append(f"skill {check['skill']}")
    return ("PRESENT", ", ".join(found)) if not problems else ("MISSING_NOT_AUTO_INSTALLED", "; ".join(problems))


def plan_or_apply(target: str, home: Path, only: set[str], skip: set[str], dry_run: bool,
                  root: Path = KIT_ROOT, which=shutil.which, run=subprocess.run) -> dict:
    root = P.canonical_path(root).resolve()
    items = [i for i in load_externals(root) if (not only or i["id"] in only) and i["id"] not in skip]
    unknown = (only | skip) - {i["id"] for i in load_externals(root)}
    if unknown:
        raise ExternalsError(f"Unknown external id: {', '.join(sorted(unknown))}")
    where = locations(target, home)
    version = P.read_json(root / "manifest.json")["version"]
    config, config_before = read_mcp(where["mcp_json"])
    servers = config["mcpServers"]
    results, mcp_added = [], {}
    for item in items:
        record = {"id": item["id"], "kind": item["kind"]}
        if target not in item.get("targets", list(SUPPORTED_TARGETS)):
            record["status"] = "NOT_FOR_TARGET"
        elif item["kind"] == "catalog_only":
            record.update(status="NOT_INSTALLED_BY_DESIGN", detail=item.get("reason", ""))
        elif item["kind"] == "present_check":
            record["status"], record["detail"] = check_present(item, where, which)
        elif item["kind"] == "mcp":
            runner = item["server"]["command"]
            if item["id"] in servers:
                record["status"] = "ALREADY_PRESENT"
            elif which(runner) is None:
                record.update(status="SKIPPED_MISSING_TOOL", detail=f"{runner} not on PATH")
            else:
                record["status"] = "WILL_ADD" if dry_run else "ADDED"
                mcp_added[item["id"]] = dict(item["server"])
        elif item["kind"] == "cli":
            if which(item["detect"]) is not None:
                record["status"] = "ALREADY_PRESENT"
            elif which(item["install"][0]) is None:
                record.update(status="SKIPPED_MISSING_TOOL", detail=f"{item['install'][0]} not on PATH")
            elif dry_run:
                record["status"] = "WILL_INSTALL"
            else:
                done = run(item["install"], capture_output=True, text=True, timeout=900)
                record["status"] = "INSTALLED" if done.returncode == 0 else "FAILED"
                if done.returncode != 0:
                    record["detail"] = (done.stderr or done.stdout or "")[-400:]
        results.append(record)

    out = {"status": "DRY_RUN" if dry_run else "APPLIED", "runtime": target, "version": version,
           "mcp_config": str(where["mcp_json"]), "externals": results}
    if dry_run:
        return out
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    receipt = {"schema_version": 1, "profile_id": P.PROFILE_ID, "version": version, "kind": "externals",
               "runtime": target, "created_at_utc": stamp, "mcp_json": str(where["mcp_json"]),
               "mcp_added": {}, "mcp_backup": None, "mcp_before_sha256": None, "mcp_after_sha256": None,
               "cli": [{"id": i["id"], "uninstall": next(x for x in items if x["id"] == i["id"])["uninstall"]}
                       for i in results if i["status"] == "INSTALLED"]}
    if mcp_added:
        mode = where["mcp_json"].stat().st_mode & 0o7777 if config_before is not None else 0o600
        if config_before is not None:
            backup = where["state"] / "externals-backups" / target / f"mcp.json-{stamp}"
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(where["mcp_json"], backup)
            receipt["mcp_backup"] = str(backup)
            receipt["mcp_before_sha256"] = P.digest(config_before)
        servers.update(mcp_added)
        receipt["mcp_after_sha256"] = P.digest(write_json_atomic(where["mcp_json"], config, mode))
        receipt["mcp_added"] = mcp_added
    receipt_data = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode()
    receipt_path = where["state"] / f"{target}-externals-{stamp}.install.json"
    P.exclusive_write(receipt_path, receipt_data)
    out.update(install_receipt=str(receipt_path), install_receipt_sha256=P.digest(receipt_data),
               uninstall_command=f"python3 {shlex.quote(str(Path(__file__).resolve()))} uninstall "
                                 f"--receipt {shlex.quote(str(receipt_path))} --expect-sha256 {P.digest(receipt_data)}",
               next_session_check="Start a new OMP session. The added MCP servers must connect and list their tools; "
                                  "a missing server means the entry was not read.")
    if any(r["status"] == "FAILED" for r in results):
        out["status"] = "PARTIAL"
    return out


def uninstall(receipt_path: Path, expected_sha256: str, which=shutil.which, run=subprocess.run) -> dict:
    receipt = P.read_json(P.canonical_path(receipt_path), expected_sha256)
    if receipt.get("kind") != "externals" or receipt.get("profile_id") != P.PROFILE_ID:
        raise ExternalsError("Not an externals receipt.")
    results = []
    added = receipt.get("mcp_added") or {}
    if added:
        path = Path(receipt["mcp_json"])
        config, _ = read_mcp(path)
        mode = path.stat().st_mode & 0o7777 if path.exists() else 0o600
        for key, value in added.items():
            current = config["mcpServers"].get(key)
            if current is None:
                results.append({"id": key, "status": "ALREADY_ABSENT"})
            elif current != value:
                results.append({"id": key, "status": "KEPT_CHANGED_SINCE_INSTALL"})
            else:
                del config["mcpServers"][key]
                results.append({"id": key, "status": "REMOVED"})
        if any(r["status"] == "REMOVED" for r in results):
            write_json_atomic(path, config, mode)
    for entry in receipt.get("cli", []):
        done = run(entry["uninstall"], capture_output=True, text=True, timeout=300) \
            if which(entry["uninstall"][0]) else None
        ok = done is not None and done.returncode == 0
        results.append({"id": entry["id"], "status": "REMOVED" if ok else "REMOVE_FAILED_OR_TOOL_MISSING"})
    return {"status": "UNINSTALLED", "externals": results, "mcp_backup_kept": receipt.get("mcp_backup")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "install"):
        p = sub.add_parser(name, help="Show (plan) or apply (install) the externals for one harness.")
        p.add_argument("--target", choices=SUPPORTED_TARGETS, required=True)
        p.add_argument("--home", type=Path, default=Path.home())
        p.add_argument("--only", action="append", default=[], help="External id to include (repeatable).")
        p.add_argument("--skip", action="append", default=[], help="External id to leave out (repeatable).")
        p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("uninstall", help="Remove what one externals receipt added, where nothing changed since.")
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--expect-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "uninstall":
            result = uninstall(args.receipt, args.expect_sha256)
        else:
            result = plan_or_apply(args.target, args.home, set(args.only), set(args.skip),
                                   dry_run=args.dry_run or args.command == "plan")
    except ExternalsError as exc:
        print(json.dumps({"status": "ERROR", "detail": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 3 if result["status"] == "PARTIAL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
