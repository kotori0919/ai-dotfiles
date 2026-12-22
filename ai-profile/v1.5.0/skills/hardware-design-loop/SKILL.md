---
name: hardware-design-loop
description: Use when editing hardware or checking PCB intent.
---

# Hardware design loop

Part of the personal AI profile (ai-profile-kit). The profile core governs authority: fabrication orders, purchases, energizing, and physical motion need their own approval. The hardware-verification-plan skill owns the verification plan; this skill produces design candidates for it. Read only the sections the task needs.

## When to use

Use for schematic generation/repair (SKiDL, atopile, KiCad), PCB placement and routing, parametric CAD (CadQuery, build123d), PCB intent/quality and fab/BOM/output checks, or learning from expert fixes. Apply these PCB checks before ordering, before declaring a board done, and when comparing board candidates produced by different models. Use hardware-verification-plan for cross-domain automation limits, evidence gates and verification planning. A one-off dimension question needs only the relevant check, not the whole design loop.

## 1. Represent the design as code or engine operations

| Domain | Representation | Why |
| --- | --- | --- |
| Schematic | SKiDL or atopile source that compiles to a KiCad netlist or schematic | Models write Python-like code well; the source diffs and reviews like code |
| PCB placement and routing | KiCad engine operations (pcbnew Python or IPC API) plus `kicad-cli`, not hand-written board text | Engine-grounded, closed-loop agents beat open-loop generation (PCBWorld) |
| Mechanical parts and assemblies | Edit the requested native assembly through its CAD engine; for new geometry use parametric source such as CadQuery or build123d. Export STEP for independent checks. | A STEP round trip alone does not preserve editable features, link ownership or joints. |

Start from the complete product envelope and fixed interfaces before choosing a board architecture. A permitted elongation does not waive the reference product's overall size; a per-PCB copper-layer cap does not prohibit multiple supported, interconnected PCBs. Permission to replace a battery relaxes that part constraint only, not the size, protection, or interface requirements. Preserve rejected layouts as evidence without treating their architecture as mandatory.

Keep generated files reproducible from the source and record the tool versions. For a product-design handoff, show an image of the actual saved candidate alongside the verdict, not just dimensions or a download path. For a wearable, show the facing parts or limiting cross-section and label the assembled envelope separately. Use the same scale when comparing candidates. Once the user rejects a mounting option, show only the corrected design in the current review unless a historical comparison is requested. If providing a 1:1 PDF, include a dimensioned calibration bar, specify actual-size printing, and inspect a rasterized page for scale and clipping; a chat preview is not life-size.

For a 3D-printable bracket, saddle or clamp fitted to a phone scan (Polycam GLB/Object Capture ZIP), follow `references/scan-fitted-printed-parts.md`. This applies whether the part was scanned on its mount or alone; when it was scanned alone, the mount geometry comes from the assembly model. It covers:
- scale calibration from independent references, including the LiDAR depth inside the keyframes;
- one numbered request for the caliper values a scan cannot give;
- section-based measurement;
- mining seller photos for features the scan blurs;
- a parametric SolidCraft generator;
- winding-number fit checks that include the fused underside band;
- a headless Bambu slice check, and a print-ready sliced 3MF on the user's printer profile (flatten `inherits`, or the CLI falls back to a 200x200x100 volume);
- split-clamp, insert, fastener-access and caliper-bracket rules;
- one identical bracket for repeated features, with the mounts moved to fit it.

Do not claim guaranteed fit from a scan. List what is verified and what still needs calipers or a test print.

For a turned or splined shaft (axle, spindle) copied from a listing or stretched to a new length for CNC, follow `references/turned-splined-shafts.md`. It covers reading listing photos, tagging estimated values, comparing the seats with the vehicle assembly before splitting the added length, SolidCraft spline/thread traps, cutter runout beside a shoulder, and the shop drawing. Compatibility with existing hubs and nuts stays unverified until they are measured; never let a clean solid or drawing imply otherwise.

When a printed part carries a real load (brake reaction, motor torque, shock), or the user questions its strength or picks between engineering filaments, follow `references/printed-part-fea.md`. It covers:
- deriving the load from mass and deceleration;
- running gmsh + CalculiX on the generator's STEP, with bolt patches and compression-only rail contact;
- judging across-layer stress against the datasheet Z strength;
- checking T-nut retention;
- answering with a safety factor per material, never "should be strong enough".

