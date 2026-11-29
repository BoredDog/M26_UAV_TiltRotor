# MiniHawk Modifications in Fusion

Plan: build MiniHawk as designed and change only what we have to. **Stop using the Mesh Mix STEP files.** Start from the original `.stl` files in `MiniHawk-VTOL-2.0.99/stl-SourceFiles/`.

## What changes, and which files

| Change | Files affected | Edit needed |
|---|---|---|
| **8 mm square spar** instead of MiniHawk's ≤6.5 mm rod in a 7 mm round slot | `MH7_WingLeft_A`, `MH7_WingLeft_B`, `MH7_Nose_B` | Cut the square slot with `spar_cutter_8mm_square.step` (below) |
| **MG90S servos** instead of HS-65HB / HS-5065MG | `MH7_Nacelle_*` (tilt servos), `MH7_WingLeft_A` (elevon servo bay) | Probably only 0.5 mm wider; test-fit first (see below) |
| **T-Motor V2207 on all three** (MiniHawk used a 2306 at the rear) | none | Same 16 × 16 mm M3 bolt pattern. Bell is 27.9 mm, under the 29 mm nacelle limit. Use a 5" prop at the rear too (MiniHawk allowed 6") |
| **Landing skid + camera** | new parts | Design in Fusion and glue/bolt to the flat belly (below) |
| **Everything else** | Tilt mounts, empennage, fins, winglets, hatch, trays, control horns | **Print as-is from the STL** |

**Printing on the P1S (256 mm cube):** use the split pieces.
- **Wing:** `WingLeft_A` + `WingLeft_B`. The full `WingLeft` is 270 mm, too tall.
- **Nose:** `Nose_A` + `Nose_B`. The full `Nose` is 300 mm, too long.
- **Right-hand parts:** mirror the left ones in Bambu Studio, as the MiniHawk README says.

## 1. The spar slot

Measured from the STLs, MiniHawk's spar hole is a 7.0 mm round hole:
- **Position:** centre at **x = −25, z = −3** (mm, aircraft coordinates).
- **Length:** runs along y from **−320 to +320**, which is the 640 mm spar.
- **Fit:** the 8 mm square fits everywhere. The thinnest spot is near the wing tip, which leaves about 1.5 mm of plastic above the rod.

`spar_cutter_8mm_square.step` is an 8.3 × 8.3 × 640 mm solid already sitting in exactly that spot, with 0.3 mm of clearance. All MiniHawk STLs use the same coordinate system, so **no positioning is needed**. If your test print is tight or loose, change `CLEARANCE` in `make_cutter_step.py` and run it again.

### Recommended: cut the mesh directly (fast, keeps the original surfaces)
1. **Insert → Insert Mesh** → `MH7_WingLeft_A.stl`. Set units to **mm**. **Do not click Center or Move to Ground**: the part must stay where the file puts it.
2. Upload `spar_cutter_8mm_square.step` in the **Data Panel**, then right-click it → **Insert into Current Design**. When the move handles appear, click **OK without moving it**. The cutter should pass straight through the round spar hole. If it doesn't, something was moved in step 1.
3. **Mesh** tab → **Create → Tessellate** → select the cutter. This makes a mesh copy of it.
4. **Mesh** tab → **Modify → Combine** → **Operation: Cut**. Target = wing, tool = tessellated cutter. Tick **Keep tool**, so you can reuse it.
5. Right-click the wing → **Save as Mesh** (STL) → print.
6. Repeat for `WingLeft_B` and `Nose_B`.

### If you need a STEP / solid version (Education licence)
1. Insert the mesh as above, then go to the **Mesh** tab.
2. **Prepare → Repair** (defaults).
3. **Modify → Reduce** to about 10,000–15,000 faces (the wing parts have 15–54k).
4. **Modify → Convert Mesh**:
   - **Method: Prismatic** for the nacelles. It finds the real flat faces and holes.
   - **Method: Faceted** for the wing and nose. Their curved skins don't convert cleanly.
5. **Solid** tab → **Combine → Cut** with the cutter body.
6. **File → Export → STEP** if you want the file.

## 2. MG90S in MiniHawk's servo bays

The README specifies the bays for "sub-micro" servos:

| Bay limit (README) | MG90S (measure yours) | Action |
|---|---|---|
| Up to 26 mm long | ~22.8 mm body | fits |
| 12 mm thick | ~12.2–12.5 mm | **0.5 mm too tight**: sand the bay, or offset its walls |
| 17.5 mm from tab underside to servo bottom | measure | if the servo is deeper, it sits slightly higher; hot glue fills the gap |
| 32 mm from shaft top to servo bottom | measure | affects linkage height; within 1–2 mm is fine |

**Do this first:** print one nacelle half and test-fit an MG90S.
- **Only tight:** sand or file the bay. No CAD needed.
- **Real mismatch:** convert that nacelle with **Prismatic**. The bay walls become flat faces, so use **Press Pull** to move each wall out 0.25 mm.

**Linkage:** the tilt servo arm must have a hole **19.3 mm** from centre (README Build Part 2, step 3), otherwise the motors won't reach full hover tilt. Check the MG90S horns you have.

## 3. Landing skid and camera (new parts)

**Belly shape** (from `MH7_Nose.stl`; +x is forward, z is up):

| x (mm) | Belly height z | Flat width (y) |
|---|---|---|
| −20 to 20 (under the wing) | −23.7 | ±41 mm |
| 60 | −23.7 | ±37 mm |
| 100 | −23.7 | ±32 mm |
| 140 | −23.7 | ±27 mm |
| 180 | −23.8 | ±16 mm |

The belly is **flat at z = −23.7 from x = −20 to x = 180**, so glue-on parts work well.

**Suggested approach:**
- **Skid:** two runners at y = ±30 mm, from x ≈ −20 to x ≈ 120. Build them as one printed part with a flat top that glues or bolts to the belly. This keeps the elevons and fins off the ground.
- **Camera:** a small pod near x ≈ 140–170, angled down. Keep it **above the bottom of the skid runners**.
- **Balance:** MiniHawk's CG is 26–30 mm behind the wing's leading edge (about x ≈ +23). Weigh the skid and camera, and check the balance with the CG stand (`MH7_WeightBalanceStand_*`).

To sketch against the real belly: Insert Mesh `MH7_Nose.stl` → **Mesh** tab → **Create Mesh Section Sketch** on a YZ plane, then extrude the skid from that profile.
