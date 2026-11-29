# flow5 Step by Step: Choosing the Airfoil

Menu and button names are taken from your installed flow5 (version 7.70). If something isn't where this says, the name is the same, so check the other menus.

**What you are doing, in one paragraph.** An airfoil is the 2D cross-section of the wing. flow5 first tests each airfoil in 2D and stores the results as a *polar*: a table of lift (CL), drag (CD) and pitching moment (Cm) at each angle of attack (α). Then you draw the 3D wing using that airfoil, and flow5 combines the polars into whole-wing results. From those you read how fast the plane trims and where the CG must go. Do this once per airfoil, then compare.

**Wing to model:**

| Item | Value |
|---|---|
| Span | 900 mm |
| Root chord | 240 mm |
| Tip chord | 200 mm |
| Tip leading-edge offset (sweep) | 20 mm back |
| Tip twist (washout) | −1.5° |
| Mass | 1.27 kg |
| Airfoils to compare | `mh45`, `mh60`, `mh61`, `s5010`, `eh2010` (in `design/airfoils/`) |

---

## Part 1: Test the airfoils in 2D (about 30 minutes)

### Step 1. Open the foil module
**Module** menu → **XDirect** (the foil direct analysis module).

### Step 2. Load the five airfoils
**File** → **Load foil(s) from .dat file** → select the 5 files listed above.

### Step 3. Clean up each airfoil
Do this for each foil: select it in the list on the left, then use the **Foil** menu.
1. **De-rotate and normalize**: sets the chord to exactly 1 and the chord line flat.
2. **Refine globally**: set about **200 panels**. More panels give more accurate results.
3. **Set T.E. gap**: set **0.5%**. A printer cannot make a razor-thin trailing edge, so analyse the edge you will actually print (about 1 mm).

Each change may save a new copy of the foil. If it asks for a name, add `_te` (for example `mh45_te`), and **use the `_te` versions from now on**.

### Step 4. Run the batch analysis (fixed Reynolds numbers)
**Analysis** → **Batch analysis**. Set:

| Setting | Value |
|---|---|
| Foils | the five `_te` foils |
| Polar type | **Fixed speed polar** (this is "Type 1") |
| Reynolds numbers to analyze | 40000, 60000, 80000, 100000, 130000, 160000, 200000, 250000, 300000, 400000 |
| Mach | 0 |
| NCrit | 9 |
| α (alpha) range | −6 to 14, increment 0.5 |

Click to run and wait; it takes a few minutes.

You need every Reynolds number on this list: Part 2 looks up these polars at each point along the span and at each flight speed. If one is missing, the 3D results will have gaps.

### Step 5. Run one more polar (fixed lift)
**Analysis** → **Batch analysis** again. Choose **Fixed lift polar** (this is "Type 2") and set **Re.sqrt(Cl) = 138000**.

This value comes from `wing_sizing.py` for 900 mm span, 220 mm mean chord and 1.27 kg. It makes each airfoil fly at the speed it would really fly at for our weight, which is the fairest comparison.

### Step 6. Look at the graphs
Switch to the polar view; the tooltip reads "Switch to the display of polar graphs". To change what a graph shows, right-click it → **Graph settings** and pick the X and Y variables. Make these three graphs, using the **Re = 160000** polars:

| Graph (Y vs X) | What good looks like |
|---|---|
| **Cm vs Alpha** | The line sits between 0 and +0.02. If it is clearly below 0, that airfoil makes the plane want to pitch nose-down; cross it off. |
| **Cl vs Alpha** | A high peak with a rounded top. A sharp drop after the peak means a sudden stall. |
| **Cl/Cd vs Cl** | The highest values for CL between 0.4 and 0.8. That is the efficiency in cruise. |

**Keep the 2 or 3 best airfoils for Part 2.** If in doubt, keep MH 45; it is the one MiniHawk flies.

---

## Part 2: Test the 3D wing (about 1 hour)