### SolidCraft STEP tooth stock

For unchanged tooth geometry use file.insert_step with link=false after the fixed component, activate the imported component, rename and solid.move its body before seat cuts. Compare the source with the exported STL across multiple axial slices (undo the print flip), and separately fit the root arcs to check pitch and roller seating. Same chain pitch does not imply the same roller diameter. When checking a Bambu sliced 3MF, read its embedded meshes in their local coordinates and undo part centering before checking the hub and face widths; check toolpaths separately. Rounded tooth faces can project beyond the previous layer by more than one bead width; inspect low slices and enable build-plate supports if needed. Filter `; FEATURE: Support*` segments out of object layer counts, since support-only Z levels can occur within object markers.

### Fit a part into an existing assembly

When the user's photos show the part beside a motor, frame rail, brake disc or other neighbor, those neighbors are keepouts that belong to the result, not optional context. Before modeling, list the neighbors visible in the photos and send one numbered request for their positions: axle offset from the motor shaft, axial offset from the motor face or sprocket plane, and rail-top height. Model each neighbor as at least a simple envelope (a cylinder for a motor, a box for a rail). Measure the minimum gap in the assembled CAD and show it in an image with the neighbor visible. Until that is done, scope every interference claim to what was modeled ("internal fits and roller mesh only, motor and frame not modeled"). Do not report a standalone part as interference-free. The user will ask whether it clears the motor.

When the user has photographed the real installation, copy its topology (which part passes through which, what each end bolts to, added rails) before solving any dimensions. Do not invent a plate or a straight arm to make the numbers close: a mechanism that moves correctly but differs from the hardware gets rejected and rebuilt.

Position along a rail needs its own evidence. A purchased part that rests on the right face with a matching shaft height can still be 100 mm from where it is mounted, and everything built around it is then wrong. Before modeling, take the station from a photo or a measurement, or ask for one; never inherit it from the old placeholder without saying so. If a photo shows neighbors (motor crossbar, corner brackets, controller), check their modeled positions against it too.

When an edit moves a datum such as an axle, disc or chain plane, refit every part that depends on it in the same task: brackets, caliper, chain runs, joint origins and the strength check. Naming a stale bracket in the report does not finish the job.

### Revise an existing SolidCraft assembly

When scripting edits with `solidcraft-cli`, or adding user-made or purchased parts to an assembly, read `references/solidcraft-cli-assembly-edits.md` first. It covers strict parameter checks, angle units, link paths, chain envelopes, fixed-length stock on angle brackets, and closure checks for purchased mechanisms. Never overwrite the user's original: save the result under a new name in the same folder and confirm the original's hash.

1. Resolve the requested native `.sc` before modeling. If the checkout lacks it, compare `git ls-remote --heads origin` with the local tracking ref and inspect the authorized tree at the resolved commit. Distinguish saved assemblies from generator-only successors. Pin the source path and SHA-256; keep older studies separate rather than relabeling them.
2. Record `inspect.measure`, `joint.solve` and `assembly.mass_properties` on the parent. Edit a copy with `component.activate` on each owning link, save separately, then reopen and compare joint definitions, retained bodies, owners and materials. Distinguish replaced structural members from supplementary rails.
3. Run `inspect.interference` on affected bodies against `*` for both revisions with the same engine and poses, including after `joint.drive`. Compare named pairs and overlap volumes, not totals; report resolved, persistent, new and skipped pairs separately. A skipped pair remains unverified. `scripts/solidcraft_interference_diff.py before.sc after.sc --module NAME` prints this comparison. Check actual link motion as below.
4. Report cover and whole-assembly mass deltas together. Label the control for each solver result: a bonded-versus-bare member comparison is not a predecessor-versus-successor assembly test.

### CalculiX full-field displacement

- Keep work-equivalent load displacement separate from the maximum nodal vector norm. Request `*NODE FILE` / `U` for the complete node set; archive the FRD. In long ASCII DISP records use a 10-column node ID after ` -1` and three 12-column components (adjacent negatives need not have whitespace). Match all IDs to the input, include fixed terminals, reject duplicates and nonfinite values, and report every tied maximum with its node ID and position. Check against DAT at output precision.

