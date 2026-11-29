# PLA parts, ready to print

All STLs are in mm and in MiniHawk's assembly position; lay them flat in Bambu Studio. Right-hand parts are already mirrored, so don't mirror anything.

| Part | File | Qty | Changed? |
|---|---|---|---|
| Wing, root half | `MH7_WingLeft_A_sq8`, `MH7_WingRight_A_sq8` | 1 each | Square spar slot |
| Wing, tip half | `MH7_WingLeft_B_sq8`, `MH7_WingRight_B_sq8` | 1 each | Square spar slot |
| Nose, front | `MH7_Nose_A` | 1 | No |
| Nose, rear | `MH7_Nose_B_sq8` | 1 | Square spar slot |
| Flight-controller tray (solid) | `MH7_AvionicsTray` | 1 | No |
| Battery tray | `MH7_BatteryTray` | 1 | No |
| Fins | `MH7_FinLeft_Upper`, `MH7_FinRight_Upper`, `MH7_FinLeft_Lower`, `MH7_FinRight_Lower` | 1 each | No |
| Winglets | `MH7_WingletLeft`, `MH7_WingletRight` | 1 each | No |
| Hatch halves | `MH7_Hatch`, `MH7_Hatch_mirrored` | 1 each | No |
| Hatch latch | `MH7_Hatch_LockingLatch` | 1 | No |
| Elevon control horns | `MH7_ControlHorn` | 2 | No |

Use the solid flight-controller tray (`MH7_AvionicsTray`) with the TPU grommets from `print-TPU/`. MiniHawk's spring-damped `MH7_AvionicsTray2` needs 30–40 g of ballast to work, so it is left out of this folder (the original is still in `stl-SourceFiles/`). The trays sit on posts about 28 mm below the spar, so they need no spar notch. (An earlier `_sq8` version of the trays had one cut by mistake and has been deleted; don't print an old copy.) Every part also has a `.step` file with the same name, for Fusion (**Upload → .step**, units mm). All of them open in OpenCascade as single valid solids. Curved skins are many small flat faces, so join new geometry onto them rather than filleting them.

**Not in this folder:**
- **PETG parts:** tilt mounts, nacelles, tail, bushings, rod ends, landing gear.
- **Tail:** stays the original MiniHawk part.

## Spar slot
- The slot is 8.3 × 8.3 mm (8 mm tube + 0.3 mm clearance), 640 mm long in total, centred where MiniHawk's 7 mm round hole was.
- Cut the carbon tube to **640 mm**.
- Wings stand on their root when printed, so the slot runs straight up. In Nose_B it is an 8.3 mm bridge, which prints without supports.
- If the tube is tight, sand the slot; if it's loose, wrap the tube with tape. Both fixes are as MiniHawk describes.

## Elevon servo bay (not edited)
The bay is 12 mm thick; an MG90S is about 12.2–12.5 mm. Test-fit, then file or sand the two long walls until the servo slides in. Hot-glue it as MiniHawk says.

## Bambu Studio settings (P1S, 0.4 mm nozzle)

These are MiniHawk's own settings (README, "3D Printing Guidelines"), translated into Bambu Studio names. Start from the **0.20mm Standard @BBL P1S** process with **Generic PLA**, then change only what is listed. To give one part different settings: right-click it → **Add settings**.

| Bambu Studio setting | Wings, winglets, fins | Nose_A, Nose_B, hatch halves | Trays, control horns, latch |
|---|---|---|---|
| Quality → Layer height | 0.2 mm | 0.2 mm | 0.2 mm |
| Quality → Seam position | Aligned, then paint the seam on the trailing edge | Aligned | Aligned |
| Strength → Wall loops | **1** | **1** | 2 |
| Strength → Top shell layers / thickness | **3** / 0 mm | **3** / 0 mm | default |
| Strength → Bottom shell layers / thickness | 1 / 0 mm | 1 / 0 mm | default |
| Strength → Top surface pattern | Monotonic line | Concentric | default |
| Strength → Bottom surface pattern | Concentric | Concentric | default |
| Strength → Sparse infill density | **5 %** | **10 %** | **100 %** |
| Strength → Sparse infill pattern | Cubic | Cubic | default |
| Strength → Infill direction | 90° | Nose 0°, hatch 90° | default |
| Support → Enable support | Off | Off | Off |
| Others → Brim type | Outer brim only (tall, thin parts) | Auto | Auto |

