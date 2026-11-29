# Tilt, hinge and landing-gear parts (print in ABS)

**Everything printed in ABS is in this folder**, including MiniHawk's unchanged one-piece tail, `MH7_Empennage-Full` (copied from `stl-SourceFiles/`; settings are in `PRINT_LIST.md`).

These replace MiniHawk's clevis, ball link and threaded rods, using only 1.5 mm solid carbon rod and M2 × 10 screws. Every part has an STL (to print) and a STEP (for Fusion). All open in OpenCascade as single valid solids. Made by `design/cad/linkage_parts.cpp`.

| Part | File | Print | What it does |
|---|---|---|---|
| Rod end | `LNK_RodEnd_1p5mm` | 6 (4 + 2 spare) | Glues onto the 1.5 mm solid carbon rod (1.8 mm hole, 10 mm deep). If the rod is tight, open the hole by twisting a 1.5 mm rod or a hot pin in it. The M2 screw passes through its 2.3 mm eye and turns freely. |
| Tilt horn adapter | `LNK_TiltHornAdapter` | 3 (2 + 1 spare) | Screws on top of the stock MG90S horn and puts the pushrod hole at **19.3 mm**, the arm length MiniHawk needs. Your horn's outer hole is only about 15.5 mm. |
| Motor tilt mount B, left | `MH7_TiltMount_B_M2` | 1 | MiniHawk's part with the ball-stud hole widened from 1.2 to 1.7 mm, so an M2 screw threads in. Nothing else changed. |
| Motor tilt mount B, right | `MH7_TiltMount_B_M2_mirrored` | 1 | Mirror of the left one. |

## Why not print a whole new horn
The horn grips the servo shaft with fine splines (teeth about 0.3 mm deep). A 0.4 mm nozzle can't print these, so a printed horn slips under load and the motor tilt drifts. The adapter keeps the stock horn on the shaft and only extends it.

## How the adapter fits
- It sits flat on top of the stock horn. The **big centre hole (4.6 mm)** goes over the horn's centre screw head, which centres it on the servo shaft.
- The **slot** lines up with the horn's outer hole (anywhere from 14.5 to 16.5 mm out). One M2 screw goes down through the slot and threads into that horn hole.
- The **pushrod hole** is 19.3 mm from the shaft, 22° to the side of the horn arm. The offset keeps the rod end clear of the clamp screw head. Because the hole is off to one side, turn the horn about 22° (one or two spline teeth) on the shaft, so the pushrod hole, not the horn arm, points where MiniHawk's arm would. Fine-tune with the servo trim. The adapter works on both servos.
- The small **boss under the pushrod hole** sits beside the horn arm, not on it, and gives the pivot screw 5 mm of thread.

## Printing
- **Material:** ABS (Numakers ABS profile, door closed, glue stick, brim).
- **Settings:** 0.2 mm layers, 4 wall loops, 100 % infill. These parts are tiny, so solid costs nothing.
- **Orientation:**
  - Rod end: flat, as it comes (eye flat on the plate).
  - Horn adapter: **upside down**, flat top face on the plate, boss pointing up.
  - Tilt mount B: motor face on the plate. Turn on supports only if Bambu warns about floating regions.
