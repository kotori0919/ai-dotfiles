# Load-case FEA for printed brackets (gmsh + CalculiX)

Use this when a printed bracket, clamp or mount carries a real load: brake reaction, motor torque, or a battery under shock. Run it before calling the part "strong enough" and before recommending a material. A slicer pass and zero interference are not strength evidence.

## 1. Derive the load from the system, not a guess

- **Brake caliper bracket.**
  - Disc torque: `T = M * g * a_g * R_tyre`.
  - Caliper force: `F = T / R_pad`. `R_pad` is the pad-outer-edge radius minus half the pad height.
  - Apply `F` along the rotor surface velocity at the pad centroid, on the rotor mid-plane. That puts in the moment from the axial offset between the seat and the pad gap.
  - Run forward and reverse braking. The sign flips which bolts pull and which faces bear, and the governing stress changes with it.
  - Take `M` and the tyre radius from project memory and the assembly model.
  - Use `a_g` = 0.8 as an upper bound. Also give the realistic rear-only limit, about mu x (rear axle share), since braking shifts weight forward. Treat the axle share as an assumption until it is weighed.
- **Explain what the bracket actually carries.** Users often think a mount "holds the vehicle". The frame and axle carry the weight; the bracket carries the reaction set by mass and deceleration. Say so in one line.

## 2. Mesh the real generator output

- Export STEP from the same generator that makes the print STL (`file.export` with `format` taken from `.step`). Write a JSON of the interface coordinates beside it (bolt axes, contact faces, hole centres, seat plane), so the FEA script reads geometry instead of retyping it.
- Mesh with gmsh, second-order tetrahedra (C3D10), `CharacteristicLengthMax` about 3 mm on a 100 to 200 mm part:
  ```
  gmsh m.geo -3 -format inp -o m.inp
  ```
  where `m.geo` is `Merge "part.step"; Mesh.ElementOrder = 2;`.
- Parse `*NODE` and the C3D10 blocks yourself. Rewrite the deck with your own sets.
- **"PLC Error: A segment and a facet intersect" / "No elements in volume".** This means two joined boxes share only an edge, a non-manifold seam. Extend one box so the two share a face, for example run the side flange up through the top strip's thickness, then regenerate.

## 3. Boundary conditions that match bolted extrusion

- **Bolts.** Fix all DOF on a clamp patch of about r = 8 mm around each bolt on the rail-side face, plus the hole wall within the clamped thickness. One `*NSET` per bolt, so `*NODE PRINT ... TOTALS=ONLY` / `RF` gives the force on each bolt. Split it into pull (along the bolt axis) and shear.
- For a two-rail bracket, re-identify each actual slot plane, including the sign of its normal. Check the rail lands and bolt axes on reopened STEP geometry. Test the relocated rotor and caliper against fixed controller and motor envelopes too; bracket-only interference misses those collisions.
- **Rest of the rail-contact faces: compression only.** Check both released-node penetration and active-node force sign. A release-only loop that stops deleting nodes is not sufficient proof of unilateral contact convergence.
  1. Fix the normal DOF.
  2. Solve and read the per-node reactions.
  3. Release nodes whose reaction pulls away from the rail.
  4. Re-solve until none are released. This takes about 12 to 15 iterations; allow 40 and fail loudly if it does not settle.
- Without this contact, every load goes through the bolts and the bending is overstated. With the whole face fixed, the bolts look unloaded.
- **Load.** Apply it through `*COUPLING` + `*DISTRIBUTING` from a reference node at the load point. Couple it to an element-face surface over the bolt-hole walls and seat annuli: select faces whose 6 nodes all lie on the load nodes, using C3D10 face node order S1..S4.
- **Material.** With zero-displacement supports, the stress field and the contact state do not depend on E. One solve per load direction therefore serves every candidate material. Scale displacement by `E_ref / E`.

## 4. Judge stress the way FDM parts fail

- Fix the print orientation in the generator first. The build axis then maps to a world axis.
- Check two stresses:
  - **Across-layer stress:** the normal stress along the build axis. Compare it with the datasheet **Z** tensile strength.
  - **In-layer stress:** the largest principal stress in the layer plane. Compare it with the **X-Y** tensile strength.
- Von Mises against one isotropic strength hides the interlayer failure that usually governs.
- Exclude nodes within about 3 mm of the clamp patches and the coupling surface. Those peaks come from the idealised supports and the point load; the real part does not see them.
- Check whether the worst remaining peak is on a sharp edge. Print the stress decay in 1, 3, 5, 8 and 12 mm rings around the hottest node. A peak that halves within 3 mm is a stress concentrator: fillet that edge (R5) and re-run, rather than thickening the whole part. In one bracket the in-layer peak fell from 163 to 118 MPa this way.
- Solve the final geometry at two or more mesh sizes and compare safety factor, peak location and displacement. Discard a run whose peak stress is many times the others while displacement barely changes: that is a mesh artefact, not a weak part. If the safety factor keeps falling as the mesh gets finer, report the lowest value and say it has not converged.
- When a bracket is far below SF 1, look for windows or reliefs that cut the web between the load and the frame bolts, and remove those first. Then re-solve after each change and reinforce where the peak moves: cheek thickness, gussets on both sides of the corner, another bolt beside the overloaded one. Keep every bolt's tool access clear, and re-solve again if the holes or axle move later.
- Report each load case and material as:
  - safety factor;
  - the deceleration at which SF = 1 (the result is linear in load);
  - maximum displacement;
  - bolt pull and shear.

