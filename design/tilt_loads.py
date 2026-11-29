"""Torque the tilt servo has to hold, per nacelle.

Edit the inputs, then: python3 tilt_loads.py
All torques are about the tilt pivot axis (spanwise). Rough estimates for
sizing; confirm on the bench (see the guide).
"""
import math

# ---- inputs ----
T_MAX_N = 1392e-3 * 9.81     # V2207 V3 2550 KV, 5152 tri-blade, 4S, 100% (T-Motor table)
T_HOVER_N = 462e-3 * 9.81    # ~40% throttle, from the deck
RPM_MAX = 30000              # estimate at full thrust; measure with the ESC telemetry
RPM_HOVER = 17500            # thrust ~ rpm^2, so 30000 * sqrt(462/1392)
I_ROT = 7e-6                 # kg m^2, prop (~4.3 g tri-blade) + motor bell, estimate
OFFSET_E_M = [0.0, 0.003, 0.010, 0.020]  # distance between thrust line and pivot axis
M_NACELLE_KG = 0.055         # motor 36.5 g + prop + printed mount + screws
D_CG_M = 0.030               # nacelle CG distance from pivot along the motor axis
H_PROP_M = 0.045             # prop disk distance from pivot along the motor axis
BODY_RATE = 4.0              # rad/s, hard roll in hover / yaw in forward flight
LOAD_G = 3.0                 # gusts and firm landings
V_FWD, TILT_DEG = 12.0, 45.0 # demo point for the propeller normal-force estimate
RHO, R_PROP = 1.085, 0.0635

KGCM = 9.81 / 100            # 1 kg.cm in N.m


def thrust_offset(t, e):
    return t * e


def gyro(rpm, rate):
    return I_ROT * rpm * 2 * math.pi / 60 * rate


def weight_moment():
    return M_NACELLE_KG * 9.81 * LOAD_G * D_CG_M


def prop_normal_force_moment(t):
    # rotor turns the cross-flow into its own axis: N ~ mass flow x cross-flow speed
    area = math.pi * R_PROP ** 2
    v_i = math.sqrt(t / (2 * RHO * area))
    v_cross = V_FWD * math.sin(math.radians(TILT_DEG))
    return RHO * area * v_i * v_cross * H_PROP_M


if __name__ == "__main__":
    assert thrust_offset(T_MAX_N, 0) == 0 and gyro(RPM_MAX, 0) == 0  # self-check

    g_max, g_hov = gyro(RPM_MAX, BODY_RATE), gyro(RPM_HOVER, BODY_RATE)
    w, n = weight_moment(), prop_normal_force_moment(T_HOVER_N)
    print("Load source (about the pivot)           N.m     kg.cm")
    print(f"gyroscopic, full throttle, {BODY_RATE} rad/s     {g_max:6.3f}  {g_max/KGCM:6.2f}")
    print(f"gyroscopic, hover throttle               {g_hov:6.3f}  {g_hov/KGCM:6.2f}")
    print(f"nacelle weight x {LOAD_G} g                    {w:6.3f}  {w/KGCM:6.2f}")
    print(f"prop normal force, {V_FWD:.0f} m/s at {TILT_DEG:.0f} deg     {n:6.3f}  {n/KGCM:6.2f}")
    print()
    print("thrust offset e   thrust moment     worst-case total    servo stall needed")
    print("     (mm)           (kg.cm)            (kg.cm)          (2x margin, kg.cm)")
    for e in OFFSET_E_M:
        t = thrust_offset(T_MAX_N, e)
        total = t + g_max + w + n
        print(f"{e*1000:>9.0f}{t/KGCM:>16.2f}{total/KGCM:>19.2f}{2*total/KGCM:>20.2f}")
