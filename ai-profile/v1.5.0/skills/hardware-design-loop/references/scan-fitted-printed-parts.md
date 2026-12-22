# Printed holders fitted to a phone scan (Polycam/photogrammetry GLB)

Use when the user supplies a phone scan (GLB/OBJ) of a part, on its mount or alone, and wants a 3D-printable bracket, saddle or clamp made from it in SolidCraft. The scan gives you shape; it does not give you scale, clean surfaces or a known frame.

**Part scanned alone (on a desk, not on its mount).** Check the keyframes first to see what was actually captured. If the mount is absent, the scan only describes the part. Take the mount geometry from the project's vehicle or assembly CAD instead:
- Dump every body bbox with `solidcraft-cli eval inspect.json --in model.sc --json-out bodies.json`, where the script runs `inspect.measure`. Read off the axle, rotor plane, rail and existing placeholders or envelopes near the mount.
- Build the bracket in that model's world frame.
- Check it in place: run the same command script plus `inspect.interference` with `--in model.sc` against the named neighbours.
- Also add a real-size envelope of the part on its seat, and check that envelope for interference. A bracket that clears everything can still put the part into an actuator or controller envelope.
- If the vehicle `.sc` refuses to open with a file-format version error, run `which -a solidcraft-cli`. An older wrapper earlier on PATH can shadow a newer binary.

## Procedure

1. **Parse the mesh yourself.** A GLB is a 12-byte header, a JSON chunk and a BIN chunk. Read accessors and bufferViews with `struct`, `json` and `numpy`; trimesh is not needed. Use mesh 0 only when a second mesh has the same bounds, because it is usually a duplicate texture layer.
2. **Find the part in the scene.** A Polycam capture includes the floor, frame and clutter. Make a top-down max-height map (numpy, then PIL), find the part, then crop. Fit the long axis with PCA on the points above the support height. Build one rigid transform from the raw GLB to a design frame: part axis on world X, part axis at Y=Z=0, Z up. Save it as `p_design = p_glb @ M + b` so the mesh can be re-exported in that frame.
3. **Calibrate the scale from at least two independent references.** Polycam GLB units vary by export. One scan came out at about 394 mm per unit; another was in metres. Never assume either. Candidate references:
   - the product's catalogue length, measured tip to tip on the scan;
   - extrusion width, taken from robust side-face fits (40.0 mm for 40-series profile);
   - a shaft diameter from the spec sheet.
   Accept the scale only when the references agree within about 1%, and record all of them.
   - Polycam Object Capture ZIPs (`keyframes/images/*.heif`) carry metric data per frame: a 256x192 LiDAR depth aux image (uniform Z, byte 0..255 -> z_near..z_far from the depth metadata) and an NSKeyedArchiver `CameraCalibrationData` (intrinsics at 8064x6048, halve for 4032x3024). Decode with `pillow_heif` (`info['depth_images']`). Portrait frames carry `irot`: rotate image and depth back to sensor landscape before using the intrinsics. Table-plane RANSAC on the depth gives object heights to ~0.5 mm when the frame's depth step (z_far-z_near)/255 is small.
   - These depth maps do not reliably resolve small features. The centre spacing of two small caliper mount holes measured from single frames scattered from 61 to 116 mm:
     - Coarse depth steps spoil the plate depth.
     - A dark part against a light desk does the same.
     - Through-holes give the depth of the background behind them.
   - Only the frame whose plate was nearly face-on (ellipse minor/major above about 0.8) landed within 1% of the later caliper value. Nothing in the data tells you in advance which frame is right, so use it as a cross-check, not a measurement.
   - SIFT+PnP between frames fails on a textureless desk with a black part.
   - Ask for ruler or caliper values for hole patterns and other small interface features. Until they arrive, keep those values as script parameters marked UNMEASURED; do not bake them into the geometry.
   - **Ask for every interface value in one request**, and make it easy to answer:
     - Number each value.
     - Name it as a from-to distance, for example "mount-plate face to pad-gap centre".
     - Show it on an annotated keyframe crop with circles and a labelled line.
     - Ask the user to reply in the same numbering.
   - Users answer with a bare numbered list. If the request and the reply are numbered differently, map the numbers back with a single multiple-choice question; do not guess.
   - For a brake caliper the set is:
     - hole centre spacing;
     - hole thread or diameter;
     - mount-plate thickness;
     - plate face to pad-gap centre;
     - hole line to pad outer edge;
     - rotor OD and thickness.
   - Leaving out the radial value (hole line to pad outer edge) costs a second round trip.