## 5. Check the fasteners, not only the plastic

- Compare the worst bolt pull with the T-nut's rated slot retention. A Rexroth slot-8 M6 T-nut is rated 4 kN. A slot-10 M8 is rated 6 to 18 kN, depending on the profile.
- Check shear as well as pull. Along the slot only clamp friction resists it, so compare the shear on each bolt with `friction coefficient x preload`; a T-nut can slide long before the plastic fails.
- Compare the maximum displacement with the working clearance at the load point, such as the pad-to-disc gap. A bracket can pass on stress and still let the caliper rub or bind.
- The slot width (8 vs 10) cannot be read from a scan. Ask for it before proposing M8.
- In a rail clamp that wraps two faces, the side-face bolt nearest the load usually takes the pull. Size against that bolt.

## 6. Material choice from datasheets

Quote manufacturer TDS values (dry, X-Y and Z separately) next to the computed stresses. From Bambu Lab TDS:

| | PAHT-CF | PA6-GF |
|---|---|---|
| Tensile X-Y / Z (MPa) | 92 / 47 | 75 / 27 |
| Bending X-Y (MPa) | 125 | 120 |
| E X-Y (MPa) | 3860 | 2850 |
| HDT at 1.8 MPa | 170 C | 158 C |
| Saturated water absorption | 0.88 % | 2.56 % |

The Z strength usually decides. For outdoor parts, also weigh the wet-state loss: Bambu states 12 to 18 % for PAHT-CF. Refresh these values with a web search before quoting them.

## Signed moments and coupling checks

Verify distributed torques with a direct sum of (node - reference) cross force from the serialized load block. Reusing the motion matrix that generated the load misses a transposed rotation block; require +Z rotation at +X to give +Y. Compare master and slave patch centroids and interpolation amplification: independently nearest nodes on opposing faces can form remote, near-collinear patches. Preserve anomalous results and test patch placement sensitivity before attributing concentrated stresses to material failure.

## Checking profile ends

A zero gap can mean contact on a narrow edge strip only. Compare the shared patches on the actual extrusion end with its net end area and intersect a line through the profile center with the assembled solids. Distinguish a recessed motor housing visible through a clamp from a void behind it. Do not infer fastening from either test.

## Checking inferred interfaces

Reopen the frozen STEP and require the mapped BREP hashes used to mesh it; native BOM volume and OCC integration need not have identical rounding. Keep their mismatch list. Measure CAD gaps of constraint pairs separately from mesh node distances. Compare reachability from supports with and without pairs that bridge a gap, and inspect hotspot elements for shared constraint nodes. A disconnected filtered graph identifies reliance on assumed transfers; it does not prove no alternative fastener path exists.

## Whole-assembly coverage

Treat component FE, CAD interference, rigid-link motion and whole-assembly elastic FE as separate evidence. For a complete assembly, match every exported solid to a named BOM row, verify each connected positive-volume mesh individually (curvature sizing for swept lines), and map the actual deck node and element ranges back to that row. Check each locked connection for rigid-motion reproduction including rotations about offset patches; record inferred offsets and their limitations. Validate resultants from nodal loads and gravity against support forces and moments, compare every FRD/DAT displacement and keep each load step separate. A large linear deflection or yield exceedance invalidates literal extrapolation to hardware even when both solver runs agree.

## 7. Report

- For a metal bracket, state assumed alloy, temper, stock thickness and sourced proof strength. Report yield factor from the raw maximum integration-point von Mises stress for every control and redesign; percentile stress is not a substitute. A factor below one invalidates elastic post-yield predictions.
- When a notch dominates, generate and re-open the filleted solid, then solve both sharp and filleted parts at matched resolutions with identical load and support footprints. Check peak migration and distinguish reduced notch stress from reduced global maximum. A zero-radius peak need not converge.

- If SF < 1 at the stated load, say so plainly.
- Give the deceleration the part does survive.
- Offer the levers as a decision: thicker walls or section, a larger fastener (which needs the slot measured), a metal part, or a lower design load (which needs a measurement).
- Tell the user not to load-test with a rider until that decision is made.
- List what the model leaves out:
  - linear isotropic material;
  - voids and infill;
  - fatigue;
  - rail flexibility;
  - wet-state properties;
  - the single print orientation that was checked.
