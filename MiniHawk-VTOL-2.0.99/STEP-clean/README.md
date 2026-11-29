# MiniHawk STEP files (clean)

Converted from the original MiniHawk STLs with `design/cad/stl2step.py`. Use these instead of the Mesh Mix files in `stl-SourceFiles/STEP Files/`.

## What these files are
- **Flat faces:** flat areas became single flat faces, kept exactly flat even after simplification.
- **Round features are real cylinders (261 in total)**, so you can edit their diameter and use them for Concentric joints in Fusion:
  - **Full holes and pins (83):** this includes holes that end on curved or slanted surfaces (for example the 3 mm holes in the nose) and holes crossed by other holes.
  - **Partial cylinders (178):** slot ends, D-shaped holes, and rounded edges covering at least 85°.

  A feature is only converted if every point lies within 0.002 mm of one fitted cylinder and it has sides of 31° or less. Hex nut traps therefore stay hexagons, and nothing is guessed the way Mesh Mix did. Where a cylinder meets a flat face, the edge is an exact circle or ellipse.
- **Still triangles:**
  - small curved patches in freeform blends,
  - two cylinders that touch each other (the larger one is converted),
  - Nose_B's 7 mm round spar passage (you are cutting it square anyway),
  - most of the 1.8 mm hinge hole in the NoBearing nacelles. MiniHawk's model has it as two bores about 0.008 mm out of line; only the first 0.8 mm is converted.
- **Curved areas** (wing skin, fairings) stay as small flat triangles. There are no tori or splines.
- **Accuracy:** curved areas were simplified, with the shape error measured against the original STL:
  - Tilt mounts, nacelles and other mechanical parts: within **0.03 mm**.
  - Nose, wing, empennage, hatch, fins and winglets: within **0.06 mm**.
  - Both are below one print layer.
- **Checked with a real CAD kernel:** every file was loaded with OpenCascade, the kernel inside KiCad (`design/cad/stepcheck.cpp`):
  - all 38 are single valid solids,
  - the largest gap is 0.0035 mm,
  - volumes match the previous version within 0.3%. True circles remove slightly more than the polygons they replace.

  The previous TiltMount_B and full WingLeft files were **invalid**: the original STLs contain tiny folded-back slivers. These are now repaired by swapping one edge, and no point moves. Not yet opened in Fusion itself.
- **Same coordinates as MiniHawk:** all parts sit in their assembled positions, in mm.
- **Left out:** `Empennage-PrintSupports` (a print aid with gaps in its mesh).

## In Fusion
- **Opening:** use **Upload → .step**, then open the file or **Insert into Current Design**. Units are mm.
- **Editing:** you can sketch on flat faces, Press Pull flat faces, and Combine (Join or Cut) with new bodies.
  - **Converted holes:** select the cylinder and Press Pull to change its diameter.
  - **Faceted holes and curved areas:** these are triangles, so join new geometry onto them rather than trying to fillet them. To make a faceted hole round, use the 3-point-circle + extrude-cut method.
- **Large files:** `Nose` is 26k faces and slow. For the P1S, use the split pieces anyway: `Nose_A` + `Nose_B`, and `WingLeft_A` + `WingLeft_B`.
- **Tail bridge:** use **`MH7_Empennage-Full`**, which is both tail halves in one solid (115 × 140 × 41 mm, fits the P1S). Draw the bridge between the two sides and Combine → Join.
- **Right-hand parts:** mirror the left ones (Mirror in Fusion, or in Bambu Studio).

## Material per part

| Material | Parts | Why |
|---|---|---|
| **ABS** (or PLA) | `TiltMount_A/B` | Front motors bolt here and get warm. PLA softens at about 55–60 °C, ABS at about 95 °C. |
| **ABS** (or PLA) | `Empennage` / `Empennage-Full` | The rear motor mounts here. |
| **PLA / ABS** | `Nacelle_A/B` | Tilt hinge forks and tilt servo bay. |
| **PLA / ABS** | `Nose_A`, `Nose_B` | Carries the spar, wing roots, trays, battery, and the new skid and camera. |
| **PLA** | `MotorSpacer`, `ControlHorn`, `Hatch_LockingLatch`, `AvionicsTray`(2), `BatteryTray`, `WeightBalanceStand_*` | Small parts that bolt or press-fit |
| **LW-PLA** | `WingLeft_A/B`, `FinLeft_Upper/Lower`, `WingletLeft`, `Hatch` | Large, lightly loaded skins |

**Notes:**
- **Elevon hinges:** the elevons are printed onto the wing as thin flexing hinges. In LW-PLA these will crack quickly, because foamed plastic is brittle. Plan to cut the elevons free and re-hang them on tape or nylon hinges; the MiniHawk README already recommends nylon hinges.
- **ABS on the P1S:** keep the door closed, use glue on the plate, and ventilate the room.
- **LW-PLA on the P1S:** open the door or lift the top glass.