### CalculiX elastic support checks

- Test a distributed SPRINGA foundation on a known uniaxial solid with transverse freedom before ranking designs. Even in a linear step, a short numerical arm can contaminate printed RF with transverse terms. Compare nodal RF to -k*u, vary only the numerical direction arm, and check force and moment equilibrium at the physical patches. Bilateral spring reactions quantify retention demand, not available preload or friction.

### Checking positive retention

Check a screw head against its seating face **and** its threaded span against the receiving member; a seated head and a fitted shear pin can coexist with a clearance-only bore. For reverse axial loads, trace face normals into the frame: a vertical seam cannot resist axial separation without an actual retention feature. For unilateral friction solves, reject inverted quadratic cells and oscillating stick sets. An independent secant replay can check equilibrium at a converged Coulomb state, not the loading history.

### Actuator reaction path

- Follow the stationary housing to the frame independently of the rotor or rod output. Measure both sides of every adapter on the full assembly, including housing-to-clamp and housing-to-cage pairs not selected by a changed-parts-only check. A positive pad contact can coexist with a floating actuator. A gap can be intentional; verify the actual flange, retention or preload before treating it as a defect or as a load path.

### SolidCraft STEP identity

- For a trimmed loft, prefer `shape.optimalBoundingBox(False)` to `shape.BoundBox` when matching native and STEP parts. OCC's default bound may enclose the untrimmed surface. Cross-check volume and require one-to-one matching; export order and generated labels are not stable IDs.

### STEP split fillet surfaces

Validate an exported fillet by grouping cylindrical patches on the same axis and radius, then checking their summed angle and axial span against the design. A STEP seam may split one quarter-round into two trimmed faces. Verify both corner centers independently; neither face count alone nor combined area across both corners proves the intended radii.

### SolidCraft vent cuts

- Probe each intended vent on matched before/after STEP panels. Span the full target wall along the cutter axis with `ray = Part.makeLine(start, end)`; require `before.common(ray).Length > tol` and `after.common(ray).Length <= tol`. Zero on both means the ray missed stock, often through an existing port. Record panel, center and both lengths; exclude mounting reliefs. Cross-check panel volume and face changes after reopening, since aggregate removal can mask a missed cut. A clear centerline proves neither full aperture width nor airflow.

### SolidCraft interference fits

Check diameter deltas on the free-state export and require the exact intended overlap pairs. On a separate in-memory copy, conform just the mating diameters and test unintended collisions; never export the conformed parts for printing. For variable seating depth sweep bearing width and measure cap span, remaining socket depth and lip contact. Two planar selections in `inspect.measure` return scalar `distance_mm` and scalar `min`, not a nested object. Recheck inner lip toolpaths layer by layer: a clean slicer warning list can still hide a floating circular wall.

### SolidCraft circular contact and sections

- Locate the intended bearing land on the reopened STEP, not the highest point of a rounded ear. For nominal face seating require negligible gap and overlap plus positive shared area on that land. Edge tangency cannot establish face support, and face support does not prove fastening or preload. Preserve disconnected candidates even when native interference is zero. Use the named seating-pair recipe in the `eng-evidence-validation` skill’s CAD measurement reference for the OCC filter and controls.

For nominal roller engagement use `inspect.measure` face centers and radii on the reopened, driven model. Compute internal tangency as `seat_radius - roller_radius - center_distance`, checking the contact angle lies on the actual seat arc. `inspect.clearance` alone can report a small gap at exact tangency; keep it for neighbor screening and report the distinction. For a front-view shaft section check which half remains: `--section y=0.02,flip` exposes the cut when the default half hides it. Confirm internal details and hatching, not just a successful snapshot.

### Transfer display poses to SolidCraft

