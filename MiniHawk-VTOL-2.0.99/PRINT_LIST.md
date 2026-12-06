# Print list (Bambu P1S, 0.4 mm nozzle)

**Same for every part:**
- **Process:** start from **0.20mm Standard @BBL X1C** (Bambu's own P1S profile). Layer height 0.2 mm.
- **Filament:** PLA in black and white (eSUN PLA+ profile), ABS in white (Numakers ABS profile), TPU in black (Generic TPU profile).
- **Top/bottom shell thickness:** set both to **0 mm**, so the layer counts below decide.
- **Different settings for one part:** right-click it → **Add settings**.
- **Supports:** where the table says "if warned", turn on tree supports only if Bambu warns about floating regions.
- **Round holes:** a hole prints round only when it points straight up. Sideways screw holes come out slightly oval, which is fine, because the screw cuts its own thread.
- **"default":** leave the profile's value. Everything not listed here stays at the profile's value too.

**Where each setting is in Bambu Studio:**
- **Quality:** Seam position
- **Strength:** Wall loops; Top and Bottom shell layers; Top and Bottom surface pattern; Sparse infill density and pattern; Infill direction
- **Support:** Enable support, Type (tree), On build plate only
- **Others:** Brim type and Brim width
- **Seam painting:** left toolbar, on the selected part

**ABS:** door closed, top glass on, 10 minutes of warm-up, glue stick on the plate, ventilated room.
**TPU:** feed from an external spool, not the AMS.

## PLA parts (folder `print-PLA/`)

| Status | Part | File | Qty | Colour | Walls | Top / bottom layers | Top / bottom surface pattern | Infill | Infill direction | Seam | Supports | Brim | Lay on the plate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ✅ printed | Nose front | `MH7_Nose_A` | 1 | Black | 1 | 3 / 1 | Concentric / Concentric | 10 % cubic | 0° | Aligned | Tree, for the screw bosses | Auto | Cut face down |
| to print | Nose rear | `MH7_Nose_B_sq8` | 1 | Black | 1 | 3 / 1 | Concentric / Concentric | 10 % cubic | 0° | Aligned | Tree, **not** build-plate-only (posts inside) | Auto | Tail end down |
| 🖨 printing | Wing tip half, left | `MH7_WingLeft_B_sq8` | 1 | White | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Root end (square spar hole) down |
| to print | Wing tip half, right | `MH7_WingRight_B_sq8` | 1 | White | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Root end down |
| to print | Wing root half, left | `MH7_WingLeft_A_sq8` | 1 | White | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Root end down |
| to print | Wing root half, right | `MH7_WingRight_A_sq8` | 1 | White | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Root end down |
| to print | Hatch halves | `MH7_Hatch`, `MH7_Hatch_mirrored` | 1 each | Black | 1 | 3 / 1 | Monotonic line / Concentric | 10 % cubic | 90° | Aligned | Tree, build plate only (they only touch the inside) | Outer, 5 mm | Standing on the thin flat centre edge (narrow curved strip on the plate). Make the second half with Mirror, see the PLA README |
| to print | Upper fins | `MH7_FinLeft_Upper`, `MH7_FinRight_Upper` | 1 each | Black | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Root down |
| to print | Lower fins | `MH7_FinLeft_Lower`, `MH7_FinRight_Lower` | 1 each | Black | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Upside down, on the bottom tip |
| to print | Winglets | `MH7_WingletLeft`, `MH7_WingletRight` | 1 each | Black | 1 | 3 / 1 | Monotonic line / Concentric | 5 % cubic | 90° | Aligned + painted on the trailing edge | Off, unless warned | Outer, 5 mm | Flat inner end down |
| to print | Flight-controller tray | `MH7_AvionicsTray` | 1 | Black | 4 | default | default | 100 % | default | Aligned | Off | Auto | Upside down |
| to print | Battery tray | `MH7_BatteryTray` | 1 | Black | 4 | default | default | 100 % | default | Aligned | Off | Auto | Upside down |
| to print | Elevon control horns | `MH7_ControlHorn` | 2 | Black | 4 | default | default | 100 % | default | Aligned | Off | Auto | Flat |
| to print | Hatch latch | `MH7_Hatch_LockingLatch` | 1 | Black | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Upside down |

**Black parts in the sun:** black PLA can get close to its softening point (about 55–60 °C). Don't leave the plane in a hot car or out in the sun between flights.

## ABS parts (folder `print-PETG/`; the folder name is historical, print these in ABS)

| Status | Part | File | Qty | Colour | Walls | Top / bottom layers | Top / bottom surface pattern | Infill | Infill direction | Seam | Supports | Brim | Lay on the plate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| to print | Tail (one piece) | `MH7_Empennage-Full` | 1 | White | 1 | 3 / 3 | Monotonic line / Concentric | 10 % cubic | 0° | Aligned | If warned | Outer, 8 mm | Check the preview for the flattest face |
| if reprinting | Tail with wire notch for the V2207 | `MH7_Empennage-Full_V2207notch` | 1 | White | 1 | 3 / 3 | Monotonic line / Concentric | 10 % cubic | 0° | Aligned | If warned | Outer, 8 mm | Check the preview for the flattest face |
| after the Fusion servo edit | Nacelle inboard halves | `MH7_Nacelle_A-Bearing_M3` (+ `_mirrored`) | 1 each | White | 2 | 3 / 3 | Monotonic line / Monotonic line | 20 % cubic | 0° | Aligned | Tree | Outer, 8 mm | Flat split face down (hinge hole points up) |
| after the Fusion servo edit | Nacelle outboard halves | `MH7_Nacelle_B-Bearing_M3` (+ `_mirrored`) | 1 each | White | 2 | 3 / 3 | Monotonic line / Monotonic line | 20 % cubic | 0° | Aligned | Tree | Outer, 8 mm | Flat split face down |
| to print | Motor tilt mount A | `MH7_TiltMount_A-Bearing_M3` (+ `_mirrored`) | 1 each | White | 2 | 3 / 3 | Monotonic line / Monotonic line | 30 % cubic | 0° | Aligned | If warned | Outer, 8 mm | End face down (hinge bore points up) |
| to print | Motor tilt mount B | `MH7_TiltMount_B_M2` (+ `_mirrored`) | 1 each | White | 2 | 3 / 3 | Monotonic line / Monotonic line | 30 % cubic | 0° | Aligned | If warned | Outer, 8 mm | Motor face down |
| to print | Hinge bushings | `LNK_HingeBushing` | 6 | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Flat |
| to print | Tilt horn adapters | `LNK_TiltHornAdapter` | 3 | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Upside down (flat top on the plate) |
| to print | Rod ends (for 1.5 mm rod) | `LNK_RodEnd_1p5mm` | 10 | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Flat |
| to print | Screw spacers | `LNK_ScrewSpacer` | 8 | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Standing up |
| to print | Offset washers (line up a pushrod) | `LNK_OffsetWasher_1mm`, `_2mm`, `_3mm` | 2 each | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Standing up |
| to print | Printed servo horns, elevon | `SRV_HornElevon_o0` … `_o4` (offset 0–4 mm, 4.25 mm bore) | 2 of the offset that lines up | White | 4 | default | default | 100 % | default | Aligned | Tree, build plate only | Outer, 3 mm | Hub side down |
| to print | Printed servo horns, tilt | `SRV_HornTilt_o0` … `_o4` (offset 0–4 mm, 4.25 mm bore) | 2 of the offset that lines up | White | 4 | default | default | 100 % | default | Aligned | Tree, build plate only | Outer, 3 mm | Hub side down |
| backup only | Tail motor risers (EMAX 2807) | `LNK_TailMotorRiser_2807` | 6 | White | 4 | default | default | 100 % | default | Aligned | Off | Outer, 5 mm | Standing up |
| to print | Landing sled + camera pod | `LNK_LandingSled_CamPod` | 1 | White | 3 | 4 / 4 | default | 25 % gyroid | default | Aligned | Tree, build plate only | Outer, 8 mm | Runners down |

## TPU parts (folder `print-TPU/`)

| Status | Part | File | Qty | Colour | Walls | Top / bottom layers | Top / bottom surface pattern | Infill | Infill direction | Seam | Supports | Brim | Lay on the plate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| to print | FC grommets, bottom | `FC_Grommet_Bottom` | 6 | Black | default | default | default | 100 % | default | Aligned | Off | Off | Flat |
| to print | FC grommets, top washer | `FC_Grommet_Top` | 6 | Black | default | default | default | 100 % | default | Aligned | Off | Off | Flat |
| to print | Elevon hinges | `TPU_ElevonHinge` | 8 | Black | default | default | default | 100 % | default | Aligned | Off | Outer, 3 mm | V-shaped end down |

**Quantities include spares:** 2 rod ends, 2 spacers, 1 adapter, 2 bushings, 2 of each grommet and 2 hinges.

**Where these values come from:**
- **MiniHawk's own settings (its README, "3D Printing Guidelines"):** wing, nose, hatch, tail, nacelle and tilt-mount walls, infill, patterns, infill direction and seam.
- **My changes:**
  - 3 top layers instead of 1, so glue faces are closed
  - wall and infill settings for the small parts and the new parts
  - brim widths
