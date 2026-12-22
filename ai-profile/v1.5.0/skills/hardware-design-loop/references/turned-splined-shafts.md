# Turned and splined shafts copied or stretched from a listing

Use when the user wants an axle, spindle or other turned part modelled in SolidCraft from a marketplace listing or an existing part, often with one length changed, so a shop can machine it.

## Procedure

1. **Separate what is fixed from what may change.** List the interfaces that must stay (spline seats and their spacing, bearing lands, threads, cotter holes, end lengths) and the plain spans that may absorb the length change. Keep the positive torque path: do not swap a splined seat for a plain shaft with a clamp hub, because it can slip under chain torque.
2. **Read the target assembly before splitting the added length.** Measure the sprocket, brake rotor, caliper, bearing and hub positions in the vehicle `.sc` (`inspect.measure` with `bodies`, read-only, record the SHA-256). Compare them with where the seats land for each split. An equal split per side keeps the original offset but can move the seats off the existing chain line and caliper. Show that conflict before building, not as a closing remark.
   - Ask which side is true when they disagree: the CAD layout or the real machine. If the machine was assembled around the original part, that part's seats are the datum, so move the CAD's sprocket, chain, pinion, motor, rotor and caliper to the seats. Placeholder positions in the `.sc` are not evidence of the build.
   - Compute the seat and spline stations for the original length in the same frame too. A CAD bearing that lands on the original shaft's spline shows that the bearing position was never taken from the real machine; ask for that measurement.
   - An off-centre seat pair makes the shaft direction matter. Ask which way round it is installed.
3. **Mine the listing photos.** Fetch the full-size images and build a table of every printed dimension per length variant.
   - Sellers reuse one photo and only change the numbers, so never scale one variant's length from its pixels.
   - Overall length minus the printed segments gives only the sum of both ends. Label an equal split of that remainder as an assumption.
   - Silhouette width ratios against a printed diameter are good to about 1 mm. They separate a spline from a body, not M26 from M27.
   - Look for the mating hubs as well as the shaft. Seller hub images often print bore, bolt spacing, boss heights and overall length that the shaft listing omits. Two listings giving different bores for one tooth count may be quoting the root and the tip diameter; compare both with the modelled spline and label that reading as an interpretation.
   - Check whether a bolt spacing is diagonal or between adjacent holes before comparing listings (adjacent = diagonal / sqrt 2 for four equal holes).
   - Use a photo of the assembled shaft to decide which side of the hub flange the sprocket and rotor plates sit on. Save the chosen images with a README of item links and printed values, and call them seller dimension images, not drawings.
   - Parts lists for the same vehicle family can suggest thread and nut sizes. That is a similar-part source, not a measurement.
4. **Tag every value by source:** printed on the listing, similar part, photo estimate, or measured. Carry the tag into the drawing (for example `*` on every estimate) and into the parameter comments. When an older note conflicts with the new source, show both and ask for the measurement.
5. **Generate from one parametric script.** One closed half-profile sketch whose points are expressions of named parameters, `solid.revolve` about X, then splines, threads and cross holes. Put the total length in one parameter.
6. **Regression-check against the original.** Rebuild with `--param L=<original length>` and require every printed listing dimension to come back. Then measure the saved file at the new length: bbox, shoulder-plane positions from `model.faces`, closed body, and the reopened STEP.
7. **Check machinability by calculation as well as by tool** (below).
8. **Draw it, look at it, then report.** Give the fit status first: a model with estimated splines or threads is not ready to order. Finish with a short numbered list of what to measure, and offer sending the original shaft and hubs to the shop to match.

## SolidCraft behaviour that costs a rebuild

- `shaft_spline.insert` needs a round face at least as long as `length`. A chamfer drawn in the turned profile shortens that face and the step fails. Leave the end square in the sketch and use the spline's `end_chamfer`.
- `cutter_diameter` on the spline gives a real runout for an open-ended seat. Without it the tooth spaces end square.
- `solid.thread` without `length` can run past a relief onto the next coaxial section. Pass `length`, then confirm each start and end with `model.threads`. Threads are cosmetic by default, so say that the STEP has no thread form and send the drawing with it.
- Place a cotter hole fully inside the full-thread length: hole centre plus or minus radius must clear the end chamfer and the stub. Check a close-up render as well as `inspect.holes`.
- Assign the material before quoting mass; the default density is not steel.
- `solidcraft-cli run` needs a `.json` path or `-` for stdin; shell process substitution is rejected.
- Saving over a `.sc` can leave a `.sc.bak`. Remove it from the delivery folder.

## Machinability

`inspect.machinability` returning zero issues does not clear a spline next to a shoulder, least of all with `shadows_checked: false`. It does not model a hob or disc cutter. Compute the axial room the cutter needs:

`runout = sqrt(R^2 - (R - h)^2)`, with `R` the cutter radius and `h` the shoulder radius minus the spline root radius.

If the relief is shorter than the runout, the hob hits the shoulder. Either widen the relief, if the hub seat allows it, or name a process that fits (gear shaper, or a radial V tool on a 4-axis). For a long slender shaft keep centre holes at both ends and note a steady rest and runout limits. A longer shaft also bends and twists more: calculate it for the stated loads, or state plainly that strength was not checked.

## Printed fit coupons before ordering

When the user owns the hubs and nuts, print short stubs of the shaft side and try them in the real parts.

- Print each spline at several radial offsets (0.0, 0.1, 0.2 mm) and each thread candidate (for example M26 and M27) as its own labelled piece. One piece that jams cannot separate a wrong size from print swell.
- To offset the whole tooth outline by `d` in `shaft_spline.insert` (module 1), use `addendum - d`, `dedendum + d` and `thinning = 2d / cos(pressure_angle)`. `side_clearance` does not change the shaft body; it left the volume identical.
- Threads need `modeled: true`, plus `clearance` of 0.1 to 0.2 mm for FDM. The built-in font has no bold face for `sketch.text`.
- Export with a fine `chord` (0.01), then measure the STL section: tooth count, outside and root diameter, tooth thickness at the pitch circle, thread pitch and hand.
- Check slicer time before handing over. A thinner base, 0.16 mm layers and 10% infill cut one nine-piece plate from 9 h to 3 h.
- A coupon that fits supports tooth count, form and thread size. It does not set machining tolerances or prove strength.

## Drawing in the same file

- Sequence: `drawing.create` (A3 part template, a CJK font for Korean notes), `drawing.view.base` for the whole shaft at a reduced scale, `drawing.view.detail` at 1:1 for the seats and one end, `faces` dimensions for lengths, `drawing.check`, then `drawing.export` to PDF and PNG.
- Between the ends of a cylinder a diameter dimension line is refused. Use `drawing.note.add` anchored to a circular edge, and name the section in the text (body, shoulder, centre), because an arrow on a step edge does not say which diameter it means.
- Rerun the model script before the drawing script, or each run adds another drawing to the `.sc`.
- `drawing.check` does not report notes overlapping leaders. Inspect the PNG after every layout change.
- State on the sheet which values are estimates and that machining waits for measurement. Include spline data (teeth, module, pressure angle, major and minor diameter), thread class and length, relief width and diameter, fits, runout, and whether sizes apply after plating.
