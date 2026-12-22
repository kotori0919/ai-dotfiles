# PCB intent and quality checks (hardware-design-loop)

Part of the personal AI profile. The profile core governs authority: fabrication orders and purchases need their own approval. DRC checks the configured design rules, not a fabricator's acceptance or product readiness; these checks ask "does this match what was asked, and would a person be able to assemble, use and test it".

## Runtime and implementation limits

Run commands from the hardware-design-loop skill directory, not this reference directory. Qualify its native Python runtime before interpreting any PCB verdict:

1. Resolve the interpreter and module to their actual files. Use `terminal` to inspect the intended interpreter's `--version`, and obtain the module location through `importlib.util.find_spec("_pcbnew").origin`; resolve symlinks with `pathlib.Path(...).resolve()`.
2. On Linux, inspect the resolved module with `readelf -d <module>` and compare its `libpython3.X` dependency with the interpreter's minor version. Use the package's build metadata when no explicit dependency is present. A plain `_pcbnew.so` filename and successful import/Version call do not establish ABI compatibility: the first object/string conversion can still crash.
3. Select an already-installed matching interpreter explicitly for the subprocess. Do not change global Python or reinstall KiCad when selecting the matching runtime resolves the mismatch. Clear inherited PYTHONHOME/PYTHONPATH only in the external subprocess if they select unrelated libraries.
4. In disposable scratch space, test CreateEmptyBoard plus SetFileName/GetFileName round-trip before running the fixture generator. Inspect an existing crash report/core when available before another failing run; distinguish the original native fault from a signal re-raised by Python faulthandler. Check ABI evidence before adding GUI/Xvfb initialization, because a display cannot repair incompatible Python object layouts.
5. Run the unchanged bad/good fixtures with that interpreter, then real kicad-cli DRC and gate aggregation. Require bad=issues/exit 1, good=ok/exit 0, and agreement with the actual engine totals. Preserve missing ERC as not checked when no schematic exists; never synthesize a report to make the aggregate pass.
6. Report runtime qualification separately from parser/metric correctness and physical product validation. Retain compact commands and results in the task evidence, not machine-specific crash addresses or session narratives in this skill.

The supplied scripts are retained unchanged. Their actual contract is narrower than parts of the source prose/template:

- `gate.py` reads only the first array, its prefix/CV, expected counts, label maximum, and the global right-angle promotion switch. It does not enforce declared axis, absolute pitch, fab constraints, assembly fields, net-specific high-speed rules or approval data.
- Labels are measured from the footprint origin, not the template's silkscreen-outline setting. Vias are counted in total, not per net or as a proven layer-transition count. Redundancy detects identical rounded endpoints/layer/width, not arbitrary collinear overlap. Corner counting includes a division-by-two assumption that has not been qualified against a single-corner known-answer case.
- `gate.py` expects top-level `violations`; nested ERC sheet reports or unfamiliar schemas can be silently treated as empty. Findings are capped at 40 per report before verdict calculation; a later error can be omitted if earlier entries are only informational. A missing/unreadable spec can fall back to defaults rather than failing closed.
- Reject malformed/missing intent and unsupported report schemas before interpreting the aggregate. Keep original ERC/DRC severity totals and findings independently; until these parser cases have known-answer coverage, the combined `ok` is not a complete ERC/DRC PASS. Unimplemented checks remain NOT_RUN, with a separate checker or located independent review required.
- The table below records intended review policy. Severity promotion beyond `promote_right_angle` is not implemented; do not infer enforcement from prose. A low-speed 90-degree corner is not by itself a measured SI defect.
- Fab values and template entries are examples, not universal limits or approved BOM changes. A tool-version change requires requalification of the complete export set; outline-only agreement does not qualify copper, masks or drills. BOM source/price refresh without part substitution follows the profile core, not a blanket approval rule in an example template.

## 1. Why DRC is not enough

DRC checks clearances, widths, holes and unrouted items. It cannot see that a fifth LED was added, that LED pitch drifts, that labels sit 9 mm from their part, or that a connector opens into the enclosure wall. Those are **intent** properties, so they need the intent as data.

Write the intent once per board as `templates/design-spec.json` (counts, array pitch, label rule, signal class, fab profile), commit it next to the design, and let the gate compare.

## 2. Run the gate

```bash
# Example: after verifying that the installed module requires CPython 3.12
PY=/usr/bin/python3.12
# On other installations, use their verified matching interpreter.

# spec-driven metrics (scope drift, pitch, labels, vias, corners, redundancy)
"$PY" scripts/pcb_quality.py board.kicad_pcb \
    --expect '{"D":4,"R":2}' --pitch-cv-max 0.06 --label-max 4.0 --json metrics.json

# engineer rules first (keep both reports)
kicad-cli sch erc  project.kicad_sch --format json -o erc.json --severity-all
kicad-cli pcb drc  board.kicad_pcb   --format json -o drc.json --severity-all --schematic-parity

# one verdict from all three
"$PY" scripts/gate.py --spec templates/design-spec.json \
    --board board.kicad_pcb --erc erc.json --drc drc.json --out verdict.json
```

