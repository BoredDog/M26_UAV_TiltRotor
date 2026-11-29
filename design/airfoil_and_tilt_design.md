# Wing Airfoil and Tilt Mechanism: Design Notes

> **Update 11 Nov:** the wing is now 900 mm span with 240/200 mm root/tip chords, sized for the 120 × 60 m field. For the wing, use `flow5_guide.md` and `wing_build.md`. The tilt-mechanism section (4) below still applies.

Inputs come from `UAV_Best_Team_Final.pdf`:
- 800 mm span flying wing, all-up weight (AUW) 1.2–1.5 kg.
- 3 × T-Motor V2207 V3 2550 KV motors with 5152 tri-blade props on 4S. Each gives 1392 g of thrust at 100% and about 462 g in hover.
- MG90S servos for tilt.

Change the inputs at the top of each script and re-run it. The scripts use only the Python standard library.

| Script | What it gives |
|---|---|
| `wing_sizing.py` | Air density, wing loading, stall speed, Reynolds numbers, cruise CL, and the Re√CL value for flow5 |
| `airfoil_screen.py airfoils/*.dat` | Thickness, camber, zero-lift angle and Cm0 for each airfoil, used to pre-screen before flow5 |
| `tilt_loads.py` | The torque each tilt servo must hold, and the servo stall torque needed |

The `airfoils/` folder holds 24 candidate airfoil files from the UIUC database, ready to import into flow5.

---

## 1. What the wing has to do

Air density at Hyderabad (540 m, 32 °C) is **1.085 kg/m³**, about 11% below sea level. That raises every speed below.

| Wing (800 mm span) | Area | Stall speed at 1.35 kg (CL_max 0.8) | Wing-only cruise (1.3 × stall) |
|---|---|---|---|
| 195 mm chord (MiniHawk) | 15.6 dm² | **14.0 m/s** | 18 m/s |
| 225 mm chord | 18.0 dm² | 13.0 m/s | 17 m/s |
| 250 mm chord | 20.0 dm² | 12.4 m/s | 16 m/s |
| 1000 mm span × 250 mm | 25.0 dm² | ~11 m/s | 14 m/s |

What this means:
- **The wing cannot hold the aircraft up at football-field speeds.** At 8–12 m/s the wing would need CL 1.1–2.5, so the rotors carry the rest. That is fine for the 45° demo, which is a partly rotor-borne flight condition anyway. But fully wing-borne cruise needs about 17–18 m/s, which crosses a 100 m field in about 6 s.
- **Weight matters more than airfoil choice.** MiniHawk flies the same 15.6 dm² wing at 1.0–1.2 kg; we are at 1.2–1.5 kg. Each 100 g saved helps more than any airfoil change.
- **To fly slower,** increase the chord or the span before the wing is printed. Span and chord are not deliverables, so they can still change. Weight and wing area are a decision for the team; rerun `wing_sizing.py` with your chosen values.

**Numbers for flow5:**
- **Reynolds number range:** 60,000 (tip, slow) to 250,000 (root, fast). At 15 m/s on a 195 mm chord, Re ≈ 170,000.
- **Re√CL for a fixed-lift (Type 2) foil polar:** about 142,000 at 1.35 kg with a 195 mm chord. Use the value the script prints for your final mass and chord.

---

## 2. Airfoil shortlist

A tailless plank has no tailplane to balance the wing's nose-down pitching moment, so the airfoil itself must be close to self-balancing. Its pitching moment at zero lift, **Cm0, should be about 0 to +0.02**; these are called reflexed airfoils. A swept wing with washout can use slightly negative Cm0.

Thin-airfoil-theory pre-screen (inviscid, for ranking only; flow5 gives the real numbers):

| Airfoil | t/c | Camber | Cm0 (inviscid) | Why it is on the list |
|---|---|---|---|---|
| **MH 45** | 9.9% | 1.7% | +0.006 | Used on MiniHawk, a proven baseline |
| **MH 60** | 10.1% | 1.8% | +0.006 | Hepperle flying-wing section with a bit more camber, so a higher CL_max |
| **MH 61** | 10.2% | 1.5% | +0.018 | More reflex: more pitch stability for an unswept plank, slightly more drag |
| **S5010** | 9.8% | 2.3% | +0.008 | Selig tailless section designed for Re ~100k |
| **EH 2.0/10** | 10.1% | 2.0% | 0.000 | Horten-style section designed for exactly zero moment (the screen reproduces this, which validates the method) |

