#!/usr/bin/env python3
"""Render and safely manage one personal profile block. Python 3.10+, stdlib only."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

PROFILE_ID = "kotori-ai-profile"
VERSION = "1.5.0"
BEGIN = "<!-- kotori-ai-profile:begin -->"
END = "<!-- kotori-ai-profile:end -->"
# Older Engineering Profile installers left a heading or their own BEGIN/Managed-by comment markers.
LEGACY_RE = re.compile(r"(?im)^(?:#{1,3}\s+.*engineering.*profile|<!--\s*(?:BEGIN|Managed by)\s+engineering-profile\b)")
TARGETS = ("omp", "codex", "hermes", "claude-code")
KIT_ROOT = Path(__file__).resolve().parents[1]


class ProfileError(Exception):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_path(value: str | Path) -> Path:
    path = Path(value).expanduser().absolute()
    if any(c in str(path) for c in ("\n", "\r", "`")):
        raise ProfileError("Paths containing newlines or backticks are unsupported.")
    return path


def regular_bytes(path: Path) -> bytes | None:
    if path.is_symlink():
        raise ProfileError(f"Refusing a symlink: {path}. Select its intended real file explicitly.")
    if not path.exists():
        return None
    if not path.is_file():
        raise ProfileError(f"Expected a regular file: {path}")
    return path.read_bytes()


def read_json(path: Path, expected_sha256: str | None = None) -> dict:
    data = regular_bytes(path)
    if data is None:
        raise ProfileError(f"Missing file: {path}")
    if expected_sha256 is not None and (not re.fullmatch(r"[0-9a-f]{64}", expected_sha256)
                                       or digest(data) != expected_sha256):
        raise ProfileError(f"The reviewed file hash does not match: {path}. Review the current file again.")
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProfileError(f"Invalid UTF-8 JSON: {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ProfileError(f"Expected a JSON object: {path}")
    return value


def validate_record(record: dict, kind: str) -> None:
    if (type(record.get("schema_version")) is not int or record.get("schema_version") != 1 or record.get("profile_id") != PROFILE_ID
            or record.get("version") != VERSION):
        raise ProfileError(f"Unknown {kind} schema, profile, or version.")
    if type(record.get("before_exists")) is not bool:
        raise ProfileError(f"Invalid {kind}: before_exists must be a boolean.")
    for field in ("instruction_file", "package_root"):
        if not isinstance(record.get(field), str) or not Path(record[field]).is_absolute():
            raise ProfileError(f"Invalid {kind}: {field} must be an absolute path.")
    before_sha = record.get("before_sha256")
    if record["before_exists"]:
        if not isinstance(before_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", before_sha):
            raise ProfileError(f"Invalid {kind}: existing source needs its before hash.")
    elif before_sha is not None:
        raise ProfileError(f"Invalid {kind}: missing source cannot have a before hash.")
    if not isinstance(record.get("after_sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", record["after_sha256"]):
        raise ProfileError(f"Invalid {kind}: missing or malformed after hash.")
    if kind == "plan":
        if record.get("runtime") not in TARGETS or not isinstance(record.get("after_text"), str):
            raise ProfileError("Invalid plan: unsupported runtime or non-text output.")
        if not isinstance(record.get("checksum_inventory_sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", record["checksum_inventory_sha256"]):
            raise ProfileError("Invalid plan: missing package inventory hash.")
    else:
        mode = record.get("original_mode")
        if type(mode) is not int or not 0 <= mode <= 0o7777:
            raise ProfileError("Invalid receipt: bad original file mode.")
        backup = record.get("backup_file")
        if record["before_exists"]:
            if not isinstance(backup, str) or not Path(backup).is_absolute():
                raise ProfileError("Invalid receipt: existing source requires a backup.")
            target_path, backup_path = Path(record["instruction_file"]), Path(backup)
            if (backup_path.parent != target_path.parent
                    or not backup_path.name.startswith(f".{target_path.name}.profile-backup-")
                    or not backup_path.name.endswith(".bak")):
                raise ProfileError("Invalid receipt: backup is not the expected adjacent backup file.")
        elif backup is not None:
            raise ProfileError("Invalid receipt: missing source cannot have a backup.")


def verify_kit(root: Path = KIT_ROOT) -> dict:
    root = canonical_path(root)
    manifest = read_json(root / "manifest.json")
    if manifest.get("profile_id") != PROFILE_ID or manifest.get("version") != VERSION:
        raise ProfileError("The manifest does not match this helper's profile/version.")
    checksum_path = root / "CONTENTS.sha256"
    contents = regular_bytes(checksum_path)
    if contents is None:
        raise ProfileError("Missing CONTENTS.sha256; use the complete released package.")
    expected: dict[str, str] = {}
    for line in contents.decode("utf-8").splitlines():
        if not line:
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not match:
            raise ProfileError("Malformed checksum entry.")
        sha, relative = match.groups()
        rel = Path(relative)
        if rel.is_absolute() or ".." in rel.parts or relative in expected:
            raise ProfileError("Unsafe or duplicated checksum path.")
        source = root / rel
        if source.resolve() != source.absolute():
            raise ProfileError(f"Symlinks are not allowed in the package: {relative}")
        data = regular_bytes(source)
        if data is None or digest(data) != sha:
            raise ProfileError(f"Package integrity check failed: {relative}")
        expected[relative] = sha
    required = {"CORE.md", "INSTALL.md", "install.py", "THIRD_PARTY_NOTICES.md", "manifest.json",
                "scripts/profile.py", "scripts/externals.py"}
    required.update(f"adapters/{name}.md" for name in TARGETS)
    required.update(f"modules/{name}.md" for name in
                    ("engineering", "research", "creative", "learning", "planning"))
    bundled = manifest.get("bundled_skills", [])
    if not isinstance(bundled, list) or any(
            not isinstance(item, dict) or not isinstance(item.get("path"), str)
            for item in bundled):
        raise ProfileError("Malformed bundled_skills inventory.")
    required.update(item["path"] for item in bundled)
    if not required.issubset(expected):
        raise ProfileError("The checksum inventory is missing required package files.")
    for item in bundled:
        if item.get("sha256") != expected[item["path"]]:
            raise ProfileError("Bundled skill metadata does not match the checksum inventory.")
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.name not in ("CONTENTS.sha256", ".DS_Store")
        and "__pycache__" not in p.parts
    }
    unexpected = sorted(actual - set(expected))
    if unexpected:
        raise ProfileError("Unlisted package files: " + ", ".join(unexpected)
                           + ". Store plans and generated output outside the package.")
    core = (root / "CORE.md").read_text(encoding="utf-8")
    if f"# Kotori AI Profile {VERSION}" not in core or "{{PROFILE_ROOT}}" not in core:
        raise ProfileError("CORE.md has an unexpected version or missing reference marker.")
    return {"profile_id": PROFILE_ID, "version": VERSION, "files_verified": len(expected),
            "checksum_inventory_sha256": digest(contents),
            "core_utf8_bytes": len(core.encode("utf-8")),
            "scope": "package_integrity_only", "native_activation": "not_checked"}


def render(target: str, root: Path = KIT_ROOT) -> str:
    if target not in TARGETS:
        raise ProfileError(f"Unsupported target: {target}")
    verify_kit(root)
    root = canonical_path(root).resolve()
    core = (root / "CORE.md").read_text(encoding="utf-8")
    core = core.replace("{{PROFILE_ROOT}}", root.as_posix()).rstrip()
    return (f"{BEGIN}\n<!-- source: {PROFILE_ID} {VERSION}; runtime: {target}; "
            "generated from CORE.md; edit the canonical source, then re-render -->\n"
            f"{core}\n{END}\n")


def merge_text(before: str, block: str) -> str:
    starts = list(re.finditer(r"(?m)^" + re.escape(BEGIN) + r"\r?$", before))
    ends = list(re.finditer(r"(?m)^" + re.escape(END) + r"\r?$", before))
    eol = "\r\n" if "\r\n" in before and "\n" not in before.replace("\r\n", "") else "\n"
    block = block.replace("\r\n", "\n").replace("\n", eol)
    if not starts and not ends:
        if LEGACY_RE.search(before):
            raise NeedsDecision("A legacy Engineering Profile may already be embedded. "
                               "Review and migrate that content before adding another core.")
        separator = "" if not before or before.endswith(eol + eol) else eol if before.endswith(eol) else eol + eol
        return before + separator + block
    if len(starts) != 1 or len(ends) != 1 or starts[0].start() >= ends[0].start():
        raise ProfileError("Duplicate or malformed profile markers; resolve the exact blocks first.")
    end = ends[0].end()
    if before[end:end + 1] == "\n":
        end += 1
    return before[:starts[0].start()] + block + before[end:]


def text_bytes(data: bytes | None, path: Path) -> str:
    try:
        return "" if data is None else data.decode("utf-8")
    except UnicodeError as exc:
        raise ProfileError(f"Instruction file must be UTF-8: {path}") from exc


def validate_destination(path: Path, root: Path) -> None:
    if path.suffix.lower() != ".md":
        raise ProfileError("Only an explicitly selected Markdown instruction file is supported.")
    root_real = root.resolve()
    if path.resolve().is_relative_to(root_real):
        raise ProfileError("The target instruction file must be outside the package.")
    for item in (path, *path.parents):
        if item.is_symlink():
            raise ProfileError(f"A destination path component is a symlink: {item}. "
                               "Use the intended canonical path explicitly.")


def build_plan(target: str, file: Path, root: Path = KIT_ROOT) -> dict:
    file = canonical_path(file)
    root = canonical_path(root).resolve()
    validate_destination(file, root)
    checked = verify_kit(root)
    before = regular_bytes(file)
    after = merge_text(text_bytes(before, file), render(target, root)).encode("utf-8")
    return {
        "schema_version": 1, "profile_id": PROFILE_ID, "version": VERSION,
        "runtime": target, "package_root": str(root), "instruction_file": str(file),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "checksum_inventory_sha256": checked["checksum_inventory_sha256"],
        "before_exists": before is not None,
        "before_sha256": digest(before) if before is not None else None,
        "after_sha256": digest(after), "after_text": after.decode("utf-8"),
        "status": "NO_CHANGE" if before == after else "REVIEW_REQUIRED",
        "native_activation": "not_checked",
        "review": "Review the complete diff and this runtime's adapter. "
                  "Ensure exactly one core is active before invoking apply."
    }


def exclusive_write(path: Path, data: bytes, mode: int = 0o600) -> None:
    path = canonical_path(path)
    if path.exists() or path.is_symlink():
        existing = regular_bytes(path)
        if existing == data:
            return
        raise ProfileError(f"Refusing to overwrite an existing output: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def atomic_write(path: Path, data: bytes, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.profile-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def apply_plan(plan_path: Path, expected_sha256: str) -> dict:
    plan_path = canonical_path(plan_path)
    plan = read_json(plan_path, expected_sha256)
    validate_record(plan, "plan")
    file = canonical_path(plan["instruction_file"])
    root = canonical_path(plan["package_root"])
    validate_destination(file, root)
    checked = verify_kit(root)
    if checked["checksum_inventory_sha256"] != plan["checksum_inventory_sha256"]:
        raise ProfileError("Package changed since planning; generate and review a new plan.")
    current = regular_bytes(file)
    current_sha = digest(current) if current is not None else None
    after = plan["after_text"].encode("utf-8")
    if digest(after) != plan["after_sha256"]:
        raise ProfileError("The plan's output was modified or corrupted.")
    if current == after:
        if merge_text(text_bytes(current, file), render(plan["runtime"], root)).encode("utf-8") != after:
            raise ProfileError("Existing text does not match this package's rendered profile.")
        return {"status": "NO_CHANGE", "instruction_file": str(file), "native_activation": "not_checked"}
    if (current is not None) != plan["before_exists"] or current_sha != plan["before_sha256"]:
        raise ProfileError("Instruction file changed since planning; no write performed. Replan and review.")
    expected = merge_text(text_bytes(current, file), render(plan["runtime"], root)).encode("utf-8")
    if expected != after:
        raise ProfileError("Plan contents are not the expected managed-block change.")
    receipt_path = plan_path.with_suffix(plan_path.suffix + ".receipt.json")
    if receipt_path.exists() or receipt_path.is_symlink():
        raise ProfileError("This plan already has a receipt; use a new plan file for a new application.")
    mode = stat.S_IMODE(file.stat().st_mode) if current is not None else 0o600
    backup = None
    if current is not None:
        fd, name = tempfile.mkstemp(prefix=f".{file.name}.profile-backup-", suffix=".bak", dir=file.parent)
        backup = Path(name)
        with os.fdopen(fd, "wb") as stream:
            stream.write(current)
            stream.flush()
            os.fsync(stream.fileno())
    receipt = {"schema_version": 1, "profile_id": PROFILE_ID, "version": VERSION,
               "package_root": str(root),
               "instruction_file": str(file), "before_exists": current is not None,
               "before_sha256": current_sha, "after_sha256": digest(after),
               "backup_file": str(backup) if backup else None, "original_mode": mode,
               "native_activation": "not_checked"}
    # Persist recovery information before touching the instruction file.
    receipt_data = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode()
    exclusive_write(receipt_path, receipt_data)
    # Detect cooperative concurrent edits immediately before replacement.
    if regular_bytes(file) != current:
        raise ProfileError("Instruction file changed during apply; preserved backup/receipt, no overwrite.")
    atomic_write(file, after, mode)
    return {"status": "APPLIED_FILE_ONLY", "instruction_file": str(file),
            "receipt": str(receipt_path), "backup_file": str(backup) if backup else None,
            "receipt_sha256": digest(receipt_data),
            "restore_command": f"python3 scripts/profile.py restore --receipt {shlex.quote(str(receipt_path))} --expect-sha256 {digest(receipt_data)}",
            "native_activation": "not_checked"}


def restore(receipt_path: Path, expected_sha256: str) -> dict:
    receipt = read_json(canonical_path(receipt_path), expected_sha256)
    validate_record(receipt, "receipt")
    file = canonical_path(receipt["instruction_file"])
    validate_destination(file, canonical_path(receipt["package_root"]))
    current = regular_bytes(file)
    sha = digest(current) if current is not None else None
    if (current is not None) == receipt["before_exists"] and sha == receipt["before_sha256"]:
        return {"status": "ALREADY_RESTORED", "instruction_file": str(file)}
    if sha != receipt["after_sha256"]:
        raise ProfileError("Instruction file was edited after apply; refusing to overwrite later changes.")
    if receipt["before_exists"]:
        backup = regular_bytes(canonical_path(receipt["backup_file"]))
        if backup is None or digest(backup) != receipt["before_sha256"]:
            raise ProfileError("Recovery backup is missing or changed.")
        atomic_write(file, backup, receipt["original_mode"])
    else:
        file.unlink()
    return {"status": "RESTORED", "instruction_file": str(file), "backup_retained": True}


def inspect(target: str, home: Path, cwd: Path, use_environment: bool = True) -> dict:
    home, cwd = canonical_path(home), canonical_path(cwd)
    config = {
        "omp": home / ".omp" / "agent",
        "codex": Path(os.environ["CODEX_HOME"]) if use_environment and os.environ.get("CODEX_HOME") else home / ".codex",
        "hermes": Path(os.environ["HERMES_HOME"]) if use_environment and os.environ.get("HERMES_HOME") else home / ".hermes",
        "claude-code": Path(os.environ["CLAUDE_CONFIG_DIR"]) if use_environment and os.environ.get("CLAUDE_CONFIG_DIR") else home / ".claude",
    }[target]
    names = {"omp": ["AGENTS.md", "SYSTEM.md", "APPEND_SYSTEM.md"],
             "codex": ["AGENTS.override.md", "AGENTS.md"],
             "hermes": ["SOUL.md", "memories/USER.md", "memories/MEMORY.md"],
             "claude-code": ["CLAUDE.md"]}[target]
    candidates = [config / name for name in names]
    directory = cwd
    while True:
        candidates.extend(directory / name for name in
                          ("AGENTS.override.md", "AGENTS.md", ".omp/AGENTS.md",
                           "CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"))
        if (directory / ".git").exists() or directory == home or directory == directory.parent:
            break
        directory = directory.parent
    found = []
    for path in dict.fromkeys(candidates):
        if not path.exists() and not path.is_symlink():
            continue
        if path.is_symlink():
            found.append({"path": str(path), "kind": "symlink", "contents_not_read": True})
            continue
        if not path.is_file():
            continue
        data = path.read_bytes()
        text = data.decode("utf-8", errors="replace")
        found.append({"path": str(path), "bytes": len(data), "sha256": digest(data),
                      "managed_core_blocks": len(re.findall(r"(?m)^" + re.escape(BEGIN) + r"\r?$", text)),
                      "legacy_profile_blocks": len(LEGACY_RE.findall(text))})
    binary = "claude" if target == "claude-code" else target
    return {"status": "DISCOVERY_ONLY", "runtime": target, "binary_on_path": shutil.which(binary),
            "candidate_files": found, "native_activation": "not_checked",
            "note": "This is a bounded file inventory, not a native loader simulation. "
                    "Read the adapter, inspect active profiles/launch flags, and choose one target file explicitly."}


# ---------------------------------------------------------------------------
# install / uninstall: one-command global application for a harness.
# Scope authorized by a user's request to apply this package (see INSTALL.md):
# stable package copy, one managed core block in the harness's global
# instruction file, bundled skills in the harness's skills directory with
# backups outside the loading path. Nothing else is changed.
# ---------------------------------------------------------------------------

DETECTION_SIGNALS = {
    "claude-code": ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"),
    "codex": ("CODEX_SANDBOX", "CODEX_THREAD_ID", "CODEX_MANAGED_BY_NPM", "CODEX_CI"),
    "hermes": ("HERMES_SESSION", "HERMES_AGENT"),
    "omp": ("OMP_SESSION", "OMP_PROFILE", "PI_CODING_AGENT", "OMPCODE", "PI_SESSION_ID"),
}

NEXT_SESSION_CHECK = {
    "claude-code": "Start a new Claude Code session and run /context: Memory files must list the global CLAUDE.md "
                   "and the core version line must appear once. Ask the session to list its available skills; "
                   "design-concept and hardware-verification-plan should be there.",
    "codex": "Start a new Codex session. If `codex debug prompt-input --help` exists, run it from a normal project "
             "and filter the AGENTS instructions for the version line; otherwise ask the new session which global "
             "instruction file and profile version it loaded. Check that design-concept appears among skills.",
    "omp": "Start a new OMP session and open /extensions (view only): the global AGENTS.md must be an active "
           "context file, and design-concept must be listed under skills from the agents provider.",
    "hermes": "Start a new Hermes session (not only a gateway restart) and confirm the banner profile matches the "
              "configured home; ask the session which SOUL.md and profile version it loaded and whether "
              "design-concept is in its skills index.",
}


class NeedsDecision(ProfileError):
    pass


def detect_target(env: dict) -> str:
    hits = [target for target, keys in DETECTION_SIGNALS.items()
            if any(env.get(key) for key in keys)
            or (target == "codex" and any(k.startswith("CODEX_") and k != "CODEX_HOME" for k in env))]
    if len(hits) == 1:
        return hits[0]
    found = ", ".join(hits) if hits else "none"
    raise NeedsDecision(f"Cannot identify the running harness from the environment (signals: {found}). "
                        "Pass --target omp|codex|hermes|claude-code for the harness you are running in.")


def nonempty_dirs(path: Path) -> list[str]:
    if not path.is_dir():
        return []
    return sorted(p.name for p in path.iterdir() if p.is_dir() and not p.name.startswith("."))


def resolve_locations(target: str, home: Path, env: dict, config_dir: Path | None,
                      skills_dir: Path | None, file_name: str | None = None) -> dict:
    home = canonical_path(home)
    notes: list[str] = []
    if target == "claude-code":
        config = config_dir or (Path(env["CLAUDE_CONFIG_DIR"]) if env.get("CLAUDE_CONFIG_DIR") else home / ".claude")
        instruction = config / "CLAUDE.md"
        skills = skills_dir or config / "skills"
    elif target == "codex":
        config = config_dir or (Path(env["CODEX_HOME"]) if env.get("CODEX_HOME") else home / ".codex")
        instruction = config / "AGENTS.md"
        override = config / "AGENTS.override.md"
        if file_name is None and override.is_file() and override.read_text(encoding="utf-8", errors="replace").strip():
            if re.search(r"(?m)^" + re.escape(BEGIN) + r"\r?$", override.read_text(encoding="utf-8", errors="replace")):
                instruction = override
                notes.append("Global AGENTS.override.md already holds the managed block; updating it there.")
            else:
                raise NeedsDecision(f"{override} is non-empty and takes precedence over AGENTS.md, so a core in "
                                    "AGENTS.md would not load. Decide whether the core goes into the override "
                                    "(pass --config-dir and --file-name AGENTS.override.md) or the override is retired.")
        skills = skills_dir or home / ".agents" / "skills"
        notes.append("Codex and OMP both read user skills from ~/.agents/skills.")
    elif target == "omp":
        if config_dir is None:
            profiles = nonempty_dirs(home / ".omp" / "profiles")
            if profiles:
                raise NeedsDecision("Named OMP profiles exist (" + ", ".join(profiles) + "). Run `omp config path` "
                                    "with the launcher you use and pass the reported agent directory as --config-dir.")
        config = config_dir or home / ".omp" / "agent"
        instruction = config / "AGENTS.md"
        skills = skills_dir or home / ".agents" / "skills"
        notes.append("OMP reads user skills through its agents provider from ~/.agents/skills (shared with Codex).")
    elif target == "hermes":
        if config_dir is None and not env.get("HERMES_HOME"):
            profiles = nonempty_dirs(home / ".hermes" / "profiles")
            if profiles:
                raise NeedsDecision("Named Hermes profiles exist (" + ", ".join(profiles) + ") and HERMES_HOME is "
                                    "unset. Run `hermes profile` and pass the active profile path as --config-dir.")
        config = config_dir or (Path(env["HERMES_HOME"]) if env.get("HERMES_HOME") else home / ".hermes")
        instruction = config / "SOUL.md"
        skills = skills_dir or config / "skills"
        notes.append("Hermes per-profile skills under HERMES_HOME/skills is inferred from its docs; confirm in a new session.")
    else:
        raise ProfileError(f"Unsupported target: {target}")
    return {"config_dir": canonical_path(config), "instruction_file": canonical_path(instruction),
            "skills_dir": canonical_path(skills), "notes": notes}


def tree_digest(path: Path) -> str:
    h = hashlib.sha256()
    for item in sorted(p for p in path.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        h.update(item.relative_to(path).as_posix().encode() + b"\0" + digest(item.read_bytes()).encode() + b"\n")
    return h.hexdigest()


def restore_exec_bits(tree: Path) -> None:
    """Archives and some copies drop execute bits; restore them for files that start with a shebang."""
    for item in tree.rglob("*"):
        if item.is_file() and not item.is_symlink():
            with item.open("rb") as stream:
                if stream.read(2) == b"#!":
                    item.chmod(stat.S_IMODE(item.stat().st_mode) | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def stage_skill(item: dict, root: Path, staging: Path, target: str | None = None) -> Path:
    """Materialize one bundled skill into staging/<name> after path and type checks."""
    name = item.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        raise ProfileError(f"Invalid bundled skill name: {name!r}")
    source = root / item["path"]
    out = staging / name
    if item.get("kind") == "directory":
        variant = (item.get("variants") or {}).get(target or "")
        src_root = root / (variant or item["root"])
        if src_root.is_symlink() or not (src_root / "SKILL.md").is_file():
            raise ProfileError(f"Bundled skill directory is invalid: {src_root}")
        if any(p.is_symlink() for p in src_root.rglob("*")):
            raise ProfileError(f"Symlinks are not allowed in bundled skill {name}")
        shutil.copytree(src_root, out, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        restore_exec_bits(out)
    else:
        total = 0
        with zipfile.ZipFile(source) as archive:
            for info in archive.infolist():
                rel = Path(info.filename)
                mode = info.external_attr >> 16
                if (rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] != name
                        or stat.S_ISLNK(mode)):
                    raise ProfileError(f"Unsafe entry in {item['path']}: {info.filename}")
                total += info.file_size
                if total > 64 * 1024 * 1024:
                    raise ProfileError(f"{item['path']} expands beyond 64 MiB")
            archive.extractall(staging)
        restore_exec_bits(out)
        if not (out / "SKILL.md").is_file():
            raise ProfileError(f"{item['path']} has no {name}/SKILL.md")
    return out


def bundled_auto_skills(root: Path, skip: set[str], target: str | None = None) -> list[dict]:
    """Auto-install skills for a harness. `only_targets` limits a skill to the harnesses it was verified on."""
    manifest = read_json(root / "manifest.json")
    return [item for item in manifest.get("bundled_skills", [])
            if item.get("auto_install") and item.get("name") not in skip
            and (not item.get("only_targets") or target in item["only_targets"])]


def copy_package(source: Path, dest: Path) -> str:
    source, dest = source.resolve(), canonical_path(dest)
    if dest.is_symlink():
        raise ProfileError(f"Refusing a symlinked package location: {dest}")
    if dest.exists():
        if dest.resolve() == source:
            return "IN_PLACE"
        if regular_bytes(dest / "CONTENTS.sha256") != regular_bytes(source / "CONTENTS.sha256"):
            raise NeedsDecision(f"{dest} already holds a different {VERSION} package. Move it aside or pass "
                                "--install-root to choose another stable location.")
        verify_kit(dest)
        return "REUSED"
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=f".{dest.name}.copy-", dir=dest.parent))
    try:
        shutil.copytree(source, temporary / "pkg", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        verify_kit(temporary / "pkg")
        os.replace(temporary / "pkg", dest)
    finally:
        shutil.rmtree(temporary, ignore_errors=True)
    return "COPIED"


def install(target: str, home: Path, env: dict, install_root: Path | None = None,
            config_dir: Path | None = None, skills_dir: Path | None = None, file_name: str | None = None,
            skip_skills: tuple[str, ...] = (), dry_run: bool = False, cwd: Path | None = None,
            root: Path = KIT_ROOT) -> dict:
    root = canonical_path(root).resolve()
    verify_kit(root)
    home = canonical_path(home)
    target = detect_target(env) if target == "auto" else target
    if target not in TARGETS:
        raise ProfileError(f"Unsupported target: {target}")
    where = resolve_locations(target, home, env, canonical_path(config_dir) if config_dir else None,
                              canonical_path(skills_dir) if skills_dir else None, file_name)
    instruction = where["instruction_file"]
    if file_name:
        if Path(file_name).name != file_name or not file_name.endswith(".md"):
            raise ProfileError("--file-name must be a bare Markdown file name.")
        instruction = where["config_dir"] / file_name
    base = canonical_path(install_root) if install_root else home / ".ai-profile-kit"
    package_dest = base / VERSION
    state = base / "state"
    skills = bundled_auto_skills(root, set(skip_skills), target)

    # Preflight everything before the first write.
    validate_destination(instruction, root)
    before = regular_bytes(instruction)
    block = render(target, root).replace(root.as_posix(), package_dest.as_posix())
    preview = merge_text(text_bytes(before, instruction), block)
    skill_dir = where["skills_dir"]
    for item in (skill_dir, *skill_dir.parents):
        if item.is_symlink():
            raise NeedsDecision(f"Skills path component is a symlink: {item}. Pass --skills-dir explicitly.")
    others = [f for f in inspect(target, home, cwd or Path.cwd(), use_environment=False)["candidate_files"]
              if (f.get("managed_core_blocks") or f.get("legacy_profile_blocks")) and Path(f["path"]) != instruction]

    if dry_run:
        return {"status": "DRY_RUN", "runtime": target, "package_location": str(package_dest),
                "instruction_file": str(instruction),
                "instruction_change": "NO_CHANGE_EXPECTED" if before is not None and preview.encode() == before
                else "WILL_WRITE_MANAGED_BLOCK",
                "skills_dir": str(skill_dir), "skills": [s["name"] for s in skills],
                "other_files_with_core_blocks": others, "notes": where["notes"], "native_activation": "not_checked"}

    copied = copy_package(root, package_dest)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    plan = build_plan(target, instruction, package_dest)
    plan_data = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode()
    plan_path = state / f"{target}-{stamp}.plan.json"
    exclusive_write(plan_path, plan_data)
    applied = apply_plan(plan_path, digest(plan_data))

    skill_results = []
    skill_dir.mkdir(parents=True, exist_ok=True)
    for item in skills:
        record = {"name": item["name"], "skills_dir": str(skill_dir), "status": None, "backup": None}
        staging = Path(tempfile.mkdtemp(prefix=".profile-staging-", dir=skill_dir))
        try:
            staged = stage_skill(item, package_dest, staging, target)
            record["installed_tree_sha256"] = tree_digest(staged)
            existing = skill_dir / item["name"]
            if existing.is_symlink() or (existing.exists() and not existing.is_dir()):
                record["status"] = "NEEDS_DECISION"
                record["detail"] = f"{existing} is a symlink or file; left unchanged."
            elif existing.is_dir() and tree_digest(existing) == record["installed_tree_sha256"]:
                record["status"] = "UNCHANGED"
            else:
                if existing.is_dir():
                    backup = state / "skill-backups" / target / f"{item['name']}-{stamp}"
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(existing), str(backup))
                    record["backup"] = str(backup)
                os.replace(staged, existing)
                record["status"] = "INSTALLED"
        except (ProfileError, OSError, zipfile.BadZipFile) as exc:
            record["status"] = "FAILED"
            record["detail"] = str(exc)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        skill_results.append(record)

    receipt = {"schema_version": 1, "profile_id": PROFILE_ID, "version": VERSION, "kind": "install",
               "runtime": target, "package_location": str(package_dest), "package_copy": copied,
               "instruction": applied, "skills": skill_results, "created_at_utc": stamp}
    receipt_data = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode()
    receipt_path = state / f"{target}-{stamp}.install.json"
    exclusive_write(receipt_path, receipt_data)
    failed = [s for s in skill_results if s["status"] in ("FAILED", "NEEDS_DECISION")]
    return {"status": "INSTALLED_FILE_ONLY" if not failed else "PARTIAL",
            "runtime": target, "package_location": str(package_dest), "package_copy": copied,
            "instruction_file": str(instruction), "instruction_status": applied["status"],
            "skills": [{k: s.get(k) for k in ("name", "status", "backup", "detail") if s.get(k)} for s in skill_results],
            "other_files_with_core_blocks": others, "notes": where["notes"],
            "install_receipt": str(receipt_path), "install_receipt_sha256": digest(receipt_data),
            "uninstall_command": f"python3 {shlex.quote(str(package_dest / 'scripts' / 'profile.py'))} uninstall "
                                 f"--receipt {shlex.quote(str(receipt_path))} --expect-sha256 {digest(receipt_data)}",
            "next_session_check": NEXT_SESSION_CHECK[target],
            "native_activation": "not_checked"}


HARNESS_BINARIES = {"claude-code": "claude", "codex": "codex", "omp": "omp", "hermes": "hermes"}


def present_targets(home: Path, env: dict, which=shutil.which) -> dict[str, str]:
    """Harnesses that look installed: a config directory exists or the CLI is on PATH."""
    home = canonical_path(home)
    dirs = {"claude-code": Path(env["CLAUDE_CONFIG_DIR"]) if env.get("CLAUDE_CONFIG_DIR") else home / ".claude",
            "codex": Path(env["CODEX_HOME"]) if env.get("CODEX_HOME") else home / ".codex",
            "omp": home / ".omp",
            "hermes": Path(env["HERMES_HOME"]) if env.get("HERMES_HOME") else home / ".hermes"}
    found = {}
    for target in TARGETS:
        if dirs[target].is_dir():
            found[target] = f"config directory {dirs[target]}"
        elif which(HARNESS_BINARIES[target]):
            found[target] = f"{HARNESS_BINARIES[target]} on PATH"
    return found


def install_all(home: Path, env: dict, install_root: Path | None = None, skip_skills: tuple[str, ...] = (),
                dry_run: bool = False, cwd: Path | None = None, root: Path = KIT_ROOT, which=shutil.which) -> dict:
    """Run install for every detected harness; a decision needed in one does not block the others."""
    detected = present_targets(home, env, which)
    results: dict[str, dict] = {}
    for target in TARGETS:
        if target not in detected:
            results[target] = {"status": "NOT_DETECTED"}
            continue
        try:
            results[target] = install(target, home, env, install_root, skip_skills=skip_skills,
                                      dry_run=dry_run, cwd=cwd, root=root)
            results[target]["detected_by"] = detected[target]
        except NeedsDecision as exc:
            results[target] = {"status": "NEEDS_DECISION", "detail": str(exc), "changed": "nothing"}
        except ProfileError as exc:
            results[target] = {"status": "ERROR", "detail": str(exc)}
    done = [r["status"] for t, r in results.items() if t in detected]
    if not detected:
        overall = "NOTHING_DETECTED"
    elif all(s in ("INSTALLED_FILE_ONLY", "DRY_RUN") for s in done):
        overall = "DRY_RUN" if dry_run else "INSTALLED_FILE_ONLY"
    else:
        overall = "PARTIAL"
    return {"status": overall, "harnesses": results,
            "note": "New sessions pick up the change. A harness with NEEDS_DECISION was not changed; rerun "
                    "`install --target <harness>` with the option its detail names.",
            "native_activation": "not_checked"}


def uninstall(receipt_path: Path, expected_sha256: str) -> dict:
    receipt = read_json(canonical_path(receipt_path), expected_sha256)
    if receipt.get("kind") != "install" or receipt.get("profile_id") != PROFILE_ID or receipt.get("version") != VERSION:
        raise ProfileError("Not an install receipt for this helper version.")
    results = []
    for record in reversed(receipt.get("skills", [])):
        if record.get("status") != "INSTALLED":
            continue
        installed = Path(record["skills_dir"]) / record["name"]
        if not installed.is_dir() or installed.is_symlink() or tree_digest(installed) != record["installed_tree_sha256"]:
            results.append({"name": record["name"], "status": "KEPT_CHANGED_SINCE_INSTALL"})
            continue
        shutil.rmtree(installed)
        if record.get("backup") and Path(record["backup"]).is_dir():
            shutil.move(record["backup"], str(installed))
            results.append({"name": record["name"], "status": "PREVIOUS_RESTORED"})
        else:
            results.append({"name": record["name"], "status": "REMOVED"})
    instruction = receipt.get("instruction", {})
    if instruction.get("status") == "APPLIED_FILE_ONLY":
        file_result = restore(Path(instruction["receipt"]), instruction["receipt_sha256"])
    else:
        file_result = {"status": "NOTHING_TO_RESTORE"}
    return {"status": "UNINSTALLED", "instruction": file_result, "skills": results,
            "package_location_kept": receipt.get("package_location")}


def emit(value: dict) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="Check package checksums; does not prove runtime behavior.")
    p = sub.add_parser("inspect", help="Read known instruction candidates without writing configuration.")
    p.add_argument("--target", choices=TARGETS, required=True)
    p.add_argument("--home", type=Path)
    p.add_argument("--cwd", type=Path, default=Path.cwd())
    p = sub.add_parser("render", help="Render the core once with absolute on-demand module paths.")
    p.add_argument("--target", choices=TARGETS, required=True)
    p.add_argument("--out", type=Path)
    p = sub.add_parser("plan", help="Write a reviewable plan and print its diff; do not edit target configuration.")
    p.add_argument("--target", choices=TARGETS, required=True)
    p.add_argument("--file", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("apply", help="Apply one reviewed plan with stale-state guards and a recovery receipt.")
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--expect-sha256", required=True, help="Exact plan SHA-256 printed at review time.")
    p = sub.add_parser("install", help="Apply globally for one harness: stable package copy, managed core block, bundled skills.")
    p.add_argument("--target", choices=(*TARGETS, "auto", "all"), required=True)
    p.add_argument("--home", type=Path, help="Home directory to treat as ~ (default: the real home).")
    p.add_argument("--install-root", type=Path, help="Stable package location parent (default: ~/.ai-profile-kit).")
    p.add_argument("--config-dir", type=Path, help="Harness config directory reported by the harness itself.")
    p.add_argument("--file-name", help="Instruction file name inside --config-dir, e.g. AGENTS.override.md.")
    p.add_argument("--skills-dir", type=Path, help="Override the harness user-skills directory.")
    p.add_argument("--skip-skill", action="append", default=[], help="Bundled skill name not to install.")
    p.add_argument("--dry-run", action="store_true", help="Report what would change; write nothing.")
    p = sub.add_parser("uninstall", help="Undo one install receipt where nothing changed since.")
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--expect-sha256", required=True)
    p = sub.add_parser("restore", help="Restore only if the target has no subsequent edits.")
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--expect-sha256", required=True, help="Exact receipt SHA-256 printed by apply.")
    args = parser.parse_args(argv)
    try:
        if args.command == "verify":
            emit(verify_kit())
        elif args.command == "inspect":
            emit(inspect(args.target, args.home or Path.home(), args.cwd, args.home is None))
        elif args.command == "render":
            result = render(args.target)
            if args.out:
                if canonical_path(args.out).resolve().is_relative_to(KIT_ROOT):
                    raise ProfileError("Store rendered output outside the package.")
                exclusive_write(canonical_path(args.out), result.encode("utf-8"))
                emit({"status": "RENDERED", "file": str(canonical_path(args.out)), "native_activation": "not_checked"})
            else:
                print(result, end="")
        elif args.command == "plan":
            file = canonical_path(args.file)
            output = canonical_path(args.out)
            if output.resolve() == file.resolve() or (output.exists() and file.exists() and os.path.samefile(output, file)):
                raise ProfileError("The plan output and instruction target must be different files.")
            if output.resolve().is_relative_to(KIT_ROOT):
                raise ProfileError("Store plans outside the package.")
            plan = build_plan(args.target, file)
            plan_data = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode()
            exclusive_write(output, plan_data)
            before = text_bytes(regular_bytes(file), file)
            print("".join(difflib.unified_diff(before.splitlines(keepends=True),
                  plan["after_text"].splitlines(keepends=True), fromfile=str(file),
                  tofile=str(file) + " (proposed)")), end="")
            print(f"\nPlan: {output}\nStatus: {plan['status']}\nPlan SHA-256: {digest(plan_data)}\nTarget configuration was not changed.")
            print(f"After review: python3 scripts/profile.py apply --plan {shlex.quote(str(output))} --expect-sha256 {digest(plan_data)}")
        elif args.command == "apply":
            emit(apply_plan(args.plan, args.expect_sha256))
        elif args.command == "restore":
            emit(restore(args.receipt, args.expect_sha256))
        elif args.command == "install":
            env = dict(os.environ)
            if args.target == "all":
                if args.config_dir or args.file_name or args.skills_dir:
                    raise ProfileError("--config-dir, --file-name and --skills-dir apply to one harness; "
                                       "use --target <harness> with them.")
                result = install_all(args.home or Path.home(), env, args.install_root, tuple(args.skip_skill),
                                     args.dry_run)
                emit(result)
                for target, r in result["harnesses"].items():
                    where = r.get("instruction_file") or r.get("detail", "")
                    print(f"{target:<12} {r['status']:<20} {where}", file=sys.stderr)
            else:
                result = install(args.target, args.home or Path.home(), env, args.install_root, args.config_dir,
                                 args.skills_dir, args.file_name, tuple(args.skip_skill), args.dry_run)
                emit(result)
            return 0 if result["status"] in ("INSTALLED_FILE_ONLY", "DRY_RUN") else 3
        elif args.command == "uninstall":
            emit(uninstall(args.receipt, args.expect_sha256))
        return 0
    except NeedsDecision as exc:
        emit({"status": "NEEDS_DECISION", "detail": str(exc), "changed": "nothing"})
        return 4
    except (ProfileError, OSError, UnicodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
