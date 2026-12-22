#!/usr/bin/env python3
"""PCB 품질 게이트: DRC가 잡지 않는 "설계 품질" 지표를 측정한다.

측정 항목 (모두 결정적, 숫자로 판정):
  1) 부품 수/종류 vs 기대 스펙 (요구사항 이탈 감지: "요청 안 한 5번째 LED")
  2) 어레이 피치 균일도 (LED 간격이 고른가) - CV(변동계수)
  3) 실크 라벨 거리 (레퍼런스 텍스트가 부품에서 너무 먼가)
  4) 비아 수 / 레이어 전환 수
  5) 90도 코너 수 (저속은 미관, 고속은 임피던스 불연속)
  6) 중복/잉여 트레이스 (같은 레이어 동일 폭 중첩 선분)
  7) 총 배선 길이

사용:
  python3 pcb_quality.py board.kicad_pcb --expect '{"D":4,"R":2}' --json out.json
Mac의 KiCad 파이썬:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
"""
import argparse
import json
import math
import sys
from collections import defaultdict

import pcbnew


def mm(v):
    return v / 1e6  # pcbnew internal units: 1 mm = 1e6


def angle_deg(a, b, c):
    """angle at b between vectors b->a and b->c, in degrees 0..180"""
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0 or n2 == 0:
        return None
    cos = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cos))


def collect(board):
    vias, tracks = [], []
    for item in board.GetTracks():
        cls = item.GetClass()
        if cls == "PCB_VIA":
            vias.append(item)
        else:
            tracks.append(item)
    return tracks, vias


def pitch_stats(points):
    """points: list of (x, y) mm. Returns pitch stats along the dominant axis."""
    if len(points) < 2:
        return None
    xs = sorted(p[0] for p in points)
    ys = sorted(p[1] for p in points)
    spread_x = xs[-1] - xs[0]
    spread_y = ys[-1] - ys[0]
    axis = xs if spread_x >= spread_y else ys
    gaps = [round(axis[i + 1] - axis[i], 3) for i in range(len(axis) - 1)]
    gaps = [g for g in gaps if g > 0.01]
    if not gaps:
        return None
    mean = sum(gaps) / len(gaps)
    var = sum((g - mean) ** 2 for g in gaps) / len(gaps)
    cv = math.sqrt(var) / mean if mean else 0.0
    return {"count": len(points), "gaps_mm": gaps, "mean_mm": round(mean, 3),
            "cv": round(cv, 4), "min_mm": round(min(gaps), 3), "max_mm": round(max(gaps), 3)}


def corners(tracks, tol_deg=8.0):
    """90도 코너: 같은 레이어, 끝점이 만나는 두 선분의 사잇각이 90도 근처"""
    by_point = defaultdict(list)
    for t in tracks:
        s = (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2))
        e = (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))
        key = (t.GetLayer(),)
        by_point[key + s].append((s, e))
        by_point[key + e].append((e, s))
    rights, acute = 0, 0
    for key, segs in by_point.items():
        if len(segs) < 2:
            continue
        for i in range(len(segs)):
            for j in range(i + 1, len(segs)):
                p, a = segs[i]
                _, c = segs[j]
                ang = angle_deg(a, p, c)
                if ang is None:
                    continue
                if abs(ang - 90.0) <= tol_deg:
                    rights += 1
                elif ang < 90.0 - tol_deg:
                    acute += 1
    return rights // 2, acute // 2  # each corner counted from both ends


def redundant_traces(tracks, tol=0.01):
    """같은 레이어/폭에서 겹치는(중복) 선분 쌍"""
    buckets = defaultdict(list)
    for t in tracks:
        s = (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2))
        e = (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))
        key = (t.GetLayer(), round(mm(t.GetWidth()), 3), min(s, e), max(s, e))
        buckets[key].append(1)
    dup = sum(len(v) - 1 for v in buckets.values() if len(v) > 1)
    return dup