Rejected:
- **Too nose-down (Cm0 below −0.02):** MH 43, E328, E334, AG455ct.
- **Too thin for a spar and for printing with LW-PLA:** AG455ct (6.5%), MH 43/64 and E182/184 (about 8.5%).
- **Heavily reflexed (Cm0 +0.035 to +0.054):** E186, E325 and E330 are stable but lose CL_max and add drag.

Thickness check: 10% of a 195 mm chord is about 19 mm of depth. That leaves room for a 4–6 mm carbon spar tube and printed ribs.

---

## 3. flow5 procedure

flow5 follows the XFLR5 workflow. If a menu name below differs in your version, look for the same concept.

### A. Prepare the foils
1. Import the five shortlisted files from `design/airfoils/`.
2. **Repanel** each one to about 160–200 panels, with refinement at the leading edge.
3. **Thicken the trailing edge** to about 0.5% of chord (about 1 mm). An FDM printer cannot print a knife-edge, and a thicker trailing edge changes drag and Cm, so analyse the shape you will actually print.

### B. Type 1 batch polars (fixed Reynolds number)
- **Reynolds numbers:** 50k, 75k, 100k, 150k, 200k, 250k, 300k.
- **Angle of attack (α):** −6° to +14° in steps of 0.5°.
- **Ncrit:** run once at 9 (smooth surface), then repeat at 5. Printed layer lines trip the boundary layer early. If an airfoil's performance changes a lot between the two runs, it is sensitive to surface finish, which is bad for a printed wing.

You need this full Reynolds range because the 3D wing analysis in step E interpolates these polars along the span.

### C. Type 2 polar (fixed lift)
- Set Re√CL to the value from `wing_sizing.py` (about 142,000).
- This compares all candidates at the real flight condition.

### D. Compare the airfoils and score them
| Criterion | Where to look | What you want |
|---|---|---|
| Cm at cruise CL (0.4–0.7) | Cm vs CL | About 0 to +0.02 |
| Efficiency at cruise | CL/CD vs CL | Highest in the 0.4–0.7 band |
| CL_max | CL vs α at Re 100k | Higher means lower stall speed |
| Stall shape | CL vs α beyond the peak | A gentle, rounded top, not a sharp drop |
| Robustness | Ncrit 9 vs Ncrit 5 | Small difference |

Use MH 45 as the reference. Prefer an airfoil only if it clearly beats MH 45 on CL_max or stall shape without becoming more nose-down.

### E. 3D wing (flow5 plane module)
1. **Planform:** 800 mm span with your root and tip chords. Use 0–10° sweep and −1° to −2° washout at the tip (protects against tip stall).
2. **Elevons:** 20–25% of the chord, over the outer 60–70% of each half-span.
3. **Fins:** add the twin fins.
4. **Analysis:** run a Type 2 (fixed lift) plane polar at 1.35 kg, using VLM or panels with viscous drag interpolated from the step B polars.
5. **Read the results:**
   - **Cm vs α** must slope downward and cross Cm = 0 at a positive CL. That crossing is the trim point.
   - **Trim CL** should be about 0.5 at 15–18 m/s. If it comes out too low, choose a more reflexed airfoil (for example MH 61), add a little sweep and washout, or plan on some up-elevon trim.
   - **Neutral point (XNP):** read it from the stability or Type 7 analysis. **Put the CG 5–10% of the mean aerodynamic chord (MAC) ahead of XNP.**

### F. Tie the aerodynamics to the rotors
The CG has two jobs:
- In hover, with three identical motors, it must sit where ℓ_r = 2ℓ_f.
- In forward flight, it must sit at XNP minus the static margin.

So **find the CG from flow5 first, then place the rotors around it.** The front tilt pivots go ℓ_f ahead of the CG, and the rear motor goes 2ℓ_f behind it. If you do this the other way round, you will end up adding ballast.

---

## 4. Tilt mechanism: will the servo hold the thrust?

**Short answer:** it will, if the pivot sits on the thrust line. Then thrust puts almost no load on the servo, and the servo only fights gyroscopic and aerodynamic moments. If the motor is offset from the pivot, thrust alone can stall an MG90S.