4. **Measure in sections, not from renders.** At each station along the axis:
   - Fit a circle robustly: algebraic fit, then trim the worst points over several iterations.
   - Take the per-angle-band 90-92nd percentile radius of the upper and side surfaces. Discard the lower half, because the scan fuses the part's underside into whatever it rests on.
   - Apply a +-1 mm max filter so the cut never undercuts a local bump.
   - Mount faces: take their x-edges from robust percentiles per y-bin, and the top Z from the flat area away from the T-slot.
   - Keepouts: map the occupancy beside, under and above each mount. That includes pinion or valve housings, legs and supports under the bar, and lobes hanging off the part. Dump these numbers to `data/scan_fit.json`.
   - Never leave a scan lobe as "unknown". Identify it from the seller photos (step 4b) before deciding whether the bracket may touch it.
4b. **Mine the seller listings for features, not drawings.** Generic marketplace parts (go-kart racks, motor mounts) almost never have a public dimensioned drawing. Usually the only numbers are the one dimension diagram the user already has. The photos still show detail features the scan blurs: boot strap clamps (ratchet head and tail), drilled holes, a single rib versus a double rib, adjuster plugs.
   - Search the brand plus the length, and the same text in Chinese.
   - Collect the image URLs in the browser:
     - Amazon: match `"hiRes":"(https://[^"]+)"` in the page HTML.
     - AliExpress: match `/kf/<id>.(jpg|png)` from `img.currentSrc` after scrolling.
   - Download the images with `curl -A Mozilla/5.0`. Tile them into a grid and let vision name which tiles carry dimensions or details. Text listings give at most the overall length, thread (M10) and spline count (30T).
   - Keep the useful photos in `ref/online/` with a README listing each source and what it contributed, then delete the rest.
   - Cross-check the photos with scan circle fits at stations along the axis. Tell the user plainly when no drawing exists rather than presenting photo-derived values as a drawing.
5. **Generate the CAD from one parametric script.** Use `make_<part>.py` to read the fit JSON, emit a SolidCraft command script, run `solidcraft-cli run script.json --results --save out/x.sc`, export STL and 3MF, and assert on the measured result. The asserts should check that every body is closed, that the expected body set exists, and that the volume dropped by a believable amount (a missed cut leaves it unchanged). Keep every dimension as a named constant at the top so a refit is a one-line change.
6. **Make the cradle by revolving the measured envelope.** Simplify the envelope with Douglas-Peucker to about 0.2 mm, add the clearance (start at 0.3 mm), then `solid.revolve` it as a cut. A raised collar or ring then sits in its own groove, which locates the part axially for free.
   - Put the part axis on world X. Sketch on a plane with `origin [0,0,0]`, `x_dir [1,0,0]`, `y_dir [0,0,1]`, close the profile along y=0, and pass `axis: "x"`. An offset axis origin or sketch plane makes revolve fail with "the profile crosses the revolve axis", even though the profile looks valid. Raise the mount (a lift constant) rather than moving the axis.
   - At least one cradle must wrap both groove walls of a collar to keep axial location. Before trimming a cradle end for a keepout, check that some other cradle still wraps both walls.
7. **Verify against the scan, not by eye.**
   - Write `verify_fit.py`. Crop the scan to the part, export it in the design frame (`ref/<part>_only.stl`), and count scan vertices inside each printed body with a generalized winding number. Also report penetration depth and the minimum gap to every keepout.
   - Split the test into bands; never simply drop the underside.
     - Clean upper and side surfaces: count every vertex.
     - The band from about 0.7 mm above the mount top up to about Z -12: count only points that stand out from the fitted tube (r > tube + 2 mm). Cluster them by x and angle. Below Z -12 the scan fuses webbing into the mount top, but this band is also where real hardware hides, such as boot strap-clamp heads. Dropping it once hid a 55-point collision that would have stopped the part from seating.
     - Name each cluster from the seller photos. Add a real feature as a keepout with its own gap in `verify_fit.py`.
   - Treat 1 mm or less over a handful of vertices as scan noise.
   - Then probe 6 to 14 named points per body (tunnel centre, groove, insert hole, wall beside the hole, counterbore, and so on), each with its expected inside or outside answer, and require zero mismatches.
