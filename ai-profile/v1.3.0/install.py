#!/usr/bin/env python3
"""Apply this profile to every AI harness found on this computer (Claude Code, Codex, OMP, Hermes).

Same as: python3 scripts/profile.py install --target all [options]
Useful options: --dry-run, --skip-skill NAME, --install-root PATH, --target <harness> for one harness.
"""
import runpy
import sys
from pathlib import Path

script = Path(__file__).resolve().parent / "scripts" / "profile.py"
sys.argv = [str(script), "install", "--target", "all", *sys.argv[1:]]
runpy.run_path(str(script), run_name="__main__")
