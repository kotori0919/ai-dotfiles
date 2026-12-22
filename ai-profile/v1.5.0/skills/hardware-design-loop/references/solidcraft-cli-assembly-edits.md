# Editing a SolidCraft assembly with solidcraft-cli

Use when adding user-made parts, purchased parts or brackets to an existing `.sc` vehicle or machine assembly from scripts. The general revise-and-compare rules are in SKILL.md; this file holds the command order and the traps.

## Order of work

1. **Read before asking.** Copy the assembly to a work folder, record the original's SHA-256, and extract `document.json` from the `.sc` (it is a zip) for features, components, joints and parameters. Read parameter comments: they state which dimensions are estimates and what a seat height was derived from.
2. **Ask the open design questions once, before modeling**: which part drives which, what may move, whether stock may be cut, which dimension wins when two conflict.
3. **Write one generator per stage** (Python that emits a command JSON) and always rebuild from the untouched copy: `original -> s1 -> s2`. Editing a stage and rerunning the chain is cheaper than repairing a saved result.
4. Run with `solidcraft-cli run stage.json --in A.sc --param-check strict --results --save B.sc`. Without strict checking an unknown parameter is ignored and the step still succeeds.
5. Compare interference pair by pair against the original with `scripts/solidcraft_interference_diff.py`.
   When revising your own earlier deliverable, first compare the saved file's body boxes with your last build. The user may have edited it since; stop and merge if they differ.
6. Render, look at the picture, then save the deliverable under a new name beside the original. Confirm the original's hash is unchanged. If the user asked for the change in the original file itself, follow "Updating the user's file in place" instead.

`solidcraft-cli commands --id <command>` prints a command's schema. Read it before the first use of each command.

## Updating the user's file in place

1. Prove the script on a work copy first: no joint errors or floating parts, no new interference pairs, no new `unchecked` pairs.
2. Check that the original is not open and its hash still matches the one recorded at the start. Stop if it changed.
3. Build to a temporary folder at the same directory depth, keeping the original file name. Same depth keeps relative links valid, and the root component takes its name from the saved file name, so a temporary name renames the design and `component.rename` does not survive the save.
4. Hash the original again, copy it to a clearly named backup, then move the new file into place. Leave the user's own `.sc.bak` alone.
5. Reopen the final file and compare it with the original: body names, volumes, joints, root name, and only the intended bodies moved. A smaller file is not proof of loss; re-save the original unchanged to see how much the writer alone shrinks it.

## Traps

- **A centred box moves by `center`, not `corner`.** `document.json` stores the position as `corner` even when `centred` is true, but `timeline.edit` refuses `corner` for it.
- **Move a drivetrain as one set.** Drive the sprocket, chain, pinion, motor, rotor, caliper and actuator from shared position parameters, then compare mid-plane coordinates from the bboxes. Then rebuild every bracket designed around the old position, move the revolute joint's origin to the new axis (it does not follow a height parameter), and repeat the alignment, tool-access and strength checks. A stale bracket is unfinished work, not a report footnote. When the axle moves along the frame, check whether the old bracket's bolt faces are now taken by the bearings or their corner brackets; if so, redesign it on a free member instead of shifting it. Report the new wheelbase.
- **Command parameters and stored feature fields have different names.** `solid.move` takes `axis`, while `document.json` stores `rotate_axis`. Copying the stored name gives a move about the default axis.
- **Write angles as strings with a unit (`"26.4 deg"`).** A bare number is degrees in `solid.move` and radians in `occurrence.move` and `component.insert_design`. A wrong unit leaves the body almost unrotated and yields a believable but false interference. Check the bbox of every rotated probe before trusting its result.
- **Linked designs are stored relative to the saved file.** Copying a finished `.sc` to another folder breaks its links. Use `--save` directly into the destination folder, then run `component.links` there and require `found: true` for each link.
- **Link to the user's own file, not to an upload copy.** Compare hashes first; if they match, insert from the user's design folder so later edits propagate.
- **Inserted designs lose their hidden state.** Read `visibility.hidden_bodies` and `hidden_occurrences` in the source document. Hide reference geometry again with `browser.visibility {visible: false, items: ["<body name>"]}`; `items` is a flat list of names. Reference duplicates also pollute the interference list.
- **Inserted occurrences are free (6 dof).** Attach them to the grounded frame with `joint.rigid_group {occurrences: ["Frame:1", "New_Part:1"]}` and check that `joint.list` reports no conflicts.
- **Interference volume is in `volume_mm3`.** Read `unchecked` as well: mesh bodies and failed booleans are not clearances. Faces that touch or overlap by a few microns can also land there; compare their bbox limits and leave about 0.002 mm between them.
- **A linked `.sc` can read as an empty file.** On a Mac folder synced to iCloud, `ls -lO` shows `dataless` for evicted files; their hash is `e3b0c442...` and the insert fails with `EOF while parsing`. Run `brctl download FILE`, wait until `dataless` is gone, then compare hashes. Never save over a file in that state.
- **`solid.pipe` along a 3D sketch needs `path` as well as `path_sketch`.** List the wire ids in creation order (`["w1", "w2", "w3"]` for line, arc, line).

