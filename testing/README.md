# Testing: indoor hover bring-up (6 Dec 2026)

Handover for the MiniHawk tilt-rotor. Covers the first hover attempt (it flipped), what we found, what was changed on the flight controller, the test scripts, and what's left before the next hover.

**Status at ~11:00 IST:**
- Motor wiring, elevons and tilt servos are fixed.
- The board arms indoors once a home point is set.
- **Still to do before flying:** re-run the motor test and the armed response check (phases C and B of `fc_checks.py`), then the first tethered hover in QSTABILIZE.

## What's in this folder

| File | What it is |
|---|---|
| `fc_checks.py` | Guided pre-hover check. Reads the output assignment from the board, then walks you through the tests and records PASS/FAIL. |
| `set_home.py` | Run after **every power-up** when flying indoors. Without GPS, ArduPlane won't arm ("AHRS: waiting for home"). |
| `read_params.py` | Downloads every parameter from the board to a `.param` file. |
| `params/IronCoreH7_2026-12-06_indoor_hover.param` | Parameters as of ~11:00 IST: a full read at ~10:30 plus the later fixes listed in its header. Calibration values are specific to our board. |
| `results/fc_checks_2026-12-06_run1.json` | First `fc_checks.py` run: found the motor and elevon problems below. |

## Running the scripts

- Needs Python 3 and `pip install pymavlink`.
- **Close QGroundControl / Mission Planner first.** Only one program can use the board's USB port.
- The port defaults to our board's fixed USB ID on Linux. On another machine set `FC_PORT`, for example `FC_PORT=/dev/ttyACM0` (Linux) or `set FC_PORT=COM5` (Windows).

```bash
python3 set_home.py                 # after every power-up (indoors, no GPS)
python3 fc_checks.py                # all phases: A, then C, then B
python3 fc_checks.py --phase CB     # only motor test + armed response
python3 read_params.py              # save all parameters to params_<date>.param
```

`fc_checks.py` phases. "Left" and "right" always mean **as seen from behind**, nose pointing away from you.

| Phase | Props | What it checks |
|---|---|---|
| A | can stay on, disarmed, QSTABILIZE | Board orientation (roll, pitch, yaw), stick directions and ranges, elevon directions (asks which elevon is up) |
| C | **OFF** | Spins each motor at 8% for 2 s after you type `go`, and asks which one turned. One of the four slots spins nothing (normal for a tri) |
| B | **OFF**, you arm with throttle 30–40% | Tilt the aircraft and move the sticks: the motors must push back the right way. Also asks which nacelle tilts forward on yaw, and the nacelle angles |

It never changes parameters and never arms the aircraft itself. Results go to `fc_checks_results.json`.

## The first hover attempt

It flipped hard to one side as it lifted off. There was no log (SD logging was off, see below). Props were confirmed correct.

**Most likely cause: the two front motors were on each other's outputs.** The motor test showed:
- out1 drives the **left front** motor
- out2 drives the **right front** motor
- out4 drives the **rear** motor

Before the fixes, the board had out1 as right front and out2 as left front. If the ESC wires weren't moved since the flip, every roll correction went the wrong way, which gives exactly that sideways flip at lift-off.

MiniHawk's own reference (`MiniHawk-VTOL-2.0.99/README.md`) is S1 = right motor, S2 = left motor, S4 = rear. Our board now matches **our** wiring instead, via the parameters below.

## Changes made on the flight controller today

| Parameter | Now | Why |
|---|---|---|
| `SERVO1_FUNCTION` | 34 (motor 2, left front) | Motor test: out1 spins the left front motor |
| `SERVO2_FUNCTION` | 33 (motor 1, right front) | Motor test: out2 spins the right front motor |
| `SERVO4_FUNCTION` | 36 (motor 4, rear) | Motor test: out4 spins the rear motor |
| `SERVO5_FUNCTION` | 78 (right elevon) | Roll moved the elevons the wrong way, pitch was right, so left and right were swapped |
| `SERVO6_FUNCTION` | 77 (left elevon) | Same |
| `SERVO7_REVERSED` | 0 (right tilt) | Nacelles were flat in QSTABILIZE and vertical in MANUAL. Now vertical in QSTABILIZE (checked by eye) |
| `SERVO8_REVERSED` | 1 (left tilt) | Same |
| `RC6_OPTION` | 0 | Was 209 (VTOL forward throttle). RC6 sits at 1500, which tilted the motors about 8° forward in hover |
| `BATT_CAPACITY` | 2200 | Was 1000 |
| `LOG_BACKEND_TYPE` | 0 | The SD card doesn't mount, and with logging on the board may refuse to arm |
| `GPS1_TYPE` | 0 | Indoor test, no GPS |
| `COMPASS_ENABLE` | 0 | Indoors the compass is unreliable ("EKF3 yaw inconsistent 69°") |
| `EK3_SRC1_POSXY/VELXY/POSZ/VELZ/YAW` | 0/0/1/0/0 | No-GPS sources (barometer altitude only) |
| `AHRS_EKF_TYPE` | 0 (DCM) | Set by the team for indoor testing. EKF3 (3) is the better choice if it arms without GPS |