7b. **1:1 interface coupons.** Intersect a fresh copy of the native solid with a box per interface. Save CAD/STEP in assembly coordinates and only then rigidly move for STL. Re-open the STEP, match each bore axis, centre, depth and diameter to the parent, and check that the coupon minus parent has negligible volume. For perpendicular holes report the offset along the rail, not a fictitious pitch. Verify the three-dimensional placement in the exported 3MF as well as slicer warnings. Separate coupons cannot check alignment across the removed spans. For a specified offset make a single gauge that touches both reference faces and keep the assembly keepout separate. Reopen each STL and project in CAD. When a mesh imports as one non-planar face, extract its transformed triangles, select opposite coplanar patches by normal, location and area, and measure perpendicular distance. In a common frame overlay the exported mesh with the source STEP, compare seating planes and rim fits at both ends of each through-hole to actual cylindrical surfaces. Report model tolerances separately from print fit. When Gmsh OCC intersect returns no new face for fully contained coplanar rectangles, check the output map, actual plane normals and distance. Only after verifying four straight edges and area equality with the axis-aligned rectangle, compute common area from overlapped vertex intervals; empty output alone does not establish separation. After OCC synchronization, read vertex coordinates with `gmsh.model.getValue(0, tag, [])`; `occ.getCenterOfMass(0, tag)` can report the origin for every point regardless of location.
8. **Slice before calling it printable.** `bambu-studio --arrange 1 --slice 0 --outputdir <dir> a.stl b.stl ...` runs headless; a "Wayland: Failed to connect" log line is harmless.
   - Read `result.json`: `return_code`, `error_string`, plus `warning_message` per plate, for example "floating cantilever" when a part is lying the wrong way.
   - Reorient by permuting axes in the STL, for example `T[..., [1, 2, 0]]` stands a part on its end face. Re-slice and require an empty warning.
   - Without `--load-settings` the slice uses a bare PLA / 0.4 mm default; say so. For a quick printability check, delete the slice output afterwards.
8b. **Prepare a print-ready plate when the user asks to print.**
   - For X2D PC, choose a plate actually supported by the flattened filament profile and installed on the printer. The CLI can silently default to Cool Plate (PC temperature 0, error -61). Set `curr_bed_type` in the process profile, e.g. `Textured PEI Plate`, and verify `Metadata/project_settings.config` in the exported plate. At 100% infill even a requested rectilinear pattern can fail validation with a cubic default; inspect the effective profile, and do not silently lower required infill.
   - Recall the user's printer from memory (Hindsight) rather than asking; this user prints on a Bambu Lab X2D, 0.4 mm nozzle by default. System profiles live in the install's `resources/profiles/BBL/{machine,process,filament}/`. For a fit test use Bambu PLA Basic + `0.20mm Standard @BBL X2D`; slice the engineering material (PA6-GF, PC) separately, because its shrinkage eats the clearance.
   - Flatten each system profile before `--load-settings` / `--load-filaments`: follow its `inherits` chain within the same subfolder, merge child over parent, drop `inherits`, and set `from: system`, `instantiation: true`. Raw leaf files leave inherited keys unresolved:
     - The filament goes missing, so `result.json` reports 0 g and an empty `filament_id`.
     - `printable_area` and `printable_height` are lost too. The CLI then falls back to a 200x200x100 volume, which a part taller than 100 mm overflows; the slice fails with "Nothing to be sliced" and `return_code -50`, whatever `--arrange` is set to.
     - Check the `print_volume` line in the `--debug 4` log.
   - When the generator works in a vehicle or assembly frame, also export a print-oriented STL from the same script. Rotate the seat face onto the bed, translate it into the bed, and assert that the bbox min z = 0 and that x and y fit the plate. An STL in the assembly frame sits off the bed.
   - Reopen the unsliced project and slice it without the external profiles to verify portability. If X2D returns `No valid nozzle found`, compare `extruder_nozzle_*` in `Metadata/project_settings.config` against the successful slice of those same STLs with the same printer profile. For a CLI export that dropped the second slot, carry only those resolved nozzle fields into the project, never G-code. Re-slice and match all object positions, printer, material and support settings.
   - Pass `--export-3mf` a bare filename. The CLI joins it to `--outputdir`, so an absolute path fails with "Unable to open the file ... .3mf.tmp" and `return_code -13`, even though the G-code was produced.
   - Use `--orient 0` so the CLI keeps your chosen orientation. Put the upright STLs and the sliced `.gcode.3mf` in the project's `print/` folder and deliver the 3MF. Report layers, top Z, time and grams from `result.json` and the G-code header.
   - Preview from the real toolpath: read `Metadata/plate_1.gcode` out of the 3MF, track the layer height from `; Z_HEIGHT:` lines (not `;Z:`), draw extruding G1 moves with PIL (iso plus top view with the plate outline), and have vision confirm every part is on the plate with no overlaps.