## Placing a user-made part

- Get the mounting face, the direction it points and which side the neighbor passes from a photo of the real installation. Name the profile and face, then compare a render from a similar viewpoint with the photo.
- When replacing a placeholder, reuse its seat (parameters, tray face) if the new part's datum matches, and check that the contact face lands exactly on the support.
- To replace a placeholder bearing with a real pillow block, set the shaft height to `support face + bearing centre height`, compare its bore with the shaft diameter at that station, and delete the old insert and housing. Feed the new height into everything on the shaft. Read dimensions from the supplied file; a similar bearing used in an earlier study can differ in centre height and foot length.
- If a photo implies a frame member sits elsewhere, move the member, and report the distance and that it was scaled from a photo.
- Look for the parts the photo shows but the model lacks (corner brackets, nuts, cables) beside the new part. They take up mounting faces and are invisible to the interference check, so name any likely overlap in the report.

### Read a position from one photo

1. Crop and enlarge the photo with a labeled pixel grid, then read the corners of frame members whose model coordinates are known. Use 15 or more points spread over the image and at different heights.
2. Fit camera rotation, position, focal length, principal point (cropped photos are off-centre) and one radial distortion term with a robust least-squares loss, from several starting positions.
3. Intersect the pixel rays with a known plane (rail top, rail side) to get the part's feet and bolts. Solve a frame member that may have moved as an unknown instead of using it as a reference.
4. Refit with points left out and compare left and right parts. Report the spread as the uncertainty, and say the value came from a photo.
5. Compare the fitted foot length and bolt pitch with the supplied CAD part. A mismatch beyond the uncertainty suggests another size (for example a pillow block one size smaller, with a smaller bore and centre height). Keep the user's file in the model and ask for the marking on the housing.

## Chains and belts

- A thin rod along the pitch line is only a display shape. Check clearance with a box swept along each run using the real plate height and overall width, including the wider heavy-series width.
- Compute runs as tangents between pitch circles. An idler that lifts a run needs a crossed tangent on each side.
- Report clearance to the frame with and without the idler, plus the wrap angle on the small sprocket. Overlap with the engaged sprockets is expected meshing; overlap with anything else is not.

## Fixed-length stock on angle brackets

- If earlier edits trimmed the bars, suppress the trim features in a copy to recover the real length and pose.
- With both ends on hinge brackets, pin-to-pin distance is `bar length + 2 x (mounting face to pin)`. Fix one pin and solve the other by sliding the cross-member, instead of cutting the bar.
- Check the hinge opening at each end. A bracket on the wrong face of a cross-member can open past its range and collide with itself; try the opposite face.
- After sliding a cross-member, check everything that passes near its old and new positions. A small lift along its posts can clear a neighbor without changing any length.

## Check purchased mechanisms on paper first

Before modeling a suspension kit, universal-joint shaft or tie rod, test that it can close with the frame points the user fixed.

Take the arrangement from the user's installation photo first: arm shape, what the damper passes through, which rail and face each pivot bolts to. Take sizes from the listing images. Pivot positions can be estimated by fitting a camera pose to known profile corners in the photo; treat them as estimates and ask for the measurements that would confirm them.

- Double wishbone: listing lengths are usually overall sizes, so subtract the tube radii to get center-to-center values. Then check at ride height that the distance from the lower ball to the upper frame pivot is less than upper arm plus knuckle spacing.
- Shaft with two universal joints: search motor position and direction numerically against the frame boxes, limiting both joint angles and preferring equal angles.

- Tie rod: search the outer ball position for the smallest toe change over wheel travel, then drive the rack through its full range in the assembly and look for interference pairs that are absent at rest.
- Suspension travel: rebuild the hardpoints at several wheel heights (for example +30 and +40 mm) and compare interference pairs with ride height. Report the last clear height and the first contact pair. Derive the spring pitch from the damper length at each pose; a fixed-length spring reports false hits on the top bracket.
- Stance: compare the lowest points of the front and rear tyres and report the pitch angle they imply.

If it cannot close, do not force the geometry or silently move a point the user fixed. Finish the independent work, then give the user the numbers, two workable options with a recommendation, and the measurements that would settle it.

## Renders

`solidcraft-cli snapshot script.json --in B.sc --out x.png --camera '{"target":[..],"yaw":..,"pitch":..,"distance":..}'` runs a script before drawing. For parts buried in an assembly, the script can isolate them: `browser.visibility {visible: true, isolate: true, items: [body names]}`. Add `--body NAME:color=#rrggbb` to highlight the changed parts. Trays and enclosures can hide an entire drivetrain, so isolate it before asking a vision check about alignment, and settle any doubt it raises with bbox numbers. Whole-vehicle views hide a small bracket, so include a close-up of the change in the report.

The camera yaw is easy to get backwards. When comparing with a photo, first match which end of the frame is nearer, and isolate the relevant bodies instead of hiding occurrences one by one: hiding a parent name can leave its child bodies visible.