- **Top shell layers 3** (MiniHawk uses 1): on the wings and Nose_B the top face is a glue joint. One layer over 5–10 % infill leaves holes and little to glue to. Three layers close it for about 1 g per part.
- **Thickness 0 mm** means the layer count decides. Otherwise Bambu adds extra top/bottom layers, and with them weight.
- **Seam painting:** select the wing, open **Seam painting** in the left toolbar, and paint a line down the trailing edge (the thin back edge).
- **Weight check:** look at the grams in the slice preview. MiniHawk's whole printed airframe is about 460 g. My rough estimate is about 45–55 g per wing piece. If Bambu shows 80 g or more, check that the wall loops and infill settings applied.

**How to place parts on the plate** (all files are in flight position; use **Lay on face**, key F):
- **Wing halves and winglets:** stand on the flat inner end (the root, or the face that joins the next piece). The spar slot then runs straight up.
- **Nose_A:** stand on the cut face (nose tip up).
- **Nose_B:** stand on the **tail face** (the end that glues to the tail), not on the cut face. This has about a third of the overhang. Its spar slot is then an 8.3 mm bridge.
- **Upper fins:** stand on the root (the face that glues to the tail).
- **Lower fins:** stand **upside down, on the bottom tip**. Root-down leaves about 900 mm² hanging over air; tip-down leaves almost none.
- **Hatch halves:** stand on the flat centre face where the two halves meet. That face is only a 1.7 mm strip, so from above the part looks like a narrow curved rail, not a wide leaf. Tree supports (build plate only) are needed under the curved-over edge; they only touch the inside of the hatch. To get the second half: copy the first one and use right-click → Mirror → Along X axis, which keeps it standing the same way.
- **Battery tray and avionics tray:** flip them upside down (flat top on the plate). That leaves no overhangs.
- **Latch:** upside down. Add a brim, because it touches the plate only a little.
- **Control horns:** flat.

**Supports: none needed** in these orientations. That matches MiniHawk, which prints every PLA part without supports. Measured overhang steeper than 60° from vertical, per part: wings ≤ 430 mm² (small bays and short bridges), Nose_A 390, Nose_B 1150 (including the 390 mm² spar-slot bridge), hatch 1760 (the curved-over edge: use tree supports, see the hatch line above), all others under 110. If the preview shows a long, droopy unsupported area, enable **tree supports, on build plate only** for that part.

**Tail:** printed in ABS from `print-PETG/`; settings are in `PRINT_LIST.md`.

## Joining the wings

Order: wing root half (A) to the nose, then tip half (B) to A, then winglet to B, then fins. The square spar lines everything up and stops the pieces twisting.

1. **Dry-fit first.** Slide the 640 mm spar through the nose, both A halves and both B halves, centred. Every joint should close flat with no gap.
2. **Flatten the joint faces.** Tape 120–220 grit sandpaper to a flat table and rub each face in figure-8s until it is evenly scuffed. Wipe it with isopropyl alcohol.
3. **Glue one joint at a time, with the spar in place** as the alignment jig:
   - All joints: **medium or gel CA** (superglue), as MiniHawk does. Gel gives you about 20–30 s to align; thin CA runs everywhere, so avoid it for joints.
   - **For a gap or pocket:** fill it with baking soda, then drip CA onto it. It sets hard in seconds and can be sanded. Use it for the rounded pockets where the winglet meets wing B (fill both, sand flush, then glue the faces), and as a small fillet along the wing-root and nacelle joints for extra strength.
   - Winglets and fins: medium CA.
   - Keep glue on the outer ring of each face, away from the spar slot. Leave the spar unglued: it is trapped by the closed slot ends anyway.
4. **Check alignment before the glue sets:**
   - lay a straight edge along the trailing edge and along the leading edge across the joint, and
   - look along the wing from the tip, to make sure both halves sit at the same angle.
5. **Elevon:** if it runs across the A/B joint, glue its two pieces to each other as well, so it moves as one surface.
6. Let each joint set for a few minutes (or use CA accelerator) before the next one.

## Mounting points for our components

