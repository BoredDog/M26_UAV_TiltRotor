# M26 UAV: tilt-rotor VTOL (MiniHawk build)

A remote-controlled **tricopter tilt-rotor flying wing**: two front motors that tilt from hover to forward flight, and one fixed rear motor. Built for *Introduction to UAV Design* (Project 15, Tilt-Rotor VTOL) by UAV Best Team.

The airframe is [MiniHawk-VTOL](https://github.com/StephenCarlson/MiniHawk-VTOL) by Stephen Carlson, with as few changes as possible, so that it fits the parts we have:

| Changed | Why |
|---|---|
| **8 mm square carbon spar** instead of MiniHawk's 7 mm round slot | That's the spar we have |
| **No bearings, clevises, ball links or threaded rods** | Replaced by printed parts: rod ends on 1.5 mm carbon rod, a servo-horn adapter, bushings, and an M3 × 40 screw as the tilt hinge |
| **TPU elevon hinges** | MiniHawk's printed PLA hinge strip cracks over time |
| **Landing sled with an ESP32-CAM pod** | Belly camera for the demo |
| **TPU flight-controller grommets** | Replace the lost rubber ones |
| **Flight controller: EDITHFPV IronCore H7 Plus** with our own ArduPlane 4.7.3 build | ArduPilot publishes no Plane firmware for this board |
| **PLA, ABS and TPU only; CA glue only** | Materials available in the lab |

---

## Contents

| Folder / file | What's in it |
|---|---|
| [`MiniHawk-VTOL-2.0.99/PRINT_LIST.md`](MiniHawk-VTOL-2.0.99/PRINT_LIST.md) | **Every part to print**: file, quantity, colour and all Bambu Studio settings |
| [`MiniHawk-VTOL-2.0.99/ASSEMBLY.md`](MiniHawk-VTOL-2.0.99/ASSEMBLY.md) | **Build order**, step by step |
| [`MiniHawk-VTOL-2.0.99/print-PLA/`](MiniHawk-VTOL-2.0.99/print-PLA/) | Wings, nose, hatch, fins, winglets, trays (STL + STEP). README covers settings, orientation and joining the wings |
| [`MiniHawk-VTOL-2.0.99/print-PETG/`](MiniHawk-VTOL-2.0.99/print-PETG/) | **Print these in ABS** (the folder name is historical): nacelles, tilt mounts, tail, rod ends, horn adapters, bushings, landing sled. README covers the linkage and the hinge |
| [`MiniHawk-VTOL-2.0.99/print-TPU/`](MiniHawk-VTOL-2.0.99/print-TPU/) | Flight-controller grommets and elevon hinges |
| [`design/firmware/IronCoreH7/`](design/firmware/IronCoreH7/) | **ArduPlane firmware for the flight controller**, our parameter file, and the script that loads it |
| [`design/cad/`](design/cad/) | OpenCascade programs that made every modified part (C++), plus STL→STEP tools |
| [`design/`](design/) | Sizing and analysis scripts (wing, spar, tilt loads), airfoil data, design notes |
| [`slides/`](slides/) | Proposal presentation (LaTeX, PDF, PPTX) |
| `MiniHawk-VTOL-2.0.99/STEP-clean/`, `stl-SourceFiles/` | MiniHawk's original parts, as STL and STEP for Fusion |
| `MiniHawk-VTOL-2.0.99/README.md` | MiniHawk's original build guide and ArduPlane notes |

---

## Hardware

| Item | Part |
|---|---|
| Flight controller | EDITHFPV IronCore H7 Plus (STM32H743, 2 × BMI270, BMP280, 30.5 mm mounting) |
| Motors | 3 × T-Motor V2207 |
| ESCs | 3 separate ESCs |
| Servos | 4 × MG90S (2 tilt, 2 elevon) |
| Receiver | FlySky FS-iA10B (iBUS) |
| Battery | 4S 1000 mAh LiPo (XT60) |
| Servo power | 5 V UBEC |
| Camera | ESP32-CAM (in the landing-sled pod) |
| GPS | Foxeer M10Q (QMC5883L compass), on T2/R2 = UART2 / SERIAL1. If it isn't detected on USB alone, plug in the battery (props off) and power-cycle: on 4 Dec it only started sending after that |
| Spar | 8 × 8 mm pultruded carbon square tube, cut to about 638 mm |
| Pushrods | 1.5 mm solid carbon rod, M2 × 10 screws as pivots |
| Tilt hinges | M3 × 40 screws |

---

## Wiring

### The board's pads

![IronCore H7 Plus pads](https://docs.edsystems.in/H7plus/Layout%202.png)

*(Picture: EDITHFPV.)*

| Pads | Where | Label on the board |
|---|---|---|
| **M1–M4** outputs | Top edge, next to the white 8-pin plug | `4 3 2 1 G` |
| **M5–M8** outputs | Left edge, above USB-C | `G 5 6 7 8` |
| **8-pin ESC plug** | Top edge | `G B 4 3 2 1 R7 C` = GND, **VBAT**, M4, M3, M2, M1, ESC telemetry, current |
| **Receiver input** | Right edge, top | `RCIN`, with `5V` and `GN` next to it |
| GPS | Right edge | `T2`, `R2` (data), `SD`, `SC` (compass), `5V`, `GN`; `T8`/`R8` unused |
| 5 V / GND | Bottom edge (several) | `5V`, `GN` |

**The only battery input is the `B` (VBAT) pin of the 8-pin ESC plug.** The board needs it to power itself and to measure battery voltage. Use the cable that came with the board: its GND and VBAT wires go to the battery, and its M1, M2 and M4 wires can carry the ESC signals.

### What connects where

| From | Wire | To |
|---|---|---|
| Battery XT60 | + and − | All 3 ESCs' power leads, the UBEC input, and the board's **VBAT + GND** (8-pin cable). One XT60 → 5-way harness, or a small power board |
| Right front ESC | signal | **M1** |
| Left front ESC | signal | **M2** |
| *(nothing)* | | M3 |
| Rear ESC | signal | **M4** |
| Each ESC | ground | a **G** pad (or the cable's GND) |
| Each ESC | red BEC wire, if it has one | **nothing**: tape it off |
| Left tilt servo | signal | **M5** |
| Right tilt servo | signal | **M6** |
| Left elevon servo | signal | **M7** |
| Right elevon servo | signal | **M8** |
| All 4 servos | red (+) | **UBEC 5 V output**. Never the board's 5 V pads |
| All 4 servos | brown/black (−) | **UBEC ground**, which must also connect to a board **G** pad (shared ground) |
| FS-iA10B **iBUS servo port** | signal | **RCIN** |
| FS-iA10B iBUS port | + / − | board **5V / GN** next to RCIN |
| ESP32-CAM | 5V / GND | a board **5V / GN** pad, through the 7 mm hole in the sled saddle |
| GPS M10Q | TX → `R2`, RX → `T2`, GND → `GN`, 5V → `5V`, SCL → `SC`, SDA → `SD` | right edge |

```
                 4S LiPo (XT60)
                       │
      ┌───────┬────────┼─────────┬──────────────┐
      ▼       ▼        ▼         ▼              ▼
  ESC right  ESC left  ESC rear  UBEC 5 V   board VBAT+GND
      │       │        │         │          (8-pin cable)
   signal  signal   signal       ├── + ──► 4 servo red wires
      ▼       ▼        ▼         └── − ──► 4 servo grounds ──► board G
     M1      M2       M4

  M5 left tilt   M6 right tilt   M7 left elevon   M8 right elevon   (signal only)
  FS-iA10B iBUS ──► RCIN, powered from the 5V / GN pads beside it
```

**Before the first power-up:** props off, check polarity on every connector, and plug the battery in through a smoke stopper or fuse if you have one.

---

## Flight-controller setup

Everything for this is in [`design/firmware/IronCoreH7/`](design/firmware/IronCoreH7/). Use **QGroundControl** on macOS or Linux (Mission Planner is Windows-only).

### 1. Flash ArduPlane
The board ships with EDITHFPV's ArduCopter. ArduPilot has no ArduPlane build for this board, so we built one from the board definition stored inside EDITHFPV's firmware.

1. QGroundControl → **Q** icon → **Vehicle Configuration** → **Firmware**. Leave **Advanced unticked**.
2. Plug the board in. Click **Flash**, then unplug and replug when asked.
3. Choose **ArduPilot → custom firmware file** → `arduplane_IronCoreH7_4.7.3.apj`.

> ⚠️ **Never let a ground station pick firmware automatically for this board.** Its board ID (7131) officially belongs to a different board, the CoreWing F405, whose firmware this board would accept but can't run. To go back to stock, flash EDITHFPV's `arducopter.apj`.
> ⚠️ Don't use **Flash ChibiOS Bootloader** (shown with Advanced ticked).

### 2. Load the MiniHawk settings
[`MiniHawk_IronCoreH7.param`](design/firmware/IronCoreH7/MiniHawk_IronCoreH7.param) holds MiniHawk's VTOL, tilt, output, flight-mode and gain settings, converted to ArduPlane 4.7.3 names. Every name is checked against 4.7.3's parameter list, and each line has a comment.

```
# Quit QGroundControl first (it holds the USB port). Board on USB only.
cd design/firmware/IronCoreH7
python3 apply_params.py MiniHawk_IronCoreH7.param
```

The script needs only plain Python 3. It writes every setting, reads it back, and reboots the board between passes. It should end with `N of N settings confirmed by read-back`.

What the file sets up:

| | |
|---|---|
| VTOL | Tricopter (`Q_FRAME_CLASS 7`), front motors tilt (`Q_TILT_MASK 3`) and steer yaw (`Q_TILT_TYPE 2`), max tilt 55° |
| Outputs | M1 right motor, M2 left motor, M4 rear motor, M5/M6 tilt servos, M7/M8 elevons |
| Mode switch, channel 5 | low **FBWA** (plane), middle **QHOVER** (hover, holds height), high **QSTABILIZE** (hover, manual throttle) |
| Arm/disarm | switch on channel 7 |
| Sensors | airspeed sensor off, GPS + compass on, battery monitor voltage-only |
| Battery | 4S 1000 mAh; warnings at 14.0 V and 13.2 V |

### 3. Calibrate
1. **Sensors → Accelerometer**: 6 positions. "Nose" is the arrow on the board.
2. Mount the board in the plane, **arrow pointing forward**, on the TPU grommets.
3. **Sensors → Level Horizon**, with the plane sitting level.
4. Skip the compass (none fitted).

### 4. Radio (FS-iA10B)
1. Bind the receiver. Set the transmitter to output **iBUS** with the usual channel order: 1 roll, 2 pitch, 3 throttle, 4 yaw.
2. Put a **3-position switch on channel 5** (flight mode) and a **2-position switch on channel 7** (arm/disarm).
3. QGroundControl → **Radio** → calibrate.
4. **Failsafe test:** with the props off, switch the transmitter off. QGroundControl must report a radio failsafe. If it doesn't, the receiver is holding the last stick positions: turn its failsafe off in the transmitter menu so the iBUS signal stops when the link is lost.

### 5. Bench test, PROPS OFF
1. **Servo Outputs** page: move the sticks and check each surface.
   - **Elevons:** stick back → both trailing edges go **up**. Stick right → right elevon **up**, left elevon **down**. Fix any wrong direction with `SERVO7_REVERSED` / `SERVO8_REVERSED`.
   - **Tilt servos:** in QSTABILIZE the motors point up; in FBWA they point forward. Check the servos never hit an end stop or strain at either end. The ranges (`SERVO5/6_MIN/MAX` 1200–1800) are MiniHawk's starting values, so adjust them for the MG90S and our horn adapter.
2. **ESCs:** the motors use plain PWM (`Q_M_PWM_TYPE 0`), so calibrate the ESC throttle range once (see ArduPilot's QuadPlane ESC calibration guide). If your ESCs support DShot, set `Q_M_PWM_TYPE 4` instead, and no calibration is needed.
3. **Motors** page: spin each motor briefly. Directions (MiniHawk): **left front clockwise, right front anticlockwise, rear anticlockwise**. To reverse a motor, swap any two of its three wires.

### 6. Before the first hover
- **Balance point:** 26–30 mm behind the wing leading edge (the bull's-eye bumps under the wings), with the motors tilted forward, props on and the hatch closed. Move the battery to get there.
- First hover in **QSTABILIZE**, low over grass, with a spotter.
- Set `Q_PLT_Y_RATE` to 100 if the script ran before that line was added.

---

## Status (29 Nov 2026)

| | |
|---|---|
| PLA parts | Printed |
| ABS parts | Not yet printed (nacelles wait for the MG90S servo-bay edit in Fusion) |
| Firmware | ArduPlane 4.7.3 flashed and running; settings loaded and read back |
| Not yet tested | Physical fit of the new parts, servo ranges, ESC calibration, any flight |

## Credits and licence

- **Airframe:** [MiniHawk-VTOL](https://github.com/StephenCarlson/MiniHawk-VTOL) © Stephen Carlson, licensed **CC BY-NC-SA 4.0**. Our modified parts and documents are shared under the same licence.
- **Firmware:** [ArduPilot](https://ardupilot.org) (GPL-3.0). The `.apj` is built from tag `ArduPlane-stable` (4.7.3, git `d9c5097c`) plus the `hwdef.dat` in this repo.
- **Board pinout and pictures:** [EDITHFPV](https://docs.edsystems.in/Products/FC/H7plus-firmware).
