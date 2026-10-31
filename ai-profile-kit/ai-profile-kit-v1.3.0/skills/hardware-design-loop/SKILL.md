---
name: hardware-design-loop
description: Use when an agent generates or edits hardware design artifacts - schematics (SKiDL, atopile, KiCad), PCB placement and routing, or parametric CAD (CadQuery, build123d) - or when learning from an expert's fix to a board or part. Sets up code-first generation, compact part facts, staged deterministic checks with located feedback, joint progress metrics, a technique registry from human fixes, and escalation. Not for writing a verification plan (use hardware-verification-plan) or a one-off dimension check.
---

# Hardware design loop

Part of the personal AI profile (ai-profile-kit). The profile core governs authority: fabrication orders, purchases, energizing, and physical motion need their own approval. The hardware-verification-plan skill owns the verification plan; this skill produces design candidates for it. Read only the sections the task needs.

## 1. Represent the design as code or engine operations

| Domain | Representation | Why |
| --- | --- | --- |
| Schematic | SKiDL or atopile source that compiles to a KiCad netlist or schematic | Models write Python-like code well; the source diffs and reviews like code |
| PCB placement and routing | KiCad engine operations (pcbnew Python or IPC API) plus `kicad-cli`, not hand-written board text | Engine-grounded, closed-loop agents beat open-loop generation (PCBWorld) |
| Mechanical parts and assemblies | CadQuery or build123d source exporting STEP | Parametric, checkable, reproducible |

Keep generated files reproducible from the source and record the tool versions.

## 2. Ground parts in compact facts, not whole datasheets

Write one part card per non-trivial component from `templates/part-card.yaml`: pin roles, absolute and recommended limits, required external parts, isolation boundaries, package and footprint, and lifecycle or stock with the date checked. PCBSchemaGen's knowledge graph reduced per-IC context from about 16k tokens to about 300 with this kind of structure. Cite the datasheet page for every value. Treat footprints generated from a PDF as unverified until checked against the land pattern drawing. A part an agent suggests as a replacement can itself be discontinued; check status before proposing it.

## 3. Check in stages, cheapest first, and feed back located errors

| Stage | Schematic | PCB | Mechanical |
| --- | --- | --- | --- |
| 1 Syntax and build | source runs, netlist exports | board loads | script runs, STEP exports |
| 2 Engine rules | ERC (`kicad-cli sch erc --format json`) | DRC (`kicad-cli pcb drc --format json --severity-all --exit-code-violations --schematic-parity`) | valid solid, no self-intersection |
| 3 Part and role rules | pin roles vs part cards, required passives, isolation | net-role rules: power and ground width for current, clock and high-speed spacing, pairs, keepouts | interfaces, clearances, fasteners vs blueprint |
| 4 Topology or physics | netlist compared with the reference topology | critical net length, vias, layers (`scripts/pcb_net_diff.py`) | FEA or solver checks for the stated loads, mass properties |
| 5 Manufacture and assembly | BOM availability | fab capability (annular ring, drill, clearances), assembly method vs pitch | printability or machinability, assembly order |

Feed errors back with location: pin, net, coordinate, or load case, plus the rule and the measured value. In PCBSchemaGen, located feedback reached 92.7% on medium tasks where pass/fail-only feedback reached 58.0%. Stop automatic repair when a round adds no new distinguishing evidence, and change the hypothesis or the representation instead. Passing every stage is evidence for a virtual design only.

DRC passing does not mean net roles are respected: a 0.2 mm VBAT trace breaks no default rule. Encode roles as net classes or as `pcb_net_diff.py --min-width` rules.

## 4. Judge progress with joint metrics

Track a vector per board, not one number: unconnected items, DRC violations by type, role-rule failures, critical net lengths, via count, and schematic parity. A change that lowers DRC violations while raising unconnected items (for example 143 to 64 violations while unrouted nets went 6 to 13) is a regression bought by giving up routes. `pcb_net_diff.py before after --drc before.json after.json` prints this warning.

For mechanical work, judge by the stated requirements (stress margin, deflection, modes, clearance, mass), not by shape resemblance. Renders hide mass and interference errors; use solver checks for those.

## 5. Make sure the automation actually ran

Before analyzing results, confirm the generator ran on the current input: output timestamp or hash changed, exit status zero, log shows the expected steps. Stale output from an earlier run looks like a valid result. Before declaring "no room" or "infeasible", re-measure the real geometry.

## 6. Plan mechanical designs before code

Write a short blueprint first: parts, interfaces, load paths, and the acceptance claims with numbers. Then code. Keep geometry simple enough to mesh; over-detailed features break FEA. First-shot design and repair from feedback are different skills: if repairs stall, give more quantitative feedback (margins, load case, location) instead of more reasoning budget.

## 7. Learn from expert fixes

When a person or contractor fixes a board or part:

1. Keep both the before and after revisions, not only the final file.
2. Diff them per net or per feature: `scripts/pcb_net_diff.py before.kicad_pcb after.kicad_pcb`.
3. Name each change as a technique in `templates/technique-registry.yaml`: trigger signal, action, evidence with before/after values, and whether it is `executable` (a function exists) or `gui_card` (a person must do it).
4. Separate specification errors (for example a keepout that conflicts with via-in-pad) and handoff gaps (missing footprints or libraries) from technique gaps; fix the spec and the handoff package directly.
5. Replay techniques on held-out problems before trusting them. Same-family test problems overstate learning.

Track how many `gui_card` techniques become executable as a progress measure.

## 8. Escalate instead of guessing

When no registered technique matches a failing check with confidence, stop and hand the case to a person with the located evidence: the check, the measured values, the candidates considered. Production boards and parts still need independent expert review, prototypes, measurements, and safety or EMC testing where they apply; switching supplies, RF, and high current need an expert's layout review.

## Files

| Path | Use |
| --- | --- |
| `templates/part-card.yaml` | Compact component facts with datasheet citations |
| `templates/technique-registry.yaml` | Techniques learned from fixes, with escalation rules |
| `scripts/pcb_net_diff.py` | Per-net metrics, before/after diff, role width rules, DRC joint warning; stdlib only, `--selftest` |

## Sources

- Zou et al., "PCBSchemaGen: Constraint-Guided Schematic Design via LLM for PCBs", arXiv:2602.00510 (2026): code-first SKiDL, knowledge graph per IC, staged verification, located feedback, subcircuit reuse.
- edgelog.dev, "LLM PCB 라우팅: 사람이 고친 자리에서 배운 것" (2026): DRC versus unrouted trade-off, net roles, rip-up and reroute, technique registry with gui_card and escalation, stale automation.
- Song et al., "PCBWorld: A Benchmark Environment for Engine-Grounded PCB Design Automation", arXiv:2607.05915 (2026): engine-grounded closed-loop routing.
- "Self-Improving CAD Generation Agents with Finite Element Analysis as Feedback", arXiv:2605.17448 (2026): blueprint before code, rich views plus FEA, requirement-based judging.
- KiCad 9 CLI reference and DRC JSON schema (`rc_json_schema.h`): `violations`, `unconnected_items`, `schematic_parity`.
