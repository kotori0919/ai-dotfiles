#!/usr/bin/env python3
"""WCAG 2.x contrast ratio for color pairs or CSS custom-property pairs. Python 3.9+, stdlib only.

Colors: #rgb, #rrggbb, rgb()/rgba(), hsl()/hsla(), oklch(). Alpha is ignored (not composited), so pass opaque colors.
OKLCH follows the OKLab definition used by CSS Color Level 4; out-of-gamut values are clamped to sRGB.

Examples:
  contrast.py --pair "#1a1a1a" "#ffffff"
  contrast.py --css tokens.css --vars color-text:color-bg color-text-muted:color-surface
Exit 0 = all pairs meet the threshold, 1 = some fail, 2 = unresolved value or usage error.
"""
from __future__ import annotations

import argparse
import math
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


NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?"


def _args(text: str, name: str, count: int) -> list[str]:
    match = re.fullmatch(name + r"\(\s*([^)]*?)\s*\)", text.strip(), re.I)
    if not match:
        raise ValueError(f"not a {name}() color: {text!r}")
    parts = [p for p in re.split(r"[\s,/]+", match.group(1)) if p]
    if len(parts) not in (count, count + 1):
        raise ValueError(f"{name}() needs {count} components (optional alpha): {text!r}")
    return parts[:count]


def _num(token: str, scale: float = 1.0) -> float:
    if token.endswith("%"):
        return float(token[:-1]) / 100 * scale
    if not re.fullmatch(NUM, token, re.I):
        raise ValueError(f"bad number {token!r}")
    return float(token)


def _hue(token: str) -> float:
    match = re.fullmatch(r"(" + NUM + r")(deg|grad|rad|turn)?", token, re.I)
    if not match:
        raise ValueError(f"bad hue {token!r}")
    value, unit = float(match.group(1)), (match.group(2) or "deg").lower()
    return value * {"deg": 1, "grad": 0.9, "rad": 180 / math.pi, "turn": 360}[unit]


def _srgb_unit_from_oklch(light: float, chroma: float, hue: float) -> tuple[float, float, float]:
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l_ = (light + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (light - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (light - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)


def relative_luminance(text: str) -> float:
    """Relative luminance (WCAG 2.x) of hex, rgb(), hsl() or oklch() text."""
    value = text.strip()
    lower = value.lower()
    if lower.startswith("oklch("):
        light, chroma, hue = _args(value, "oklch", 3)
        lin = _srgb_unit_from_oklch(max(0.0, min(1.0, _num(light))), max(0.0, _num(chroma, 0.4)), _hue(hue))
        r, g, b = (max(0.0, min(1.0, v)) for v in lin)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    if lower.startswith(("rgb(", "rgba(")):
        parts = _args(value, "rgba?", 3)
        return luminance(tuple(max(0.0, min(255.0, _num(p, 255.0))) for p in parts))
    if lower.startswith(("hsl(", "hsla(")):
        hue, sat, lig = _args(value, "hsla?", 3)
        h, s, l = _hue(hue) % 360, max(0.0, min(1.0, _num(sat))), max(0.0, min(1.0, _num(lig)))
        def f(n: int) -> float:
            k = (n + h / 30) % 12
            return l - s * min(l, 1 - l) * max(-1.0, min(k - 3, 9 - k, 1.0))
        return luminance(tuple(f(n) * 255 for n in (0, 8, 4)))
    return luminance(parse_hex(value))


def ratio(a: str, b: str) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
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
    cases = [("#000000", "#ffffff", 21.0), ("#ffffff", "#ffffff", 1.0), ("#777777", "#ffffff", 4.48),
             ("rgb(0 0 0)", "rgb(255, 255, 255)", 21.0), ("rgb(0% 0% 0%)", "#fff", 21.0),
             ("hsl(0 0% 0%)", "hsl(0, 0%, 100%)", 21.0), ("hsl(120deg 100% 25%)", "#ffffff", 5.17),
             ("oklch(0 0 0)", "oklch(100% 0 0)", 21.0), ("oklch(0.5 0 0)", "#ffffff", 6.0),
             ("oklch(0.6279553606 0.2576833077 29.2338851923)", "#ff0000", 1.0)]
    bad = [(a, b, want, round(ratio(a, b), 2)) for a, b, want in cases if abs(ratio(a, b) - want) > (0.01 if want != 1.0 else 0.005)]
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
