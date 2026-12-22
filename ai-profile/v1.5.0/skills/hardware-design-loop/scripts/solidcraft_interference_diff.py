#!/usr/bin/env python3
"""Compare interference pairs of two SolidCraft designs by name and volume.

usage: solidcraft_interference_diff.py before.sc after.sc [--module NAME]... [--budget S]

--module leaves the bodies directly in that component out of the whole-design check (its own
internals are the part designer's business and dominate the run time) and checks them against
the rest of the after design separately. Set SOLIDCRAFT_CLI if the CLI is not on PATH.
"""
import argparse, json, os, shutil, subprocess, sys

CLI = (os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli")
       or "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")


def run(cmds, design):
    p = subprocess.run([CLI, "run", "-", "--in", design, "--results", "--quiet"],
                       input=json.dumps(cmds), capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"{design}: {p.stderr[-600:] or p.stdout[-600:]}")
    return json.loads(p.stdout)


def load(design, modules):
    measured, listed = run([{"command": "inspect.measure", "params": {}},
                            {"command": "component.list", "params": {}}], design)
    names = [b["name"] for b in measured["bodies"]]
    module = [b for c in listed["components"] if c["name"] in modules for b in c["bodies"]]
    return names, module


def check(design, params, budget):
    r = run([{"command": "inspect.interference", "params": {**params, "budget_s": budget}}], design)[0]
    print(f"{design}: checked {r['checked']}, pairs {r['count']}, budget exceeded {r['budget_exceeded']}")
    for u in r["unchecked"]:
        print("  UNCHECKED", u["a"], "|", u["b"], "|", u["reason"][:80])
    return {tuple(sorted((i["a"], i["b"]))): i["volume_mm3"] for i in r["interferences"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before"); ap.add_argument("after")
    ap.add_argument("--module", action="append", default=[])
    ap.add_argument("--budget", type=float, default=230)
    a = ap.parse_args()
    result = {}
    for design in (a.before, a.after):
        names, module = load(design, a.module)
        rest = [n for n in names if n not in set(module)]
        result[design] = (check(design, {"bodies": rest}, a.budget), rest, module)
    before, after = result[a.before][0], result[a.after][0]
    for title, keys, src in (("RESOLVED", before.keys() - after.keys(), before),
                             ("NEW", after.keys() - before.keys(), after)):
        print(title, len(keys))
        for k in sorted(keys):
            print("  ", " | ".join(k), round(src[k], 1), "mm3")
    kept = before.keys() & after.keys()
    print("KEPT", len(kept))
    for k in sorted(kept):
        if abs(after[k] - before[k]) > 1:
            print("   changed", " | ".join(k), round(before[k], 1), "->", round(after[k], 1))
    _, rest, module = result[a.after]
    if module:
        print("MODULE vs REST")
        for k, v in sorted(check(a.after, {"bodies": module, "against": rest}, a.budget).items()):
            print("  ", " | ".join(k), round(v, 1), "mm3")


if __name__ == "__main__":
    main()
