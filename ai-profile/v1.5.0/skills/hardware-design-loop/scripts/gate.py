#!/usr/bin/env python3
"""One verdict from spec + ERC + DRC + quality metrics.

Usage:
  python3 gate.py --spec templates/design-spec.json --board board.kicad_pcb \
                  --erc erc.json --drc drc.json --out verdict.json

Exit code 0 = ok, 1 = issues (error or warning open), 2 = usage/parse problem.
Runs under KiCad's bundled python (pcbnew required); ERC/DRC json come from kicad-cli.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcb_quality  # noqa: E402


def load_json(path):
    if not path:
        return None
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception as exc:  # noqa: BLE001
        return {"__error__": f"{path}: {exc}"}


def tool_violations(doc, label):
    """kicad-cli ERC/DRC json -> findings. Structure varies by version, so be tolerant."""
    out = []
    if doc is None:
        out.append({"rule": f"{label}_missing", "severity": "warning",
                    "detail": f"{label} report not provided: treated as not checked"})
        return out, {"provided": False}
    if "__error__" in doc:
        out.append({"rule": f"{label}_unreadable", "severity": "warning", "detail": doc["__error__"]})
        return out, {"provided": False}

    viol = doc.get("violations") or []
    if not isinstance(viol, list):
        viol = []
    counts = {}
    unconnected = doc.get("unconnected_items") or []
    if isinstance(unconnected, dict):
        unconnected = unconnected.get("items") or []
    unconnected_n = len(unconnected) if isinstance(unconnected, list) else int(unconnected or 0)
    parity = doc.get("schematic_parity") or []
    if isinstance(parity, dict):
        parity = parity.get("items") or []
    parity_n = len(parity) if isinstance(parity, list) else int(parity or 0)

    for v in viol:
        sev = str(v.get("severity", "warning")).lower()
        sev = {"error": "error", "warning": "warning", "exclusion": "info"}.get(sev, "warning")
        kind = v.get("type") or v.get("rule") or "violation"
        counts[kind] = counts.get(kind, 0) + 1
        if len(out) < 40:  # keep the payload readable; totals are in metrics
            out.append({"rule": f"{label}.{kind}", "severity": sev,
                        "detail": (v.get("description") or kind)[:200]})

    if unconnected_n:
        out.append({"rule": f"{label}.unconnected", "severity": "error",
                    "detail": f"{unconnected_n} unconnected item(s)"})
    if parity_n:
        out.append({"rule": f"{label}.schematic_parity", "severity": "error",
                    "detail": f"{parity_n} schematic/board mismatch(es)"})
    return out, {"provided": True, "violations": len(viol), "by_type": counts,
                 "unconnected": unconnected_n, "parity": parity_n}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec")
    ap.add_argument("--board", required=True)
    ap.add_argument("--erc")
    ap.add_argument("--drc")
    ap.add_argument("--out")
    args = ap.parse_args()

    spec = load_json(args.spec) or {}
    arrays = spec.get("arrays") or [{}]
    arr = arrays[0] if isinstance(arrays, list) and arrays else {}
    prefix = arr.get("prefix", "D")
    cv_max = float(arr.get("pitch_cv_max", 0.06))
    label_max = float((spec.get("labels") or {}).get("max_distance_mm", 4.0))
    expect = spec.get("expect_counts") or None
    promote90 = bool((spec.get("signal_classes") or {}).get("promote_right_angle", False))

    try:
        res = pcb_quality.analyze(args.board, expect, label_max, cv_max, prefix)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"verdict": "error", "detail": f"board unreadable: {exc}"}, ensure_ascii=False))
        return 2

    findings = list(res["findings"])
    for f in findings:
        if f["rule"] == "right_angle_bends" and promote90:
            f["severity"] = "error"
            f["detail"] += " [promoted by spec: high-speed nets present]"

    drc_findings, drc_metrics = tool_violations(load_json(args.drc), "drc")
    erc_findings, erc_metrics = tool_violations(load_json(args.erc), "erc")
    findings += drc_findings + erc_findings

    verdict = "issues" if any(f["severity"] in ("error", "warning") for f in findings) else "ok"
    out = {
        "board": args.board,
        "spec": args.spec,
        "verdict": verdict,
        "counts": {
            "error": sum(1 for f in findings if f["severity"] == "error"),
            "warning": sum(1 for f in findings if f["severity"] == "warning"),
            "info": sum(1 for f in findings if f["severity"] == "info"),
        },
        "tools": {"drc": drc_metrics, "erc": erc_metrics},
        "metrics": res["metrics"],
        "findings": findings,
    }
    text = json.dumps(out, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text + "\n")
    print(text)
    return 0 if verdict == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
