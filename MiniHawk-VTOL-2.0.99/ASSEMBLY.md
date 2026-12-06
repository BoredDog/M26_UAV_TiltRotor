# Assembly, in order

MiniHawk's build steps (main `README.md`, "Part 1–3") with our changes: square spar, CA glue only, M3 × 40 hinge with printed bushings, printed rod ends on 1.5 mm carbon rod, TPU hinges and grommets, landing sled. Figures are in `doc-Documentation/`.

**Glue:** medium or gel CA for every joint unless a step says otherwise. Baking soda + CA fills gaps. Servos go in with **hot glue**, not CA.
**Before any joint:** sand both faces flat on sandpaper taped to a table, wipe with alcohol, dry-fit, then glue.

## 1. Clean the parts
- Remove brims and supports (the hatch has supports on its inside).
- Pick out stringing in the 3 diamond hinge pockets on each wing and in the spar slot.
- Push the carbon spar through each wing piece and Nose_B on its own. Sand the slot where it sticks.

## 2. Nose and tail
1. Glue **Nose_A** to **Nose_B** on their cut faces. Line up the outside surfaces all round before the glue grabs.
2. Glue the **tail** (`MH7_Empennage-Full`, ABS) onto the back face of Nose_B. [Figure 6]
3. Glue the two **hatch halves** together along their centre edge. Hold them with tape on the outside while the glue sets. [Figure 3]

## 3. Wings
**The tail must be glued on first.** Each wing A root face meets two parts: the front ~130 mm glues to Nose_B, the rear ~70 mm glues to the side of the tail. Without the tail, the back of the wing root hangs past Nose_B.
1. Dry-fit everything on the spar: both wing A halves on the nose, both B halves on the A halves, spar centred. Every joint should close with no gap.
2. Glue **one wing A** to the nose, with the spar in place. Let it set. Then the other wing A.
3. Glue each **wing B** onto its wing A, the same way.
4. Fill the two rounded pockets on the winglet joint with baking soda + CA, sand flush, then glue each **winglet** onto the end of wing B.
5. Check: a straight edge along the leading and trailing edges shows no step, and both wings sit at the same angle when you look from the tip.
6. **Leave the spar unglued.** The closed slot ends hold it.

## 4. Elevons
1. Cut each elevon free **only at its two ends** (short slots). Do not cut along the whole hinge. [Figure 2]
2. If an elevon is in two pieces across the A/B joint, glue those pieces to each other.
3. Glue a **TPU hinge** into each of the 3 diamond pockets per wing. Glue the two leaves only, not the bendy corner (see `print-TPU/README.md`).
4. Push each **control horn** into its slot in the elevon from the top, hole below the hinge line, then glue it. [Figure 5]
5. Gently bend each elevon up and down to about ±30°.

## 5. Nacelles and tilt mounts (ABS)
Per side. Details in `print-PETG/README.md`, "Tilt hinge".
1. Press a **hinge bushing** into the bearing pocket of each nacelle half, from the outside. Drop of CA.
2. Glue the nacelle halves together: **A is the inboard half** (no cutout), **B is the outboard half** (with the cutout, on the servo side). There are 4 different halves; match left/right carefully. [Figure 7]
3. Put **tilt mount A and B** together inside the nacelle fork.
4. Push the **M3 × 40** in from the outboard side and screw it until it threads into the last 8 mm of tilt mount A.
5. The motor mount must tilt fully forward against the nacelle and past 90° upward. Sand where it rubs. [Figure 9]
6. Drop of CA where the screw threads into the tilt mount.
7. Glue the nacelle onto the wing, with the tilt mount's M2 hole lined up with the servo slot. Hold it straight while it sets. [Figure 11]

## 6. Fins
1. Glue each **lower fin** to its **upper fin**. [Figure 13]
2. Glue each fin onto the airfoil-shaped pad beside the tail. [Figure 12]

## 7. Motors and servos
1. Bolt the front motors to the tilt mounts and the rear motor to the tail, with the screws that came with the motors. Screws must not touch the motor windings.
2. Run the wires through the conduits under the wings into the main bay. Tilt each motor up and down and check the wires don't pull.
3. **Servos:** file the bay walls until the MG90S slides in, then hot-glue it.
4. **Tilt linkage:** horn + adapter + pushrod, as in `print-PETG/README.md`, "Assembly". The servo must not strain when the motor is fully forward.
5. **Elevon linkage:** straight 1.5 mm carbon rod with a rod end glued on each end, M2 screw + spacer at each end, servo arm hole about 9.5 mm out (opened to 1.5–1.6 mm). Elevon flush when the servo is centred. Details: `print-PETG/README.md`, "Elevons".

## 8. Landing sled and trays
1. Before fitting the FC tray: push a hot M3 screw down each of the 4 tray-post holes until it pokes through the belly. Trim the bump.
2. Foam tape on the sled's saddle. Hold the sled under the belly.
3. FC on the **TPU grommets** on the FC tray (`print-TPU/README.md`), with M3 × 10–12.
4. Fit the FC tray. Four M3 × 20 go down through the tray, the posts and the belly, into the sled.
5. Glue the battery tray in with hot glue (plus M3 screws if they fit).
6. ESCs taped to the bay walls. Receiver taped in. ESP32-CAM slides into the pod from the front, lens down; tape the front shut.

## 9. Before flying
- Hatch on, battery in, props on, motors tilted forward.
- **Balance point:** 26–30 mm behind the wing leading edge, at the bull's-eye bumps under the wings near the nose. Move the battery to get there. [Figure 16]
- Prop directions: left front clockwise, right front anticlockwise, rear anticlockwise. [Figure 15]
