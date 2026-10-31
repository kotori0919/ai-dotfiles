#!/usr/bin/env python3
"""Per-net routing metrics for .kicad_pcb files, before/after diff, net-role width check,
and a joint DRC/unconnected comparison. Python 3.10+, stdlib only.

  pcb_net_diff.py board.kicad_pcb                      # metrics for one board
  pcb_net_diff.py before.kicad_pcb after.kicad_pcb     # per-net diff
  pcb_net_diff.py after.kicad_pcb --min-width 'VBAT|GND=0.3'   # role width check
  pcb_net_diff.py b.kicad_pcb a.kicad_pcb --drc b.json a.json  # kicad-cli DRC JSON reports
  pcb_net_diff.py --selftest

Reads top-level segment, arc, and via items. Pads, zones, and footprint-internal copper are
not counted. Exit 0 = ok, 1 = a role-width or joint-metric warning, 2 = input error.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse(text: str):
    stack, root = [], []
    current = root
    for tok in TOKEN.findall(text):
        if tok == "(":
            stack.append(current)
            new: list = []
            current.append(new)
            current = new
        elif tok == ")":
            if not stack:
                raise ValueError("unbalanced ')'")
            current = stack.pop()
        elif tok.startswith('"'):
            current.append(bytes(tok[1:-1], "utf-8").decode("unicode_escape") if "\\" in tok else tok[1:-1])
        else:
            current.append(tok)
    if stack:
        raise ValueError("unbalanced '('")
    if len(root) != 1 or not root[0] or root[0][0] != "kicad_pcb":
        raise ValueError("not a kicad_pcb file")
    return root[0]


def child(node, key):
    for item in node[1:]:
        if isinstance(item, list) and item and item[0] == key:
            return item
    return None


def point(node, key):
    found = child(node, key)
    return (float(found[1]), float(found[2])) if found else None


def net_name(node, names: dict[str, str]) -> str:
    found = child(node, "net")
    if not found or len(found) < 2:
        return "<no net>"
    if len(found) >= 3 and isinstance(found[2], str):
        return found[2]
    value = found[1]
    return names.get(value, value if not value.isdigit() else f"<net {value}>")


def arc_length(a, m, b) -> float:
    ax, ay = a; bx, by = m; cx, cy = b
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return math.dist(a, b)
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    r = math.dist((ux, uy), a)
    angles = [math.atan2(p[1] - uy, p[0] - ux) for p in (a, m, b)]
    sweep = (angles[2] - angles[0]) % (2 * math.pi)
    mid = (angles[1] - angles[0]) % (2 * math.pi)
    if mid > sweep:
        sweep = 2 * math.pi - sweep
    return r * sweep


def metrics(text: str) -> dict[str, dict]:
    board = parse(text)
    names = {item[1]: item[2] for item in board[1:]
             if isinstance(item, list) and len(item) >= 3 and item[0] == "net" and isinstance(item[2], str)}
    nets: dict[str, dict] = {}

    def entry(name):
        return nets.setdefault(name, {"length_mm": 0.0, "segments": 0, "vias": 0, "layers": set(),
                                      "min_width_mm": None, "max_width_mm": None})

    for item in board[1:]:
        if not isinstance(item, list) or not item or item[0] not in ("segment", "arc", "via"):
            continue
        e = entry(net_name(item, names))
        if item[0] == "via":
            e["vias"] += 1
            continue
        start, end = point(item, "start"), point(item, "end")
        if not start or not end:
            continue
        mid = point(item, "mid")
        e["length_mm"] += arc_length(start, mid, end) if item[0] == "arc" and mid else math.dist(start, end)
        e["segments"] += 1
        layer = child(item, "layer")
        if layer:
            e["layers"].add(layer[1])
        width = child(item, "width")
        if width:
            w = float(width[1])
            e["min_width_mm"] = w if e["min_width_mm"] is None else min(e["min_width_mm"], w)
            e["max_width_mm"] = w if e["max_width_mm"] is None else max(e["max_width_mm"], w)
    for e in nets.values():
        e["length_mm"] = round(e["length_mm"], 3)
        e["layers"] = sorted(e["layers"])
    return nets


def diff(before: dict, after: dict) -> list[dict]:
    rows = []
    for name in sorted(set(before) | set(after)):
        b, a = before.get(name), after.get(name)
        row = {"net": name}
        for key in ("length_mm", "segments", "vias"):
            bv, av = (b or {}).get(key, 0), (a or {}).get(key, 0)
            row[key] = [bv, av, round(av - bv, 3)]
        row["layers"] = [(b or {}).get("layers", []), (a or {}).get("layers", [])]
        row["width_mm"] = [[(b or {}).get("min_width_mm"), (b or {}).get("max_width_mm")],
                           [(a or {}).get("min_width_mm"), (a or {}).get("max_width_mm")]]
        row["changed"] = b != a
        rows.append(row)
    return rows


def role_check(nets: dict, rules: list[str]) -> list[str]:
    problems = []
    for rule in rules:
        pattern, _, minimum = rule.rpartition("=")
        limit = float(minimum)
        regex = re.compile(pattern)
        for name, e in nets.items():
            if regex.fullmatch(name) and e["min_width_mm"] is not None and e["min_width_mm"] < limit - 1e-9:
                problems.append(f"{name}: narrowest trace {e['min_width_mm']} mm < role minimum {limit} mm")
    return problems


def drc_summary(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    violations = data.get("violations", [])
    return {"violations": len(violations),
            "by_type": dict(Counter(v.get("type", "?") for v in violations)),
            "unconnected": len(data.get("unconnected_items", [])),
            "parity": len(data.get("schematic_parity", []))}


def joint_warnings(before: dict, after: dict) -> list[str]:
    out = []
    if after["violations"] < before["violations"] and after["unconnected"] > before["unconnected"]:
        out.append(f"DRC violations fell {before['violations']} -> {after['violations']} while unconnected items "
                   f"rose {before['unconnected']} -> {after['unconnected']}: likely bought by giving up routes")
    if after["parity"] > before["parity"]:
        out.append(f"schematic parity issues rose {before['parity']} -> {after['parity']}")
    return out


def render_table(rows: list[dict]) -> str:
    lines = [f"{'net':<20} {'length mm':>21} {'segs':>11} {'vias':>9}  layers"]
    for r in rows:
        if not r["changed"]:
            continue
        L, S, V = r["length_mm"], r["segments"], r["vias"]
        lines.append(f"{r['net'][:20]:<20} {L[0]:>8.2f}->{L[1]:>8.2f}  {S[0]:>4}->{S[1]:<4} {V[0]:>3}->{V[1]:<3}  "
                     f"{','.join(r['layers'][0]) or '-'} -> {','.join(r['layers'][1]) or '-'}")
    return "\n".join(lines)


SAMPLE_BEFORE = """(kicad_pcb (version 20240108)
  (net 0 "") (net 1 "GND") (net 2 "VBAT") (net 3 "INT2")
  (segment (start 0 0) (end 10 0) (width 0.2) (layer "F.Cu") (net 3))
  (segment (start 10 0) (end 10 16.8) (width 0.2) (layer "B.Cu") (net 3))
  (via (at 10 0) (size 0.5) (drill 0.3) (layers "F.Cu" "B.Cu") (net 3))
  (via (at 10 16.8) (size 0.5) (drill 0.3) (layers "F.Cu" "B.Cu") (net 3))
  (segment (start 0 5) (end 20 5) (width 0.2) (layer "F.Cu") (net 2))
  (segment (start 0 8) (end 4 8) (width 0.2) (layer "F.Cu") (net 1))
  (footprint "R" (pad "1" smd rect (at 0 0) (net 3 "INT2")))
)"""

SAMPLE_AFTER = """(kicad_pcb (version 20250114)
  (segment (start 0 0) (end 9.8 0) (width 0.15) (layer "F.Cu") (net "INT2"))
  (segment (start 0 5) (end 20 5) (width 0.5) (layer "F.Cu") (net "VBAT"))
  (arc (start 0 8) (mid 2 10) (end 4 8) (width 0.3) (layer "In1.Cu") (net "GND"))
)"""


def selftest() -> int:
    checks = []
    b, a = metrics(SAMPLE_BEFORE), metrics(SAMPLE_AFTER)
    checks.append(("before INT2 length 26.8", abs(b["INT2"]["length_mm"] - 26.8) < 1e-6))
    checks.append(("before INT2 vias 2", b["INT2"]["vias"] == 2))
    checks.append(("footprint pad copper ignored", b["INT2"]["segments"] == 2))
    checks.append(("name-style net parsed", a["INT2"]["length_mm"] == 9.8 and a["INT2"]["vias"] == 0))
    checks.append(("semicircle arc length pi*r", abs(a["GND"]["length_mm"] - round(math.pi * 2, 3)) < 1e-6))
    rows = {r["net"]: r for r in diff(b, a)}
    checks.append(("diff delta length", abs(rows["INT2"]["length_mm"][2] - (-17.0)) < 1e-6))
    checks.append(("diff delta vias", rows["INT2"]["vias"][2] == -2))
    checks.append(("role check flags 0.2mm VBAT", role_check(b, ["VBAT|GND=0.25"]) != []))
    checks.append(("role check passes widened VBAT", role_check(a, ["VBAT|GND=0.25"]) == []))
    w = joint_warnings({"violations": 143, "unconnected": 6, "parity": 0},
                       {"violations": 64, "unconnected": 13, "parity": 0})
    checks.append(("joint warning DRC down unconnected up", len(w) == 1))
    checks.append(("no joint warning when both fall",
                   joint_warnings({"violations": 10, "unconnected": 5, "parity": 0},
                                  {"violations": 4, "unconnected": 2, "parity": 0}) == []))
    try:
        parse("(kicad_pcb (segment")
        checks.append(("unbalanced input rejected", False))
    except ValueError:
        checks.append(("unbalanced input rejected", True))
    failed = [name for name, ok in checks if not ok]
    for name in failed:
        print("FAIL", name)
    print(f"SELFTEST {len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("boards", nargs="*", type=Path)
    parser.add_argument("--min-width", action="append", default=[], metavar="NET_REGEX=MM",
                        help="Role width rule checked on the last board, e.g. 'VBAT|GND=0.3'.")
    parser.add_argument("--drc", nargs=2, type=Path, metavar=("BEFORE_JSON", "AFTER_JSON"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if not 1 <= len(args.boards) <= 2:
        parser.error("give one board, or before and after boards")
    try:
        boards = [metrics(p.read_text(encoding="utf-8")) for p in args.boards]
        warnings = role_check(boards[-1], args.min_width)
        result: dict = {"warnings": warnings}
        if len(boards) == 2:
            result["nets"] = diff(*boards)
        else:
            result["nets"] = boards[0]
        if args.drc:
            before, after = drc_summary(args.drc[0]), drc_summary(args.drc[1])
            result["drc"] = {"before": before, "after": after}
            warnings.extend(joint_warnings(before, after))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=sorted))
    else:
        if len(boards) == 2:
            print(render_table(result["nets"]))
            totals = [sum(n["vias"] for n in b.values()) for b in boards]
            print(f"\nvias total {totals[0]} -> {totals[1]}")
        else:
            for name, e in sorted(result["nets"].items()):
                print(f"{name:<20} {e['length_mm']:>9.2f} mm  segs {e['segments']:>3}  vias {e['vias']:>2}  "
                      f"w {e['min_width_mm']}-{e['max_width_mm']}  {','.join(e['layers'])}")
        if args.drc:
            print(f"\nDRC {result['drc']['before']} -> {result['drc']['after']}")
        for w in warnings:
            print("WARN", w)
    return 1 if warnings else 0


if __name__ == "__main__":
    raise SystemExit(main())