- **Tilt mount B settings (MiniHawk's):** 2 wall loops, 3 top and 3 bottom layers, 30 % cubic infill.

## Assembly
1. **Holes:**
   - Run an M2 screw through each rod-end eye a few times until it turns freely.
   - Thread an M2 screw into the adapter's pushrod hole and into the tilt mount's 1.7 mm hole once, to cut the threads, then back it out.
2. **Adapter onto the servo:**
   - Put the stock single-arm horn on the servo with its centre screw.
   - Lay the adapter on top, with the centre hole over the screw head.
   - Screw an M2 down through the slot into the horn's outer hole.
   - **Cut or file the screw tip** if it sticks out under the horn. Check it can't hit the servo case anywhere in the sweep.
3. **Pushrod length:**
   - Put the servo at the retracted position, with the motor tilted fully forward against the nacelle (MiniHawk step 9).
   - Measure the distance between the adapter's pushrod hole and the tilt mount's M2 hole, centre to centre. Call it L.
   - Cut the 1.5 mm carbon rod to **L − 15 mm**. Each rod end then takes about 8.5 mm of rod, leaving ±1.5 mm to adjust.
4. **Glue:**
   - Glue one rod end on with medium CA.
   - Fit the linkage and slide the second rod end to the exact length, then glue it.
   - Check against MiniHawk's warning: the servo must **not** strain or buzz when retracted.
5. **Pivots:**
   - The M2 screw goes through the rod-end eye into the adapter (servo end) or into the tilt mount (motor end).
   - Tighten until it just touches, then back off a quarter turn, so the eye swings freely.
   - Add a drop of glue or thread-lock on the threads, **not** on the eye, so the screws can't back out.

## Elevons
- **Simplest:** a straightened thick paperclip with a Z-bend at each end, through the control horn and the servo horn.
- **Or** use 4 more rod ends. The M2 screw threads into the control horn's 1.8 mm hole, and into a servo-horn hole about 9.5 mm out. Cut the screw tips short so they can't hit the servo case.

## Tilt hinge: M3 × 40 screw, no bearings, no nut

MiniHawk's hinge stack is 41.6 mm wide and calls for a 44 mm screw plus a nut. Our M3 × 40 is 1.6 mm short, so instead it threads into the tilt mount and needs no nut.

| Part | File | Print | Change from MiniHawk |
|---|---|---|---|
| Nacelle, inboard half | `MH7_Nacelle_A-Bearing_M3` (+ `_mirrored` for the right wing) | 1 each | Hinge wall hole 3.0 → 3.4 mm, so the screw turns freely |
| Nacelle, outboard half | `MH7_Nacelle_B-Bearing_M3` (+ `_mirrored`) | 1 each | Same |
| Motor tilt mount A | `MH7_TiltMount_A-Bearing_M3` (+ `_mirrored`) | 1 each | Hinge bore 3.0 → 3.3 mm, except the last 8 mm at the inboard end, which stays 3.0 mm so the screw threads in |
| Hinge bushing | `LNK_HingeBushing` | 4 (+ 2 spare) | New. 6 mm outside, 3.4 mm hole, 2.5 mm long. Goes into the bearing pocket in place of an MR63 bearing |

**These nacelles are the ones to edit for the MG90S servo bay in Fusion.** Edit the left (non-mirrored) halves, then mirror them in Fusion for the right wing. The right-hand inboard nacelle (`MH7_Nacelle_A-Bearing_M3_mirrored`) has an STL only: its STEP came out invalid when reloaded, and the problem is in the original pocket geometry, not in this edit. If you've already edited the original nacelles, use **Press Pull** on the hinge hole instead, to make it 3.4 mm (0.2 mm outward). Nothing else in these files changed.

**Assembly, per side:**
1. Press a bushing into each nacelle's bearing pocket, from the outside. Glue it with a drop of CA.
2. Glue the two nacelle halves together and onto the wing, as MiniHawk describes.
3. Put tilt mounts A and B together inside the nacelle fork.
4. Push the M3 × 40 in from the **outboard** side: through the outer bushing, the nacelle wall and the tilt mount.
5. Keep turning it until it threads into the last 8 mm of the tilt mount. The tip ends inside the inboard bushing.
6. Check that the motor mount tilts freely with almost no play.
7. Add a drop of CA where the screw threads into the tilt mount, so it can't unscrew.

**How it works:** the screw turns with the tilt mount and runs in the two bushings. The screw head and the tilt mount's thread stop it sliding out.

**Not needed:** the M4 × 70 screws. M4 is too thick for these holes and heavier.

## Landing sled + ESP32-CAM pod (`LNK_LandingSled_CamPod`)

One piece, in ABS.
- **Size:** 150 × 112 mm. The runners sit 34 mm below the belly.
- **Weight:** about 25–30 g at 3 walls and 25 % infill (60 g if solid).
- **Clearance:** the plane lands on the runners. The camera pod stays 8 mm off the ground and the lower tail fins 28 mm.
- **Fit:** checked in CAD against both nose halves, with no overlap.

**How it attaches:**
- **The saddle's top** is shaped to the measured belly curve (+0.2 mm). Along the length the belly varies by up to 2.3 mm, so put double-sided foam tape on the saddle.
- **It's held by the 4 flight-controller-tray screws.** They go down through the tray, the tray posts and the belly skin, and thread into the saddle's 2.6 mm holes.
- **MiniHawk's tray-post holes stop 1.8 mm short of the outside.** Open them like this:
  1. Before fitting the tray, heat an M3 screw with the soldering iron (hold it with pliers).
  2. Push it down each of the 4 post holes until it pokes through the belly.
  3. Trim the bump outside with a knife.
- **Screws:** M3 × 20. Cut the M3 × 40s down.

**Camera (ESP32-CAM, 27 × 40.5 mm):**
- The board slides in from the **open front end** of the pod, camera facing down. It sits on 4 corner posts, 10.5 mm above the floor, which leaves room for the ESP32 module and the camera folded on top of it.
- The lens looks through a 35 × 22 mm window, so it works wherever the camera sits on the board.
- The header pins point up. Solder the 5 V and GND wires straight to the pins. The wires go up through the 7 mm hole in the saddle; melt a matching hole in the belly, using the saddle as a guide.
- Close the open front end with a strip of tape or a dab of hot glue.

**Printing:** group G in `PRINT_LIST.md`.
- Runners down.
- Tree supports, on build plate only (needed under the saddle and the pod floor).
- 3 walls, 4 top and bottom layers, 25 % gyroid.