9. **Show the result.** Make one composite image: the assembly with the scan and translucent bars, an exploded view, and sections through the tie path and the fastener axis. A vision model cannot resolve 2 to 6 mm features in a full-assembly frame. Hide the other bracket (`--body X:opacity=0`), crop renders to their content before tiling, and treat the probes, not the picture, as the evidence for small features.
   - Exploded view: a one-command script `solid.move {bodies, translate}` passed to `solidcraft-cli snapshot script.json --in model.sc`.
   - Sections: use `--section "x=<v>"` with `--view left|right`. A custom `--camera` aimed at the plane can render without hatching. Aim fastener sections a fraction of a millimetre off the hole axis (for example x=50.3) and confirm with vision that the holes are cut.

## Design rules for printed mounts on extrusion

- **Positive capture.** When the actuator that drives the part is mounted on the frame, its reaction torque alternately lifts one mount and loads the other, at roughly torque divided by the mount spacing. A strap or tie over a round tube slackens and creeps into the plastic, which shows up as steering lash or controller deadband. Default to a split clamp with a cap. Keep ties as backup. Ask where the motor sits before deciding ties alone are enough.
- **Split clamp.**
  - Put the split on the part axis. Revolve the same envelope through the base and the cap so both halves locate the collar.
  - Leave a cap-to-base gap of at least the total vertical clearance (`2*CLEAR + ~1 mm`). Otherwise the faces bottom out before the part is clamped. Tell the user to stop tightening once the part is held.
  - Put fasteners in the block beside the collar groove. Check the wall to the groove at the widest collar radius, not at the tube radius.
- **Heat-set inserts** (M3 x 5.7, ruthex or CNC Kitchen):
  - Hole 4.0 mm diameter, at least 6.7 mm deep (use 8 mm).
  - Wall at least 1.6 mm.
  - Screw holes in the cap: 3.4 mm clearance, 6.5 mm counterbore for an ISO 4762 head. Size the screw length so it enters the insert hole by about 6 mm.
  - Check printed holes with a small test ladder, because they shrink.
- **Stainless ball-lock ties** (4.6 mm wide, 0.2 to 0.25 mm thick):
  - Use 6 x 2 mm slots and 1 mm guide grooves.
  - Compute each loop length and compare it with the tie's maximum bundle perimeter. A 270 mm tie closes to about 80 mm diameter, about 250 mm perimeter.
  - Route rack ties through a tunnel under the cradle and up side channels. Route bar ties over wing grooves, away from supports under the bar.
- **One part design for repeated mounts.** If the scanned part has two identical features (collars on a rack), do not let the mounts' current scan positions give two different brackets. Users read a symmetric-looking part with different brackets as an error. The scan positions of the mount bars are often arbitrary, so ask early whether the mounts can move. If they can, design one bracket and relocate the mounts to it:
  - Find each feature's centre as the x where the envelope is mirror-symmetric. Minimise `rms(E(c+u) - E(c-u))` over u from 0 to about 12 mm. The peak or the excess centroid is biased by neighbouring boots or housings.
  - Confirm the features are the same casting by aligning the two envelopes, with an rms under about 0.5 mm.
  - Lay the part out in `u` = distance from the feature centre toward the part centre, with a per-side sign, and use the larger of the two envelopes at each u.
  - Make the part symmetric in Y, so the second copy is the first turned 180 degrees about Z. Then the user prints two of the same.
  - Give the user the new mount position in measurable terms (bar centre to bar centre), and name which mount moves and by how much.
  - Each bracket should wrap its feature's inboard wall, so the pair locates the part both ways axially.
  - Self-check that the copies are identical. Centre both meshes, rotate one 180 degrees, sample about 4000 points in the bbox, and compare winding-number inside/outside; require 0 to 1 disagreements. `scipy` may be missing, so do not depend on KD-trees.
  - Moving a mount brings new neighbours into range, for example a pinion housing bulging below the old bar top. Re-map the occupancy under and beside the new position before trimming the block ends.
- **Keepouts first.** Trim the bracket where a housing hangs beside the mount face, and keep the actual measured gap at 2 mm or more. That is about two times the scan error.
  - Measure the gap to the housing only: drop scan points within the tube radius (for example r > tube + 2.5) from the keepout mask. A box mask around the housing also catches the tube the bracket legitimately cradles, which reports a fake 0.2 mm gap.
