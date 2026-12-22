# Board workbench: KiCad, BoardRepo, Backplane

## 1. KiCad limits, split into three layers

| Layer | State | Consequence for an agent |
| --- | --- | --- |
| Agent friendliness | strong: text project files, `kicad-cli` headless, IPC API, custom `.kicad_dru` rules as text | best target for automated gating |
| Design capability | mid: no stackup-impedance field solver, no topology-aware high-speed constraints, no built-in SI/PI, limited HDI via management, no multi-board | high-speed, HDI, rigid-flex, RF need external tools and human review |
| Organisation/data | weak: no live multi-user editing, manual supply chain | needs a version/review system and a BOM check |

Constraint-as-code is the key asset: `.kicad_dru` plus net classes let the agent read, generate and verify rules instead of guessing.

## 2. BoardRepo: review and read surface

- Browser review of schematic, PCB, 3D, BOM; version history; visual comparison.
- KiCad plugin Push/Pull (PCB editor needs KiCad 9.0.1+, schematic editor needs KiCad 10).
- Remote MCP server `boardrepo.com/mcp`: read by default; saving requires separate consent and only for the user's own boards.
- Public library of roughly 9.7k boards searchable by part, useful for "which boards used this PMIC".
- Limits stated by the product: does not merge simultaneous CAD edits; a visual difference is evidence, not electrical signoff; the cheapest way to break it is having two systems own versions.

## 3. Backplane: the editing workbench

- One hub per machine (Rust), clients on desktop/iOS/Android; agents run as processes under the hub.
- One headless `kicad-cli api-server` per project; commands go over KiCad IPC (nng + protobuf); file edits plus CLI are a fallback and the fallback is disclosed.
- Safety patterns worth copying: every write must name its target (`main` vs thread copy), read-only allowlist, capability flags refuse known-buggy tool versions, one writer per board, servers exit themselves.
- Review model: deterministic sources (drc, erc, fab, bom, outputs, assembly, mech) stored separately from judgement sources (datasheet pin/pad cross-check with page and confidence). Findings share one schema so "fix with agent" consumes the same list.
- Freshness: a review older than the design is stale and cannot pass the order gate.

## 4. Role split when all three exist

| Function | Owner | Rule |
| --- | --- | --- |
| CAD editing | KiCad desktop, or Backplane via IPC | one writer; never two apps on the same project |
| Version of record | exactly one of git / BoardRepo | fix it in writing before the next edit |
| Review | BoardRepo comments, Backplane review runs, or a fresh agent session | judgement checks never merge into deterministic ones |
| Fab/BOM/output checks | hardware-design-loop PCB quality checks | before any order |
| Order | human | approval required |

## 5. Version ownership (the failure that actually happens)

Backplane commits design files to git at the end of a turn; BoardRepo versions on Push/Pull; GitHub holds branches and CI. Pick one owner per artifact and state it in the task record. Recommended: git (via the editor's commits) owns the design, GitHub owns code and CI, BoardRepo is a review mirror that pushes only after the owner's commit, and pull happens only when starting work.

## 6. Commands the gate uses

```bash
kicad-cli sch erc  project.kicad_sch --format json -o erc.json --severity-all
kicad-cli pcb drc  board.kicad_pcb   --format json -o drc.json --severity-all --schematic-parity
kicad-cli pcb export gerbers -o fab/ board.kicad_pcb
kicad-cli pcb export drill   -o fab/ board.kicad_pcb
kicad-cli pcb export pos     -o fab/ board.kicad_pcb --format csv
kicad-cli sch export netlist -o fab/ project.kicad_sch
```

## 7. Traps

1. Two KiCad installations (stock plus a fork runtime). Keep stock for manual editing and the fork only through its hub; never open the same project in both.
2. DRC 0 is not safety: a known fork build can miss shorts inside zone fills, which is why an independent second DRC on stock KiCad is worth running.
3. Footprint auto-download is a supply-chain surface; keep host allowlists and extension checks.
4. A board that ERC/DRC pass can still be unassemblable; use the reviewer checklist.
5. Simultaneous edits are not merged by any of these tools; serialise or you will lose work.
