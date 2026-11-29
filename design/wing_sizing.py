"""Wing sizing numbers to feed into flow5.

Edit the inputs below, then: python3 wing_sizing.py
Prints wing loading, stall speed, Reynolds numbers, cruise CL and the
Re*sqrt(CL) value for a flow5 fixed-lift (type 2) foil polar.
"""
import math

# ---- inputs (from the final deck; change as the design firms up) ----
MASSES_KG = [1.2, 1.27, 1.35]         # all-up weight range (1.27 kg = estimate with the 900 mm wing)
WINGS = [(0.90, 0.22), (0.80, 0.20), (0.70, 0.18)]  # (span, mean chord) in m; 0.9 x 0.22 chosen for the 120 x 60 m field
CL_MAX = 0.8                          # realistic for a reflexed plank trimmed with elevons
SPEEDS = [8, 10, 12, 15, 18]          # m/s
ELEV_M, TEMP_C = 540, 32              # Hyderabad field, warm afternoon

G, MU = 9.81, 1.86e-5                 # gravity, air viscosity (Pa s) near 30 C


def air_density(h, t_c):
    p = 101325 * (1 - 2.25577e-5 * h) ** 5.25588   # ISA pressure at altitude
    return p / (287.05 * (t_c + 273.15))


def reynolds(rho, v, c):
    return rho * v * c / MU


def stall_speed(rho, w, s, cl_max):
    return math.sqrt(2 * w / (rho * s * cl_max))


if __name__ == "__main__":
    rho = air_density(ELEV_M, TEMP_C)
    assert abs(air_density(0, 15) - 1.225) < 0.001  # self-check against sea-level ISA
    print(f"air density at {ELEV_M} m, {TEMP_C} C: {rho:.3f} kg/m^3\n")

    for span, c in WINGS:
        s = span * c
        print(f"=== span {span*1000:.0f} mm, mean chord {c*1000:.0f} mm, area {s*100:.1f} dm^2, aspect ratio {span**2/s:.1f} ===")
        print(f"{'mass kg':>8}{'W/S kg/m2':>11}{'V_stall':>9}{'1.3 V_stall':>12}{'Re*sqrt(CL)':>13}")
        for m in MASSES_KG:
            w = m * G
            vs = stall_speed(rho, w, s, CL_MAX)
            re_sqrt_cl = rho * c / MU * math.sqrt(2 * w / (rho * s))
            print(f"{m:>8.2f}{m/s:>11.2f}{vs:>9.1f}{1.3*vs:>12.1f}{re_sqrt_cl:>13.0f}")
        mid = MASSES_KG[len(MASSES_KG) // 2] * G
        print(f"{'V m/s':>8}{'Re (mean)':>11}{'Re (tip 70%)':>14}{'CL needed':>11}   (at {mid/G:.2f} kg)")
        for v in SPEEDS:
            cl = 2 * mid / (rho * v * v * s)
            flag = "  > CL_max, rotors must carry the rest" if cl > CL_MAX else ""
            print(f"{v:>8}{reynolds(rho, v, c):>11.0f}{reynolds(rho, v, 0.7*c):>14.0f}{cl:>11.2f}{flag}")
        print()
