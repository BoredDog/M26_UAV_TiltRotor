# Flight-controller grommets (TPU)

Replacements for the rubber grommets that came with the Ironcore H7. They fit a board with 4 mm holes on a 30.5 × 30.5 mm pattern, 1.6 mm thick, held with M3 screws. Made by `design/cad/hinge_grommet_parts.cpp`.

| Part | File | Print |
|---|---|---|
| Bottom: cushion under the board + neck through the board hole | `FC_Grommet_Bottom` | 4 (+ 2 spare) |
| Top washer | `FC_Grommet_Top` | 4 (+ 2 spare) |

**Sizes:**
- **Bottom:** 6.5 mm cushion, 2.5 mm tall, with a 3.9 mm neck 1.4 mm long that sits inside the board hole.
- **Top washer:** 6.5 mm across, 1.5 mm thick.
- **Hole:** 3.2 mm in both, so the M3 screw never touches the board. Only TPU touches it, which is what isolates the vibration.

**Stack, from the tray up:** tray → bottom grommet → board (the neck goes into the board hole) → top washer → screw head.

## Printing (P1S)
- **Filament:** Generic TPU (or TPU 95A). Feed it from an external spool, not the AMS.
- **Settings:** 0.2 mm layers, 100 % infill. Use the profile's slow speed, because TPU needs it.
- **Orientation:** as they come (flat side down).

## Screws
The stack is about 8 mm (tray 2.4 + grommet 2.5 + board 1.6 + washer 1.5), so you need **M3 × 10–12**.
- An M3 × 40 is far too long. Cut it down, or use a shorter screw with a nut under the tray.
- Tighten only until the top washer just starts to squash. A grommet squeezed hard stops isolating vibration.

# Elevon hinges (TPU)

`TPU_ElevonHinge`: print **8** (3 per wing + 2 spare).

**Why:** MiniHawk's elevons hinge on a thin strip of PLA printed into the wing. Every flex work-hardens it, and it eventually cracks. TPU bends without work-hardening.

**What it is:**
- A small V, 10 mm wide, with two 7.5 mm leaves, 0.8 mm thick, opening at 125°.
- It fits the three diamond-shaped pockets on each wing's hinge line.
- Each pocket is a widened stretch of the elevon groove: two sloped faces (about 25° on the elevon side, 30° on the wing side) with a 1.5–2.5 mm gap at the bottom, where MiniHawk leaves out the printed hinge strip.
- The two leaves glue onto the two sloped faces, and the corner of the V sits in that bottom gap. The TPU corner is what bends when the elevon moves.
- It's symmetric, so it can't go in backwards.

**Printing:** Generic TPU, external spool. Lay it on its flat end (the V shape on the plate, standing 10 mm tall). Use 0.2 mm layers and 100 % infill (the leaves are only 2 lines thick anyway).

**Fitting:**
1. Clean out any stringing in the pockets (MiniHawk step 1).
2. Dry-fit a hinge. The corner of the V goes into the bottom gap, and the leaves lie on the sloped faces, below the wing surface. Trim the leaf ends with scissors if they stick out.
3. Glue with medium CA plus accelerator, or with hot glue. Both hold on TPU. Glue the leaves only, **not the corner**, so it can still bend.
4. Do all three pockets on a wing, then cut the elevon free at its two ends (MiniHawk step 2: only short slots at each end, not the whole elevon).
5. Work the elevon up and down a few times. If the printed PLA hinge strip between the pockets cracks later, the TPU hinges carry the elevon.

**Backup:** a strip of 3M Transpore tape along the hinge line on both sides, as MiniHawk also suggests.