Output of `tilt_loads.py`, per nacelle, about the pivot:

| Load | kg·cm |
|---|---|
| Gyroscopic: 4 rad/s roll in hover (or yaw in forward flight), full throttle | 0.90 |
| Nacelle weight × 3 g (gusts, firm landing) | 0.49 |
| Propeller normal force at 12 m/s and 45° tilt | 0.69 |
| **Thrust (1392 g) × offset e:** e = 0 mm | 0 |
| e = 3 mm | 0.42 |
| e = 10 mm | 1.39 |
| e = 20 mm | 2.78 |
| **Worst case, all loads together, e = 3 mm** | **2.5** |

For comparison, the MG90S stalls at **1.8 kg·cm at 4.8 V and 2.2 kg·cm at 6 V**, and a servo should not hold more than about half its stall torque for long periods. The gyroscopic load only appears during fast body rotation, and the aerodynamic load only in tilted flight. Steady hover load at e = 3 mm is only about 0.14 kg·cm.

### Design rules
1. **Put the pivot axis on the motor's spin axis, with e ≤ 2–3 mm.** Our nacelle drawing already does this: the pivot sits below the motor on the same axis. Avoid hinging a flat motor plate along one edge, which typically gives a 10–20 mm offset.
2. **Keep the nacelle short.** A shorter distance from the pivot to the prop and to the nacelle's CG reduces the weight and aerodynamic moments. Keep enough prop clearance at both tilt limits.
3. **Support the pivot on both sides,** using a fork or yoke with two small flanged bearings on a 3 mm steel or 4 mm carbon shaft. Thrust then goes through the bearings into the boom. **The servo spline must never be the pivot.**
4. **The tilt range must go past vertical.** Vectored yaw (`Q_TILT_TYPE = 2`) tilts the motors backward past vertical to make yaw, by `Q_TILT_YAW_ANGLE` (MiniHawk uses 14°). Put the hover-side end stop at about −12° to −15°, not at 0°. The total mechanical range becomes about 0–105°, which still covers the required 0–90°. Slide 11 of the final deck says "Hard end stops at 0 and 90°"; correct this in the report.
5. **Use a rigid linkage:** ball links, no slop. Binding clevises are what burned MiniHawk's tilt servos.

### Servo choice
- **Requirement:** digital, metal gear, **stall torque ≥ 5 kg·cm at 6 V** (2× margin on the worst case), ≤ 0.12 s/60°, ≤ 25 g, ball-bearing output.
- **MG90S does not meet this if mounted directly** (2.2 kg·cm). Cheap units are also known for backlash and jitter, which shows up as yaw wobble when the tilt servos also steer yaw.
- **If you must keep the MG90S,** drive the nacelle through a 1.5:1 reduction (linkage or gears) at 6 V. That gives about 3.3 kg·cm and divides servo backlash by 1.5. It needs about 160° of servo travel, so check your servo's real travel range first.
- **Reference point:** MiniHawk flies with HS-5065MG servos (about 2.2 kg·cm) on a 1.0–1.2 kg aircraft. Direct 2 kg·cm drive can work, but only with a well-aligned pivot and with less margin than we want.
- **Power:** run the servos at 6 V from a separate BEC rated 3–5 A.

### Bench tests (aircraft tied down, props on, people clear)
1. Run full throttle for 60 s at 0°, 45° and 90°. The tilt angle must stay within ±1° of the target. The servo must not buzz, and should be only slightly warm afterwards. Log servo current if you can.
2. At hover throttle, roll and yaw the tied-down frame by hand quickly. Watch whether the nacelle visibly deflects; that is the gyroscopic load.
3. Measure e (the offset between the thrust line and the pivot) on the printed part, and re-run `tilt_loads.py` with the measured value.

---

## 5. Open decisions for the team
- **Wing size vs weight:** keep 800 mm × 195 mm (stall about 14 m/s), or enlarge the wing.
- **Final airfoil:** from the flow5 comparison in section 3D.
- **Tilt servo:** MG90S with a 1.5:1 reduction, or a ≥ 5 kg·cm servo mounted directly.
- **Hover-side end stop:** at about −12° to −15° to allow vectored yaw.