**Current output map:**

| Output | Function | Reversed |
|---|---|---|
| out1 | Left front motor (34) | – |
| out2 | Right front motor (33) | – |
| out4 | Rear motor (36) | – |
| out5 | Right elevon (78) | yes |
| out6 | Left elevon (77) | no |
| out7 | Right tilt (76) | no |
| out8 | Left tilt (75) | yes |

**Spin directions** (MiniHawk standard, as installed): left front CW, right front CCW, rear CCW.

## What passed (run 1, before the fixes above)

- Board orientation: roll, pitch and yaw all respond the right way. `AHRS_ORIENTATION 0` is correct.
- Sticks: roll, pitch, yaw and throttle directions are correct, with the full 1000–2000 range.
- Both nacelles vertical in QSTABILIZE (after the tilt reverse fix).
- Elevon pitch direction correct (stick back → both up).

## Still to do

1. **Re-run `fc_checks.py --phase CB`** with props off. All three motor tests must pass, and every phase B step must pass. Phase B never ran: the board wouldn't arm without a home point.
2. Quick elevon check by eye after the swap: roll stick right → **right** elevon up.
3. First hover. Run `set_home.py` first. Stay in QSTABILIZE only.
   - Hard floor, tethered if possible.
   - Raise the throttle **briskly** through 40–50% so it lifts off cleanly. A slow throttle-up on the ground winds up the controller's I-term and tips the aircraft over.
   - If it tilts before lifting off, cut the throttle or flip RC7 (motor emergency stop).
   - Hover at about 0.5–2 m. Expect a slow yaw drift: there's no compass, so correct it with the yaw stick.
   - Afterwards, check motors, ESCs and servos for heat.
4. Try `AHRS_EKF_TYPE 3` (EKF3 with the no-GPS sources above) in place of DCM. DCM is fine for a gentle hover, but less accurate when the aircraft accelerates.

## How yaw works in hover (vectored yaw, `Q_TILT_TYPE 2`)

The two front props spin in opposite directions and cancel each other's torque, but the rear prop's torque is unopposed. ArduPilot yaws, and cancels that torque, by tilting the front nacelles in opposite directions:
- Nose-right command: **left** nacelle forward, right back.
- Nose-left command: **right** nacelle forward, left back.

Steady hover needs only about 2° of opposite tilt, which the yaw I-term learns in a couple of seconds. A reversed tilt servo makes the aircraft **spin**, not flip.

**Tilt range limit:** our servos give about 62° of travel (vertical to about 30° from horizontal). ArduPilot assumes 104° (`Q_TILT_YAW_ANGLE` 14° back + 90° forward), so yaw authority is about 60% of what it expects. That's fine for a hover and for the 30–45° forward demo.

## Known issues, parked

- **SD card doesn't mount.**
  - The board definition's SD lines are identical to EDITHFPV's, and the firmware does support SD: the board's file system reports "volume not mounted". Slowing the SD clock (`BRD_SD_SLOWDOWN 2`) didn't help (set back to 0).
  - Most likely cause: the card isn't FAT32. Check with `lsblk -f`, reformat FAT32 and insert with the board unpowered.
  - Then set `LOG_BACKEND_TYPE 1`. We need logs to tune.
- **Elevon throw is lopsided and halved.** Left elevon range 800–2000 with trim 1300; right 800–2200 with trim 1302. That gives 500 µs one way and 700–900 µs the other, and `MIXING_GAIN 0.5` halves it again. This is why the elevons sometimes don't move enough. It doesn't matter in hover.
- **Pushing the nose down by hand didn't visibly move the elevons** (disarmed, QSTABILIZE). Pitch stick does move them. Recheck when the elevon throw is fixed.
- **RC6 reads 1500** (no switch assigned). It's harmless now that `RC6_OPTION` is 0.
- **Battery failsafe:** `BATT_FS_LOW_ACT` is 0 (off) and `BATT_LOW_VOLT` is 14.4 V. Set a low-battery action before longer flights.
- **One motor burned earlier during ESC calibration.** Confirm it was replaced or measure its windings: each lead to the stator should read OL.

## Hardware notes

- **Board:** EdithFPV IronCore H7 Plus with our own ArduPlane 4.7.3 build (`design/firmware/IronCoreH7/`). **Never use auto-detect to flash it.**
- **Board ID 7131:** belongs to a different board officially. The USB device shows up as "ArduPilot IronCoreH7".
- **Mode switch (RC5):** QSTABILIZE / QHOVER / QLAND. RC7 is motor emergency stop (low = motors allowed).
- **Home point:** `set_home.py` uses a fixed point near campus (17.4455, 78.3489, 540 m). It's only a reference for arming and isn't used for navigation in QSTABILIZE.
