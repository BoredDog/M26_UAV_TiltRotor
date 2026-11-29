"""How slow can we fly with the front rotors tilted 45 deg, body level?

At a fixed tilt, the front rotors push forward as hard as they push up
(at 45 deg). Forward push must equal drag, so the front rotors can only
lift as much as the drag allows; the wing and rear motor carry the rest.
This finds the slowest steady speed for each wing size.

Edit the inputs, then: python3 tilt_speed.py
Rough model: level body, no aero pitching moment, rotor momentum (ram) drag
from Glauert inflow. Good for comparing wing sizes, not exact numbers.
"""
import math

# ---- inputs ----
BASE_MASS_KG = 1.08          # everything except the wing
WING_G_PER_DM2 = 9.5         # printed LW-PLA wing + rods, from the 700 mm estimate (~120 g)
WINGS = [(0.70, 0.18), (0.80, 0.195), (0.90, 0.22), (1.00, 0.25), (1.20, 0.28), (1.50, 0.33)]
TILT_DEG = 45
CL_MAX_USE = 0.8             # don't fly closer to stall than this
CD0 = 0.05                   # whole airframe (wing, fuselage, booms, nacelles, fins)
RHO, R_PROP = 1.085, 0.0635
A_DISK = math.pi * R_PROP ** 2


def induced_velocity(t, v_edge):
    """Glauert momentum theory for a rotor with edgewise flow v_edge."""
    vi = math.sqrt(max(t, 1e-9) / (2 * RHO * A_DISK))
    for _ in range(50):
        vi = t / (2 * RHO * A_DISK * math.sqrt(v_edge ** 2 + vi ** 2))
    return vi


def front_thrust(v, span, s, cl):
    """Total front thrust whose forward component equals drag (ram drag depends on thrust)."""
    d = math.radians(TILT_DEG)
    q = 0.5 * RHO * v * v
    cd = CD0 + cl * cl / (math.pi * 0.8 * span * span / s)
    tf = 1.0
    for _ in range(100):
        tr = tf * math.cos(d) / 2                    # pitch balance, l_r = 2 l_f
        v_edge_f = v * math.cos(d)                  # cross-flow seen by tilted rotors
        ram_f = 2 * RHO * A_DISK * induced_velocity(tf / 2, v_edge_f) * v_edge_f * math.cos(d)
        ram_r = RHO * A_DISK * induced_velocity(tr, v) * v
        tf = (q * s * cd + ram_f + ram_r) / math.sin(d)
    return tf


def trim(v, span, chord):
    """Return (wing CL needed, front thrust total N, rear thrust N, weight N) at speed v."""
    s = span * chord
    w = (BASE_MASS_KG + WING_G_PER_DM2 * s * 100 / 1000) * 9.81
    q = 0.5 * RHO * v * v
    c = math.cos(math.radians(TILT_DEG))

    def residual(cl):  # lift from wing + front + rear minus weight; rises with cl
        return cl * q * s + 1.5 * front_thrust(v, span, s, cl) * c - w

    lo, hi = -2.0, 5.0
    if residual(hi) < 0:
        return float("inf"), 0, 0, w
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if residual(mid) < 0 else (lo, mid)
    tf = front_thrust(v, span, s, hi)
    return hi, tf, tf * c / 2, w


if __name__ == "__main__":
    assert abs(induced_velocity(4.5, 0) - math.sqrt(4.5 / (2 * RHO * A_DISK))) < 1e-9  # hover self-check

    print(f"Slowest steady flight at {TILT_DEG} deg tilt, body level, wing CL <= {CL_MAX_USE}\n")
    print(f"{'span x chord':>14}{'area dm2':>10}{'mass kg':>9}{'slowest m/s':>13}"
          f"{'wing lifts':>12}{'wing-only stall':>17}{'turn circle 30 deg bank':>25}")
    for span, chord in WINGS:
        s = span * chord
        slowest = None
        for i in range(40, 300):
            v = i / 10
            cl, tf, tr, w = trim(v, span, chord)
            if 0 <= cl <= CL_MAX_USE:
                slowest = v
                break
        vs = math.sqrt(2 * w / (RHO * s * CL_MAX_USE))
        share = cl * 0.5 * RHO * slowest ** 2 * s / w * 100
        print(f"{span*1000:>6.0f} x {chord*1000:<5.0f}{s*100:>10.1f}{w/9.81:>9.2f}{slowest:>13.1f}"
              f"{share:>11.0f}%{vs:>17.1f}{2 * slowest ** 2 / (9.81 * math.tan(math.radians(30))):>23.0f} m")
