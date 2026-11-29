# Printed Wing with Carbon Rods

## Wing size: 900 × 220 mm, flown in a 100 × 45 m field

| | Value |
|---|---|
| Span | 900 mm |
| Root / tip chord | 240 / 200 mm (mean 220 mm) |
| Area | 19.8 dm² |
| Wing weight (skin + rods, estimate) | ~190 g |
| All-up weight (estimate) | ~1.27 kg |
| Slowest steady flight at 45° tilt | ~10 m/s (rotors carry about a third of the weight) |
| Turning circle at 45° tilt | ~29 m at 35° bank, ~24 m at 40° bank |
| Wing-only stall / cruise | 12 m/s / ~15–16 m/s |

**How to fly it in a 100 × 45 m field:** with about 8 m of safety on each side, there is about 29 m to turn in. A bigger wing barely helps: a 1000 mm wing at a 30° bank turns in the same 29 m that this wing does at 35°. So keep the wing and fly the demo like this:

| Part of the flight | Tilt | Speed | Turn circle |
|---|---|---|---|
| **Demo passes** along the 100 m length (gentle S-turns show directional control) | 45° | ~10 m/s | — |
| Turning around at 45° | 45° | ~10 m/s | 29 m at 35° bank, 24 m at 40° bank |
| **Turning around, easier option** | 30° | **~7.5 m/s** | 20 m at 30° bank |

- **Steady time per pass:** each 45° pass gives about **5 s of steady flight**. That's 50 m, after about 20 m to speed up and 20 m to slow down.
- **Your 8 m/s:** this is what you get at **30° tilt**.

**8 m/s is not reachable at 45° tilt** without about a 1.2 m wing. At 45° the front rotors push forward as hard as they push up, so the plane speeds up until the wing takes most of the weight. If you need to fly slower at some point, use less tilt (for example 30°) for that part of the flight.

## Which rods go where

From `spar_check.py` (root bending at 1.5× safety on the worse of: full thrust on the wing, or 3 g in flight):

| Main spar option | Strength margin | Rod weight | Still holds if the printed web cracks? |
|---|---|---|---|
| 1 × 4 mm | 1.2 | 18 g | barely |
| **2 × 4 mm, one at the top of the airfoil, one at the bottom** | 32 | 35 g | **yes (margin 2.3)** |
| 2 × 2 mm, top and bottom | 10 | 9 g | **no**, it breaks |

**Use 4 mm for the main spar and 2 mm for everything else.**

Two 2 mm rods only work while the thin printed LW-PLA wall between them stays intact, and foamed LW-PLA is weak. If that wall cracks in a hard landing, the wing folds. Two 4 mm rods hold even on their own.

| Rod | Where | Job |
|---|---|---|
| **2 × 4 mm** | **Main spar** at 28% of chord (67 mm back from the leading edge at the root, 56 mm at the tip). One rod just under the top skin, one just above the bottom skin. **Continuous from tip to tip**: buy 1 m rods and cut to 900 mm. | Carries all the bending from lift and from the front motors. The front nacelle booms bolt to this spar. |
| 1 × 2 mm | Rear spar at 65% of chord, just ahead of the elevon hinge, continuous from tip to tip | Keeps the back of the wing straight and lines the segments up. |
| 2 mm | Inside each elevon along its length | Stops the thin elevon twisting. |
| 2 mm | Short pieces in the fins | Stiffens and attaches the fins. |

The airfoil is 23.6 mm thick at the spar at the root and 19.7 mm at the tip (MH 45), so both rods fit with skin over them.

**Handling pultruded rods:**
- **Strength:** very stiff along their length, but weak if twisted or crushed. The wing's printed skin handles twisting.
- **Cutting:** use a Dremel cut-off wheel, or score all round with a knife and snap. Do not drill or crush the ends. Cut outdoors with a mask on.
- **Gluing:** sand lightly and wipe with alcohol first.

## Printing the wing in LW-PLA

### Splitting the wing
Printer: **Bambu Lab P1S** (build volume 256 × 256 × 256 mm). Each 450 mm half-wing prints as **2 segments of 225 mm**, standing upright (root face down on the plate, span going up). The 240 mm root chord fits the 256 mm plate. Turn the airfoil about 30° on the plate if you need room for a brim.

| Segment | Span range | Chord at bottom → top |
|---|---|---|
| Inner | 0–225 mm | 240 → 220 mm |
| Outer | 225–450 mm | 220 → 200 mm |

**P1S notes:**
- **Slicer:** in Bambu Studio, turn on **Spiral vase** (in the Others tab).
- **Filament profile:** if you use **Bambu PLA Aero** (Bambu's foaming lightweight PLA), start from its built-in profile. For ColorFabb LW-PLA, copy the Generic PLA profile and change it to the settings below.
- **Enclosure:** open the front door or lift the top glass while printing PLA. A closed P1S gets warm enough to soften LW-PLA and cause heat creep.
- **Adhesion:** tall, narrow vase prints can wobble. Use a brim of 5–8 mm and a little glue stick on the plate.

The **rods pass through every segment**. They line the segments up and hold them together, so no separate joiners are needed.

### Print mode: vase (spiral) mode
LW-PLA foams and oozes every time the printer stops or retracts. **Vase mode** prints the skin as one continuous line, which avoids strings and blobs.

The internal structure comes from a **slot trick in CAD**:
- Model the rod channels as tubes: **4.3 mm** inside diameter for 4 mm rods, **2.3 mm** for 2 mm. Test the fit first.
- Cut a 0.1–0.2 mm slot from the skin to each tube.
- The slicer then runs the single wall in through the slot, around the tube and back out.

We'll model this in the CAD session.

### LW-PLA starting settings (calibrate first)

| Setting | Start value |
|---|---|
| Nozzle temperature | 230–240 °C (hotter means more foaming and lighter) |
| Flow | 45–55% |
| Bed | 50–60 °C |
| Layer height | 0.2–0.25 mm |
| Speed | 30–50 mm/s |
| Cooling fan | 0–30% |
| Retraction | off |

**Calibrate first:** print a 20 mm cube in vase mode and weigh it. Adjust flow until the wall is solid with no gaps. Do this before printing any wing part.

### Assembly
1. Dry-fit all segments on the rods. Check the wing is straight and has the right twist (−1.5° at the tip) on a flat table.
2. Glue the rods in with **30-minute epoxy**.
3. Glue the segment faces together with medium CA or epoxy.
4. **Weigh every part** and keep a running total against the weight budget.

**Heat warning:** LW-PLA softens at about 55 °C. Never leave the wing in a car or in direct sun.

## For the CAD session
- **Front nacelle booms:** print in normal PLA or PETG, not LW-PLA, with 2 × 4 mm rods top and bottom. Bolt them to the main spar.
- **Tail boom:** a single 4 mm rod bends 40–75 mm at full rear thrust. Use a **carbon tube about 10 mm across**, or a box of four rods with printed spacers.