| Component | MiniHawk mount | Fits? | What to do |
|---|---|---|---|
| Flight controller, EDITHFPV Ironcore H7 Plus (37 × 37 mm, 30.5 × 30.5 mm holes) | Both avionics trays have a 30.5 × 30.5 mm M3 pattern | Yes | M3 screws through the board's rubber grommets into the solid tray |
| 3 motors, T-Motor V2207 V2 (16 mm bolt circle, M3) | Tilt mounts and tail have curved slots for 16–19 mm bolt circles; this exact motor is MiniHawk's recommended front motor | Yes | Use the M3 bolts that come with the motors |
| Battery, Pro-Range 4S 1000 mAh | Battery tray with strap slots, designed for a 4S 1300 | Yes (smaller) | Strap plus velcro; weigh it and check the balance point (see below) |
| Elevon and tilt servos, MG90S | Servo bays are 12 mm thick; MG90S is about 12.2–12.5 mm | Tight | Being edited in Fusion |
| Receiver, FS-iA10B (about 47 × 33 × 15 mm, 19 g) | None; MiniHawk expects a small receiver | No mount | Velcro to the bay wall or the underside of the battery tray; route the two antennas out at 90° to each other. Check that it fits in the bay |
| GPS, Foxeer M10Q-120 (17 × 12.5 × 5 mm, 2.7 g) | `WingletLeft-GPS` has a GPS pocket; size not yet checked | Not checked | On hold for now |
| 3 ESCs, EMAX 30A | None | No mount needed | Heat-shrink, then velcro or zip-tie where air flows over them |
| 2 UBECs, 5 V / 5 A | None | No mount needed | Velcro or tape |
| Camera, ESP32-CAM (27 × 40.5 mm board, no mounting holes) | None | **New part needed** | Printed holder, location to be decided (belly) |
| Landing gear | None | **New part needed** | To be designed |
| Tilt and elevon linkages | Designed for clevises and ball links | **Done** | Rod ends, horn adapter and M2 tilt mount B are in `print-PETG/` |

**Battery note:** MiniHawk is balanced for a 4S 1300 mAh pack (about 160 g). A 1000 mAh pack is lighter, so the balance point moves backwards. Weigh yours. Check the balance on MiniHawk's balance stand before the first flight, and slide the battery forward or add nose weight if the plane is tail-heavy.

## What can be printed in ABS instead

ABS is about 15 % lighter than PLA for the same part and copes with heat better (softens at about 95 °C, PLA at 55–60 °C). The catch: long, tall or thin ABS parts tend to lift at the corners or crack between layers on the P1S.

| Choice | Parts |
|---|---|
| **ABS is fine** (small or compact) | Battery tray, flight-controller tray, control horns, hatch latch; everything in `print-PETG/` (tilt mounts, nacelles, rod ends, horn adapters, hinge bushings); the tail (`MH7_Empennage-Full`), which also carries the warm rear motor |
| **ABS possible, some risk** | Fins and winglets. Use a 5–8 mm brim and let the chamber warm up first. |
| **Keep in PLA** | Wings (long, narrow footprint), Nose_A, Nose_B (large), hatch halves (250 mm long and thin) |
| **TPU only** | Flight-controller grommets (`print-TPU/`) |

**ABS on the P1S:**
- Use the Numakers ABS filament profile.
- Close the door and put the top glass on. Let the printer warm up empty for about 10 minutes.
- Put glue stick on the plate and add a brim to every part.
- Keep the same process settings as each part's PLA version.
- Ventilate the room.

## What the features inside the wings are
- **Round channel along the bottom skin, under the spar:** MiniHawk's wire conduit. It carries the servo and motor wires to the body and has a side branch near the tip. It runs the full length of both wing pieces, and its round opening shows at the tip end.
- **Groove near the trailing edge:** the elevon hinge line, where the elevon bends.
- **Three diamond-shaped pockets on that line per wing:** sockets for small hinges, which reinforce the printed hinge; it wears out over time. Printable TPU hinges for them: `print-TPU/TPU_ElevonHinge` (see `print-TPU/README.md`).
- **Square opening on the root face:** the 8.3 mm spar slot. In wing B it stops 20 mm short of the tip, as MiniHawk's spar does.