1. Before splitting a skinned mesh by bone, verify each vertex has one full-weight influence and every triangle belongs to one group. Otherwise assigning faces by their first vertex can distort the pose. Bake the requested poses in a common frame and scale; import each named group with `file.insert_mesh` so panels remain selectable.
2. For name-only placeholders, use `component.create` with `parent: "root"` and `activate: false`. This keeps subsequent imports out of the placeholder. An empty component records neither reserved space nor a mounting interface.
3. Reopen each saved pose with `solidcraft-cli run inspect.json --in pose.sc --results`, where the inspection script calls `component.list` (compact) and `joint.list`. Check group names and require zero bodies, features and children for each empty placeholder. Report actual joints and motion links separately from meshes named `LINK`: two endpoint snapshots show appearance, not a connected or collision-free return path.

### Build and hand off an articulated contact assembly

1. Name the link that owns each pad, seal and pin before placing it. Define which parts must follow a representative joint and which neighbor must stay still. Trace the passive load path separately from any vacuum or actuator force.
2. Reopen the named STEP solids before setting joints. Check both overlap (`a.common(b).Volume`) and nearest surface distance (`a.distToShape(b)[0]`); two nearly tangent lips can have zero overlap but no room to deform. Record the limiting pair and unloaded gap. If seal diameter is fixed, try staggering centers before shrinking the cups. Use a virtual cylinder through each straight air port and a section through the load-bearing land, away from its grooves, to measure the actual recess. An open bore and a nominal gap do not establish flow under compression.
3. In SolidCraft, import the parts with `file.insert_step`, attach fixed accessories to their owner with `joint.as_built` (`rigid`), then define each `revolute` joint at its pivot with the intended axis and limits. Save the `.sc`, reopen it, and compare `component.list` transforms before and after `joint.drive`. In compact output, require the named occurrence to exist, then treat an omitted `transform` as the identity matrix; an unmoved neighbor can legitimately have no transform field. Check the requested angle, that the moving link actually moved, that its attachment kept its relative pose, and that the selected stationary neighbor did not move. A joint count or `moved: true` alone cannot detect a pad attached to the wrong link.
4. Show the baseline and the reopened candidate side by side using the same camera target, orientation, distance and image dimensions. For small working features, add a separately labeled close-up rather than enlarging only the candidate. Show the contact face when the working features are hidden from above. Provide the native jointed assembly for motion and the neutral STEP for interchange; state exactly which poses were checked rather than implying continuous clearance.

## 2. Ground parts in compact facts, not whole datasheets

Write one part card per non-trivial component from `templates/part-card.yaml`: pin roles, absolute and recommended limits, required external parts, isolation boundaries, package and footprint, and lifecycle or stock with the date checked. PCBSchemaGen's knowledge graph reduced per-IC context from about 16k tokens to about 300 with this kind of structure. Cite the datasheet page for every value. Treat footprints generated from a PDF as unverified until checked against the land pattern drawing. A part an agent suggests as a replacement can itself be discontinued; check status before recommending adoption. If availability is not established, label it UNKNOWN and retain the part as a research candidate rather than a selected BOM item.

For batteries, identify the exact cell/pack variant from the product page and original drawing, not a model-number size code. Use maximum finished protected-pack dimensions; keep cell ratings separate from protection-circuit ratings, and do not turn an unspecified maximum C-rate into a guaranteed continuous or pulse profile. Compare charger tolerance corners with the pack limits and the charger's guaranteed operating range before adopting the combination. Follow `references/battery-pack-selection.md` for the source-to-selection workflow.

### Replace a development board without losing product functions