### Step 7. Open the plane module
**Module** → **Plane design** (the wing/plane design and analysis module).

### Step 8. Make the wing
1. **Plane** → **Define a new default plane**.
2. In the plane editor, **delete the elevator and the fin**. Keep only the **Main wing**. A flying wing has no tail, and the fins do not change the pitch results.
3. Edit the main wing's **Sections** table. Make 2 rows:

| y (mm) | chord (mm) | offset (mm) | dihedral | twist | foil | x-panels | y-panels |
|---|---|---|---|---|---|---|---|
| 0 | 240 | 0 | 0 | 0 | mh45_te | 15 | 20 |
| 450 | 200 | 20 | 0 | −1.5 | mh45_te | 15 | — |

`y` is the distance from the centre line. `offset` is how far back the leading edge sits, and gives the sweep. The wing is mirrored automatically, so 450 mm here gives 900 mm of total span.

4. Name the plane after the airfoil, for example `wing_mh45`.

### Step 9. Give it a mass and a CG
**Plane** → **Define the inertia for the active plane**. Add one point mass of **1.27 kg** at x = **55 mm** (measured back from the root leading edge), y = 0, z = 0.

55 mm is a starting guess. In Step 12 you will move it to the right place.

### Step 10. Define the analysis
**Analysis** → **Add a T123 analysis**. Set:

| Setting | Value |
|---|---|
| Polar type | **Fixed lift polar** (Type 2): for each angle, flow5 finds the speed at which the wing carries 1.27 kg |
| Analysis method | VLM (vortex lattice) |
| Viscous | **on**: this uses the airfoil polars from Part 1 for drag |
| Fluid | **From altitude and temperature**: 540 m, 32 °C (Hyderabad) |

Then set the operating range: **α from −2 to 10, increment 0.5**, and click **Calculate**.

### Step 11. Read the result
Make two graphs:
- **Cm vs Alpha.** The line must slope **downward** as α increases. That means the wing is stable. If it slopes upward, the CG is too far back.
- **VInf vs Alpha** (speed). Find the α where Cm = 0; that is the trim point. Read the speed at that α; that is the speed the plane naturally wants to fly at.

### Step 12. Find the right CG position
1. Go back to Step 9 and move the CG **back** in 5 mm steps (60, 65, 70 mm and so on). Re-run Step 10 each time.
2. The Cm vs Alpha line gets flatter each time. The x where it goes **flat** (zero slope) is the **neutral point**. Write it down.
3. Set the final CG at **neutral point − 15 mm**, which is 7% of the 220 mm mean chord. This is your **static margin**: enough to be stable without being sluggish.
4. Re-run once with that CG, and note the **trim speed** and the **Cl/Cd at trim**.

### Step 13. Repeat for the other airfoils
Duplicate the plane, change the foil in both rows of the sections table, and repeat Steps 9–12. Fill in this table:

| Airfoil | Neutral point (mm) | CG used (mm) | Trim speed (m/s) | Cl/Cd at trim |
|---|---|---|---|---|
| MH 45 | | | | |
| … | | | | |

**How to pick:** the trim speed should be **about 14–17 m/s** (this wing stalls at about 12 m/s on its own), and among those, choose the **highest Cl/Cd**.
- **Trim speed much higher than 17 m/s:** the airfoil is too reflexed. Its tail-up shape pushes the nose down so hard that the wing only balances at very low lift, which means high speed.
- **Trim speed lower than 14 m/s, or Cm never crosses 0 at a positive CL:** it is not reflexed enough.

Send me the filled table, or screenshots of the Cm and VInf graphs, and I'll check them with you.

---

## What the results feed into
- **The CG from Step 12** fixes where the rotors go. The front pivots sit ℓ_f ahead of that CG, and the rear motor 2ℓ_f behind it. That's the CAD job.
- **Elevon trim** comes later. When you need it, the elevon is modelled as a flap on the foil (**Foil** → **Set flap**).
