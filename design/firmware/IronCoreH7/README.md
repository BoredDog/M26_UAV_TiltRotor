# ArduPlane for the EDITHFPV IronCore H7 Plus

ArduPilot has no official build for this board, and EDITHFPV only publishes ArduCopter for it. This folder has our own ArduPlane build.

| File | What it is |
|---|---|
| `arduplane_IronCoreH7_4.7.3.apj` | **Flash this.** ArduPlane 4.7.3 stable (git d9c5097c), board ID 7131. |
| `hwdef.dat` | Board definition used for the build. |
| `defaults.parm` | Defaults baked into the firmware: `BATT_MONITOR 4`, `OSD_TYPE 1`. |
| `MiniHawk_IronCoreH7.param` | MiniHawk's VTOL, output, flight-mode and gain settings, converted to 4.7.3 names (102 settings, all checked against 4.7.3's parameter list). |
| `apply_params.py` | Writes the `.param` file to the board over USB and reads every value back. Close QGroundControl first: `python3 apply_params.py MiniHawk_IronCoreH7.param` |
| `hwdef_from_edith_copter.dat` | Original board definition, pulled out of EDITHFPV's `arducopter.apj` (it is stored inside the firmware). |

**What `hwdef.dat` changes from EDITHFPV's:**
- Keeps all their hardware lines (pins, sensors, serial ports, motor outputs).
- Leaves out their ArduCopter feature trims. One of them turned off the tricopter motor layout, which the MiniHawk tilt-rotor needs (`Q_FRAME_CLASS 7`).
- Uses the numeric board ID 7131, so the board's existing bootloader accepts the file.
- `AP_BOOTLOADER_FLASHING_ENABLED 0`: the firmware never rewrites the board's bootloader.

**Warnings:**
- **Never use "auto-detect" in a ground station to install firmware on this board.** ID 7131 officially belongs to a different board (CoreWing F405 Mini V2). A ground station may offer that board's firmware; this board would accept it but not run it.
- **To go back to ArduCopter**, flash EDITHFPV's `arducopter.apj` from their firmware page.

**How to rebuild:**
1. Get ArduPilot at tag `ArduPlane-stable` (4.7.3), with its submodules, including `modules/CrashDebug` recursively.
2. Copy `hwdef.dat` and `defaults.parm` into `libraries/AP_HAL_ChibiOS/hwdef/IronCoreH7/`.
3. With the `gcc-arm-none-eabi-10-2020-q4-major` toolchain, run `./waf configure --board IronCoreH7` and then `./waf plane`.
