# Fab profile, BOM and output set

These three checks cause most re-spins after DRC already passes. All are deterministic; none belong to judgement.

## 1. Fab profile

Compare three things: the spec, the board, and the fab's stated capability.

| Item | Typical value to confirm | Where it fails |
| --- | --- | --- |
| Layers | 2 / 4 / 6, with the stackup written down | spec says 4, board exported 2 |
| Thickness | 1.6 mm default, controlled impedance needs a stackup | impedance assumed without stackup |
| Finish | HASL, lead-free HASL, ENIG | fine-pitch needs ENIG |
| Min track | 0.127 mm typical commercial | design uses 0.1 mm "because DRC allowed it" |
| Min via / annular ring | 0.3 mm / 0.13 mm | microvia used on a standard process |
| Min hole | 0.3 mm | drill file smaller than capability |
| Edge clearance | copper to board edge | outline drawn after routing |
| Silkscreen | min width, no silk on pads | dense boards |

Procedure: extract the numbers from the board, diff against the fab profile in `templates/design-spec.json`, and store the diff with the order record. A rule that the fab cannot make is not a design choice.

## 2. BOM lifecycle

| Check | Failure it prevents |
| --- | --- |
| MPN on every placed line | assembly house guesses a substitute |
| Stock at order quantity | partial build, hand sourcing |
| Lifecycle flag (active / NRND / EOL) | designing in a dying part |
| Extended part flag | unexpected assembly fee or hand placement |
| Package/footprint match to the part card | wrong land pattern |
| Alternates named and checked | second source exists but is also discontinued |
| Date checked | stale prices and stock quoted as current |

Report as: line, MPN, status, checked date, and the source of the status. A part suggested as a replacement can itself be discontinued, so re-check rather than inherit a status.

## 3. Output set

The order uses files, not the design. Confirm the set is complete and regenerated from the current board:

- [ ] Copper: every layer the board actually uses
- [ ] Board outline (and any internal cutouts)
- [ ] Top and bottom solder mask
- [ ] Top and bottom silkscreen (if used)
- [ ] Drill file, plated and non-plated separated where required
- [ ] Paste layers if the assembly house stencils
- [ ] Pick-and-place file: refdes, layer, X/Y, rotation, side
- [ ] Re-export from the current board and compare with the saved set
- [ ] Record the board file hash next to the exported set

Comparison policy: re-export with the recorded tool version and compare the complete output set against the current design. If a different version changes apertures or zone fills, requalify copper, masks, drills and other required outputs; outline-only agreement is limited evidence, not manufacturing-output acceptance. Never treat "the files exist" as "the files match the design".

## 4. Order record

Keep one file per order attempt:

```
order:
  board_hash: sha256 of the .kicad_pcb
  spec_hash: sha256 of design-spec.json
  fab_profile: name + capability snapshot date
  outputs: file list + hashes
  bom_status: date checked, source, flags
  gates: erc / drc / quality / review verdicts with timestamps
  approvals: who approved the order and when
```

A review older than the board hash is stale. That single rule prevents the most common embarrassing order.