1. Distinguish a bare IC, solder-down RF module and development board by exact part and land pattern. Trace what leaves with the old board: regulator, flash, oscillator, antenna, reset/straps, debug transport and pairing UI. Map each required function to a physical replacement and its firmware consumer before freezing the layout. Do not silently downgrade authenticated pairing when the display disappears.
2. Apply the correction to the revision and drawing the user identified. If revision policy requires a successor, explicitly name what it supersedes and what remains unchanged. Remove the rejected option from the active generator, schematic, PCB and assembly choices, including dedicated jumpers, lands and obsolete branches. DNP and hidden models leave copper on the board. Keep historical files out of the current package.
3. Reopen the deliverable with `pcbnew.LoadBoard`, enumerate `GetFootprints()` by reference, value and `GetFPIDAsString()`, and check actual pad geometry and nets. Require the intended replacement count and zero rejected mounting patterns, even under renamed references. Render both faces with `kicad-cli pcb render --side top -o top.png board.kicad_pcb` and its bottom equivalent. Inspect the final drawing and preview for stale options and mark the replacement. A clean successor does not establish that a named predecessor was edited.
4. Check the connector's actual contacts and pad nets before choosing a debug path; a charging connector may have no data contacts. Trace data, return, target-voltage sense, reset and boot access separately through the assembled fixture. State what remains accessible under the production security configuration, not just on a development unit.
5. On ESP Rust ports using `esp_app_desc!()`, check the pinned macro's source for the project name (often `CARGO_PKG_NAME`, not the bin or lib name). Exercise the same OTA sender on a header fixture derived from that package and on wrong-name/chip controls, then separately check the real signed app. A RAM fixture rejected by the guard cannot detect a sender that rejects every valid build.
6. Check the new target and flash geometry against the built artifact. Follow `references/reviewer-checklist.md` for debug and OTA. Report mounting correction and operation separately: trace a representative input through the actual board interfaces and device firmware to its output. Name the first unverified link. A synthetic report generated on a host does not establish sensor acquisition or delivery to a paired device.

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

### PCB intent, quality and downstream review

For a PCB candidate, store the agreed intent beside the design using `templates/design-spec.json`; compare part counts, array pitch, labels and redundant routing as well as ERC/DRC. Run the commands in `references/pcb-quality-gate.md` from this skill's directory with a Python interpreter that can import `pcbnew`. `scripts/gate.py` combines quality findings and supplied ERC/DRC reports; `scripts/pcb_net_diff.py` retains before/after net-role and joint-regression ownership. These are complementary checks, not alternative verdict authorities.

Before relying on a gate, qualify it with known-answer cases on the actual KiCad runtime. Match the Python minor-version ABI to the installed pcbnew binary; a successful import or version query can precede a crash on object/string conversion. Follow the runtime qualification procedure in `references/pcb-quality-gate.md`, then run unchanged bad/good fixtures and aggregation of real engine reports. This smoke does not qualify unsupported schemas or all quality metrics. See the reference's implementation limits: a JSON verdict does not prove unimplemented spec fields or unsupported report schemas were checked. Keep absent or unsupported checks NOT_RUN/BLOCKED rather than inheriting an `ok`.

After deterministic checks, use `references/reviewer-checklist.md` in a fresh review session for connector access, assembly, usability, test access, power and field risks; require located evidence. Use `references/fab-bom-outputs.md` for current fab capability, BOM lifecycle and source-bound export checks. These checks prepare a decision; they do not authorize substitutions, ordering or energization.

One writer owns each board/schematic, and exactly one system owns its design revision. Use `references/workbench-kicad.md` when KiCad, BoardRepo or Backplane share a workflow. Native engine/API generation remains preferred; disclosure of a file-edit fallback does not override the project's approved representation.

## 4. Judge progress with joint metrics

Track a vector per board, not one number: unconnected items, DRC violations by type, role-rule failures, critical net lengths, via count, and schematic parity. A change that lowers DRC violations while raising unconnected items (for example 143 to 64 violations while unrouted nets went 6 to 13) is a regression bought by giving up routes. `pcb_net_diff.py before after --drc before.json after.json` prints this warning.

For mechanical work, judge by the stated requirements (stress margin, deflection, modes, clearance, mass), not by shape resemblance. Renders hide mass and interference errors; use solver checks for those. Keep scoped allocation checks, whole-assembly fit, native electrical checks, manufacturing readiness, and physical validation as separate claims. Valid solids, replayed metadata, or a passing envelope test do not establish a working product.

Do not count repeated checks of an unchanged failed baseline, new reports, or repackaged HOLD archives as design progress. Use the located failure to choose the next circuit, placement, interface, or mechanical change; preserve the old evidence without making preservation a ban on redesign.

In an envelope-constrained product (humanoid, android, consumer device), the deliverable is a first design candidate that fits the user's final outline and can be shown to work. A growing table of verdicts on a baseline already known not to fit is not that deliverable. Once packing or envelope checks show the baseline cannot fit, finish and commit the simulation batch already running. Then put the effort into candidate versions inside the outline, and run fit, ROM, mass and dynamics checks on those candidates. Reserve skin and cushioning first and place parts in what remains. Do not adopt a layout that grows the outline. Model unresolved component choices (actuator count, rating, smaller part) as parallel candidates. Ask for approval only to adopt a part change, and bring dimensions, torque, mass and fit as evidence; keep designing while the approval is pending.