Exit code 1 means `issues`: an error or warning is open. `verdict.json` carries per-rule findings with the measured value, so a repair agent gets a location instead of an opinion.

## 3. Rules and thresholds

| Rule | Metric | Default | Promote to error when |
| --- | --- | --- | --- |
| `scope_drift` | part count per prefix vs spec | exact match | always |
| `pitch_uniformity` | coefficient of variation of array pitch | CV <= 0.06 | array is a visible indicator |
| `label_distance` | reference text to footprint-origin distance (implemented) | <= 4.0 mm | manual review if origin is offset; silhouette distance is not implemented |
| `right_angle_bends` | corner count at 90 degrees | info | signal class is high speed |
| `acute_angles` | corners below 82 degrees | warn | always (etch/manufacture) |
| `redundant_traces` | identical rounded endpoints/layer/width; not general collinear overlap | 0 | review each duplicate; severity promotion is not implemented |
| `via_count` | total vias only; no per-net or transition analysis | report | separate checker required for agreed net/layer budgets |

Calibration and unimplemented review intent:
1. The script measures label distance from the **footprint origin**. A silkscreen-outline measurement is a separate desired review check, not an implemented mode; remeasure offset-origin cases independently before treating a finding as a defect.
2. Low-speed boards tolerate 90-degree bends. Keep it `info` unless the spec marks the net as high speed, otherwise the gate cries wolf and gets ignored.

## 4. What the gate does not see

Escalate instead of extending the rules forever:

| Missing check | Why | Route |
| --- | --- | --- |
| impedance, crosstalk, PDN | needs a field solver | external SI/PI, then parse the report |
| thermal, mechanical fit | needs 3D and load cases | hardware-verification-plan mechanical CAD reference |
| current capacity, isolation | needs the power tree | net-role widths + expert review |
| "will this be usable" | judgement | `references/reviewer-checklist.md`, separate session |

For stacked boards, build an endpoint chain for each required signal: source pin, each side of any buffer or series part, source connector contact, verified mate, destination contact and receiving pin. Check native connected pad sets separately on each copper segment. Record logical pin agreement, routed continuity on each board and physical mating separately; matching connector tables can conceal opens on both boards.

Before rerouting a clearance violation, resolve both DRC item UUIDs to their native owners. For two pads of the same footprint, measure the actual edge gap against the effective rule and the manufacturer's recommended lands. Moving or rotating the whole footprint cannot change that spacing. Investigate the land pattern or a qualified alternative before spending more routing passes; do not shrink pads or relax clearance just to clear the report.

For dense board-to-board escapes, compare unconnected counts per net, not only in total. If moving a rail just opens chip select, inspect the blocking via on both faces and inner layers. Try relocating the signal transition between connector rows and routing its clock and nearby control trace together before changing the package or design rule. Refill planes, reopen the saved candidate, compare violation identities (rule, description and item UUIDs), and recheck the exact endpoints, power neck width and reference plane. Never accept a shift to a different broken signal as progress.

## 5. Separate author from reviewer

The author may run deterministic checks during repair, but independent judgement review belongs to a fresh session with only the artifact, the spec and the checklist. Require evidence per finding: coordinate, render capture, or datasheet page. Discard findings without evidence. The known good pattern is an adversarial pass ("find what is wrong with this design") after the gate passes, because it catches what rules cannot express.

## 6. Fab, BOM and output set

Before an order, confirm the three checks that historically cause re-spins (details in `references/fab-bom-outputs.md`):

1. **Fab profile**: layer count, thickness, finish, minimum track (0.127 mm), minimum via (0.3/0.45 mm), minimum hole — all consistent between spec, board and the fab's capability.
2. **BOM**: MPN on every placed line, stock at order quantity, NRND/EOL flags, extended parts noted.
3. **Output set**: every copper layer, outline, both masks, drill files, and a re-export compared with the saved set.

## 7. Files

| Path | Use |
| --- | --- |
| `scripts/pcb_quality.py` | Spec-driven metrics; stdlib + pcbnew; `--json` output |
| `scripts/gate.py` | Combines spec, ERC, DRC and metrics into one verdict |
| `scripts/make_fixtures.py` | Builds a bad and a fixed board to self-test the gate |
| `templates/design-spec.json` | Intent as data (counts, pitch, labels, signal class) |
| `references/reviewer-checklist.md` | Downstream review: assemble, use, test, power, manufacture, field |
| `references/fab-bom-outputs.md` | Fab profile, BOM lifecycle, output-set comparison |

## 8. Self-test

```bash
"$PY" scripts/make_fixtures.py            # writes bad.kicad_pcb, good.kicad_pcb
"$PY" scripts/pcb_quality.py bad.kicad_pcb  --expect '{"D":4,"R":2}'   # -> issues
"$PY" scripts/pcb_quality.py good.kicad_pcb --expect '{"D":4,"R":2}'   # -> ok
```

Bundle author reports from KiCad 10.0.3 (not reproduced locally): bad board reports `scope_drift D:5 vs 4`, `pitch CV 0.290`, seven labels over 4 mm, one duplicated trace; fixed board reports CV 0.000 and no findings.