- **Boot clamps move.** Strap-clamp heads on rubber boots rotate when the boot is reseated. Keep the cradle ends off the boot cuffs, and tell the user which way to turn the clamp heads (up or outward) when fitting. Report any clamp gap under 2 mm as tight.
- **Bolts into the T-slot.** Check the thread on the actual T-nut; neither the extrusion size nor the slot width alone identifies it. Measure frame and caliper bores separately on the reopened STEP. Probe shank, head, seat and driver separately.
- **Pillow-block interference.** A bearing ring omits the long base and its anchors. Include both feet, housing and bolt-head envelopes on the actual rail slot. If only a candidate catalogue housing is known, identify it as a conditional check. A shifted axle requires checking every linked part against the latest assembly, including the rotor against the controller. An edge offset is not a shaft center distance. Reserve the intervening angle bracket and derive the center from the near foot edge plus its measured bore offset. Sweep unknown offsets while keeping that edge fixed. Recheck the exported bar-to-foot distance, shaft and linked parts together. For a supplied pillow-block STEP, locate the planar underside and cylindrical bore directly, transform the complete imported part, then verify the aligned anchor pitch and bore height on the reopened assembly. OCC whole-solid bounding boxes may extend beyond curved trim edges; never derive the foot datum from those bounds. Never borrow a motor hole pitch as a bearing dimension. A solid caliper box cannot validate the pad gap. When a measured rotor differs in thickness from CAD, preserve the actual hub seating face and recompute the mid-plane by adding the signed half-thickness. Check the stock and measured cases separately: keeping the old center can leave the rotor floating.
- **Keep fastener heads reachable.** Behind every bolt hole, leave a straight path along the bolt axis clear of gussets and ribs: socket-head radius plus about 1.5 mm. Place gussets beside the hole or cap their height below the head, and assert this in the generator. A gusset sketched to the web outline will cover a head or a foot counterbore without any interference check noticing.
- **Axial-mount brake caliper brackets** (plate parallel to the rotor):
  - Seat plane = rotor mid-plane minus the measured distance from the plate face to the pad-gap centre. Take the rotor mid-plane from the assembly model even when the model's rotor thickness differs from the real one.
  - Hole-line radius = rotor outer radius minus the measured hole-line-to-pad-outer-edge distance, minus about 1 mm so the pad stays on the rotor.
  - Choose the caliper angle around the axle so that a real-size caliper envelope clears the actuator and controller envelopes. Keep the web at least the hub-barrel radius plus 5 mm from the axle.
  - Caliper holes that are tapped M6 take 6.6 mm clearance holes in the bracket. Report the bolt length as open until the caliper plate thickness is measured.
  - **Clamp the extrusion on two faces.** A foot bolted only to the rail's top slot peels off under the caliper force times the axial offset to the rail.
    - Wrap the rail corner: 2 T-nuts in the top slot plus 2 in the inner-face slot, roughly 100 mm apart. Make the strip and flange share a face, not just an edge.
    - Rise to the seat with a hollow channel (about 8 mm walls) instead of a flat web plus gussets. Leave the back open so the caliper-bolt heads and the hex key stay reachable.
    - Fillet the re-entrant edge where the channel wall meets the flange.
  - A slice pass and zero interference are not a strength result. Run the load-case FEA in `printed-part-fea.md`, and report the safety factor per material before recommending one.
  - Run the in-place interference check `against: "*"` (every body), not a hand-picked list. A wider foot or a strip under the axle reaches bodies the earlier list did not name.
- **Print orientation.**
  - Base: flat face down, so the insert holes are vertical.
  - Half-round cap: on its end face. The cradle walls are then at 45 degrees or less, need no supports, and the layers follow the clamp hoop.
  - Load-bearing bracket: put the main bending stresses in the layer plane. Then check the remaining across-layer tension against the Z strength in the FEA. FDM Z strength is half or less of X-Y.

## Report

Always report these:
- the scale calibration and the references behind it;
- the clean-surface interference numbers;
- the probe count;
- the keepout gaps;
- the tie loop lengths;
- the hardware list (inserts, screws, ties).

Name the unmeasured surfaces, for example the scan underside, and ask for caliper values for the critical diameters. Recommend a test print. If the part binds, the first fix is raising `CLEAR`.

When the user asks why the brackets differ, explain the actual sources: the part's own asymmetry, a different mount offset on each side, side-specific keepouts and scan error. Then offer the one-part design above.

When the user asks whether fit or compatibility is guaranteed, do not say yes. Answer with a table of what was verified against the scan or slicer, and what was not:
- tube and collar diameters, and collar spacing;
- slot size;
- insert brand and hole size;
- material shrinkage, about 0.3 to 0.7% for PA-CF or ASA, which can use up a 0.3 mm clearance.

For each unverified item, give the caliper measurement or test print that settles it.