def label_distances(board):
    out = []
    for fp in board.GetFootprints():
        ref = fp.Reference()
        if ref is None:
            continue
        try:
            tp = ref.GetPosition()
            fp_pos = fp.GetPosition()
        except Exception:
            continue
        d = math.hypot(mm(tp.x) - mm(fp_pos.x), mm(tp.y) - mm(fp_pos.y))
        out.append({"ref": fp.GetReference(), "label_mm": round(d, 2)})
    return out


def count_by_prefix(board):
    counts = defaultdict(int)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        prefix = "".join(ch for ch in ref if ch.isalpha())
        if prefix:
            counts[prefix] += 1
    return dict(sorted(counts.items()))


def analyze(path, expect=None, label_max_mm=4.0, pitch_cv_max=0.06, array_prefix="D"):
    board = pcbnew.LoadBoard(path)
    tracks, vias = collect(board)
    pts = [(mm(fp.GetPosition().x), mm(fp.GetPosition().y))
           for fp in board.GetFootprints()
           if fp.GetReference().startswith(array_prefix)]
    pitch = pitch_stats(pts)

    layer_changes = 0
    for v in vias:
        layer_changes += 1

    rights, acute = corners(tracks)
    lengths = sum(mm(t.GetLength()) for t in tracks)
    labels = label_distances(board)
    far = [l for l in labels if l["label_mm"] > label_max_mm]

    findings = []
    counts = count_by_prefix(board)
    if expect:
        for prefix, want in expect.items():
            got = counts.get(prefix, 0)
            if got != want:
                findings.append({"rule": "scope_drift", "severity": "error",
                                 "detail": f"{prefix}: 기대 {want}개, 실제 {got}개"})
    if pitch and pitch["cv"] > pitch_cv_max:
        findings.append({"rule": "pitch_uniformity", "severity": "warning",
                         "detail": f"{array_prefix} 피치 CV {pitch['cv']} > {pitch_cv_max} (간격 {pitch['gaps_mm']}mm)"})
    if far:
        findings.append({"rule": "label_distance", "severity": "info",
                         "detail": f"{len(far)}개 라벨이 {label_max_mm}mm 초과: " +
                                   ", ".join(f"{f['ref']}={f['label_mm']}" for f in far[:8])})
    if rights:
        findings.append({"rule": "right_angle_bends", "severity": "info",
                         "detail": f"90도 코너 {rights}개 (저속=미관, 고속=임피던스 불연속)"})
    if acute:
        findings.append({"rule": "acute_angles", "severity": "warning",
                         "detail": f"예각 코너 {acute}개 (제조/식각 리스크)"})
    dup = redundant_traces(tracks)
    if dup:
        findings.append({"rule": "redundant_traces", "severity": "warning",
                         "detail": f"중복 트레이스 {dup}개"})

    return {
        "file": path,
        "metrics": {
            "footprints": len(board.GetFootprints()),
            "counts_by_prefix": counts,
            "tracks": len(tracks),
            "vias": len(vias),
            "track_length_mm": round(lengths, 1),
            "right_angle_corners": rights,
            "acute_corners": acute,
            "array_pitch": pitch,
            "far_labels": len(far),
        },
        "findings": findings,
        "verdict": "issues" if any(f["severity"] in ("error", "warning") for f in findings) else "ok",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board")
    ap.add_argument("--expect", help='JSON: {"D":4,"R":2}')
    ap.add_argument("--label-max", type=float, default=4.0)
    ap.add_argument("--pitch-cv-max", type=float, default=0.06)
    ap.add_argument("--array-prefix", default="D")
    ap.add_argument("--json")
    args = ap.parse_args()
    expect = json.loads(args.expect) if args.expect else None
    res = analyze(args.board, expect, args.label_max, args.pitch_cv_max, args.array_prefix)
    text = json.dumps(res, ensure_ascii=False, indent=2)
    if args.json:
        with open(args.json, "w") as fh:
            fh.write(text)
    print(text)
    return 0 if res["verdict"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
