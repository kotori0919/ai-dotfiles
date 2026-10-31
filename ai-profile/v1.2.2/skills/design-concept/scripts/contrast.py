#!/usr/bin/env python3
"""WCAG 2.x contrast ratio for color pairs or CSS custom-property pairs. Python 3.10+, stdlib only.

Examples:
  contrast.py --pair "#1a1a1a" "#ffffff"
  contrast.py --css tokens.css --vars color-text:color-bg color-text-muted:color-surface
Exit 0 = all pairs meet the threshold, 1 = some fail, 2 = unresolved value or usage error.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def channel(value: int) -> float:
    c = value / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def parse_hex(text: str) -> tuple[int, int, int]:
    match = re.fullmatch(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", text.strip())
    if not match:
        raise ValueError(f"not a hex color: {text!r}")
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(d * 2 for d in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb) -> float:
    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    la, lb = luminance(parse_hex(a)), luminance(parse_hex(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def css_vars(path: Path) -> dict[str, str]:
    """First top-level :root block wins; media-query overrides are ignored."""
    text = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
    text = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", text)
    values: dict[str, str] = {}
    for name, value in re.findall(r"--([\w-]+)\s*:\s*([^;]+);", text):
        values.setdefault(name, value.strip())
    return values


def resolve(name: str, values: dict[str, str], depth: int = 0) -> str:
    if depth > 10 or name not in values:
        raise ValueError(f"cannot resolve --{name}")
    value = values[name]
    ref = re.fullmatch(r"var\(--([\w-]+)\)", value)
    return resolve(ref.group(1), values, depth + 1) if ref else value


def selftest() -> int:
    cases = [("#000000", "#ffffff", 21.0), ("#ffffff", "#ffffff", 1.0), ("#777777", "#ffffff", 4.48)]
    bad = [(a, b, want, round(ratio(a, b), 2)) for a, b, want in cases if abs(ratio(a, b) - want) > 0.01]
    for row in bad:
        print("mismatch", row)
    print(f"SELFTEST {len(cases) - len(bad)}/{len(cases)} passed")
    return 1 if bad else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pair", nargs=2, action="append", metavar=("FG", "BG"), default=[])
    parser.add_argument("--css", type=Path)
    parser.add_argument("--vars", nargs="*", default=[], metavar="FG:BG")
    parser.add_argument("--min", type=float, default=4.5, help="4.5 body text, 3.0 large text and UI boundaries")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    pairs = [(a, b, a, b) for a, b in args.pair]
    try:
        if args.vars:
            if not args.css:
                parser.error("--vars needs --css")
            values = css_vars(args.css)
            for item in args.vars:
                fg, bg = item.split(":", 1)
                pairs.append((resolve(fg, values), resolve(bg, values), f"--{fg}", f"--{bg}"))
        if not pairs:
            parser.error("give --pair or --css with --vars, or --selftest")
        failed = 0
        for a, b, label_a, label_b in pairs:
            value = ratio(a, b)
            ok = value >= args.min
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'} {value:5.2f}:1  {label_a} on {label_b}  (min {args.min})")
        return 1 if failed else 0
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