### Route tendons, cables and hoses inside an articulated envelope

1. Start inside the requested outline. Reopen the native assembly, mark the inlet and the moving link that owns each endpoint, and reserve the existing fluid passages and other keepouts. Use the inner skin surface where available. If only part sections exist, label their section-by-section convex hull as a search boundary, not a measured skin; a port bore likewise does not reserve its upstream fitting or hose. Keep an external actuator rig as a labeled comparison, not the proposed layout.
2. Use a cross-section to find room, then trace **every branch simultaneously from its named inlet to its named endpoint**. If simple curves fail, try a different branching order or intermediate guide station before declaring no route. Sweep the actual outer diameter along each complete path, including corners; reopen the STEP and check surface distance as well as overlap against original solids, keepouts, other branches and nonadjacent return segments.
3. Show the candidate as soon as the paths exist: overlay numbered routes on the native plan, mark the cut on that plan, and show the matching CAD section at equal axis scale. Add a labeled enlargement of the limiting pair. Distinguish a wire gauge, a proposed guide location and a mounted part in the legend so the user can steer before detailed hardware work.
4. Sweep neighboring joints **independently** with guides and anchors assigned to their owning links. Record the tightest pair and both angles; a synchronized sweep can miss the pinch. For a tendon, also check the sign of the moment arm around the hinge over travel. Report sampled gaps as sampled unless the maximum motion between samples is bounded. A taut straight-span result does not cover a released cable.
5. Replace point guides and anchors with full-size envelope probes before declaring hardware fit. Recheck both the neighboring branch and the outer boundary on the **same** candidate after moving a guide; a change that clears one can breach the other. A probe separated from its owning link still needs a load-bearing attachment. Report internal route found, terminal hardware fit, and force transmission/release as separate results; prescribed distal tensions do not demonstrate that a common actuator supplies them.

Concept renders and multiview packages from the user fix the arrangement: which parts go front or rear, cover splits, cell layout. They are not dimensions, clearances or strength evidence; check for a manifest flag such as `cad_verified=false`. Record each input's sha256. Note any embedded file that is byte-identical to an existing input rather than treating it as a new revision.

## 5. Make sure the automation actually ran

Before analyzing results, confirm the generator ran on the current input: output timestamp or hash changed, exit status zero, log shows the expected steps. Stale output from an earlier run looks like a valid result. Before declaring "no room" or "infeasible", re-measure the real geometry.

On a shared workstation, size simulation and CAD jobs to memory, not to core count. An out-of-memory kill takes the gateway, agent and tunnels with it.
- Run Isaac or other GPU physics one instance at a time, inside a capped scope: `systemd-run --user --scope -p MemoryHigh=... -p MemoryMax=... -p MemorySwapMax=0`.
- Do not run a MuJoCo or FMU process pool beside it, and do not overlap large CAD boolean or meshing jobs with simulation.
- Before starting a pool, read `free -m` available. Use at most available / (measured peak RSS per worker x 1.5) workers, capped near 8, with `maxtasksperchild=1`. Record each job's peak RSS so the next sizing uses a measurement.

Commit long-running verification work in meaningful units while it runs. Leaving hours of scripts, protocols and results uncommitted makes the remote state misleading to anyone checking it.

## 6. Plan mechanical designs before code

Write a short blueprint first: parts, interfaces, load paths, and the acceptance claims with numbers. Ground the stack in actual component bodies, underside parts, solder fillets, USB/display access, connector mating height, board thickness, leads, and assembly tolerances. Keep mounting gap, pin pitch, and exposed pin length distinct. Do not compress a reference model or silently thin its carrier to make an envelope pass; regenerate an explicitly changed mounting model and retain the unresolved physical dimensions.

For a board split, carry every source reference, value, pad, and net into a machine-checkable per-board inventory and derive the interboard pin table from actual cross-board nets. Include power, returns, controls, and cable terminations, not just the obvious data bus. Require per-part face/XY/rotation proposals before treating allocation boxes as a PCB layout. Screen the stack **before routing**:

1. Register both boards in one assembly frame, including mating rotations and cutouts. For a trim-only test, slide one common candidate outline over both faces of each board; independently optimized face windows cannot describe one cut. Report PCB area reduction separately from the installed span including antenna and connector overhangs.
2. Using the minimum board-to-board gap, first check each inward-facing part against the opposite board material, even where that board has no components. Then screen overlapping opposing bodies with `margin = gap_min - height_A_max - height_B_max - required_clearance`. Use mounted heights from seating planes; report nominal-only values as provisional. Exclude intentional mating geometry from the simple sum and verify it against the coupled drawing. Courtyard overlap identifies pairs for solid inspection, not proven body collision.
3. Budget the outward faces, enclosure, display, protected pack, attachment and tolerances at the sections they occupy. Label an additive full-layer estimate as a scenario, not a minimum achievable thickness. Report the limiting references, signed margin and omitted geometry. Resolve hard conflicts by changing placement, cutouts or interface candidates before detailed routing; a failed allocation does not disprove other architectures.

Before assigning a connector pin table, inspect the exact drawing's retention/contact notes. Count electrically usable contacts from the drawing, not the nominal position count or the number of copper pads; retention features may be separate or consume positions. Do not equate 'not energized' with verified open-circuit continuity. Keep draft row positions distinct from manufacturer/native pad numbers until the coupled face/rotation crosswalk is verified. Retain conflicting document revisions and distinguish nominal stack options from a toleranced maximum finished mating height.

Then code. Keep geometry simple enough to mesh; over-detailed features break FEA. First-shot design and repair from feedback are different skills: if repairs stall, give more quantitative feedback (margins, load case, location) instead of more reasoning budget.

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
| `references/pcb-quality-gate.md` | PCB intent gate commands, thresholds and implementation limits |
| `scripts/pcb_quality.py`, `scripts/gate.py`, `scripts/make_fixtures.py` | Bundled PCB metrics, report aggregation and runtime qualification fixtures; require pcbnew |
| `templates/design-spec.json` | Example PCB intent; adapt to approved requirements, not a pre-approved design |
| `references/reviewer-checklist.md`, `references/fab-bom-outputs.md` | Independent review and manufacturing handoff checks |
| `references/workbench-kicad.md` | Single-writer, version ownership and KiCad/BoardRepo/Backplane boundaries |
| `references/scan-fitted-printed-parts.md` | Printed brackets and clamps fitted to a photogrammetry scan: calibration, measurement, generator, fit verification |
| `references/solidcraft-cli-assembly-edits.md` | Scripted SolidCraft assembly edits: command order, CLI traps, placing user-made and purchased parts, chain clearance, renders |
| `scripts/solidcraft_interference_diff.py` | Named-pair interference comparison between two `.sc` files; needs `solidcraft-cli` |
| `references/turned-splined-shafts.md` | Axles and splined shafts from listings: source tagging, length changes, SolidCraft spline/thread/drawing steps, cutter runout check |
| `references/printed-part-fea.md` | Load-case FEA for printed brackets (gmsh C3D10 + CalculiX): load derivation, bolt and contact BCs, across/in-layer stress, T-nut limits, material choice |

## Sources

- Zou et al., "PCBSchemaGen: Constraint-Guided Schematic Design via LLM for PCBs", arXiv:2602.00510 (2026): code-first SKiDL, knowledge graph per IC, staged verification, located feedback, subcircuit reuse.
- edgelog.dev, "LLM PCB 라우팅: 사람이 고친 자리에서 배운 것" (2026): DRC versus unrouted trade-off, net roles, rip-up and reroute, technique registry with gui_card and escalation, stale automation.
- Song et al., "PCBWorld: A Benchmark Environment for Engine-Grounded PCB Design Automation", arXiv:2607.05915 (2026): engine-grounded closed-loop routing.
- "Self-Improving CAD Generation Agents with Finite Element Analysis as Feedback", arXiv:2605.17448 (2026): blueprint before code, rich views plus FEA, requirement-based judging.
- KiCad 9 CLI reference and DRC JSON schema (`rc_json_schema.h`): `violations`, `unconnected_items`, `schematic_parity`.
