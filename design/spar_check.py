"""Check pultruded carbon rod spar options for the printed wing.

Edit the inputs, then: python3 spar_check.py
Two load cases at the wing root (where the wing meets the fuselage):
  hover: one front motor at full thrust, carried out on the wing to the nacelle
  flight: half the weight as lift at 3 g, acting at 42% of the half-span
Strength and stiffness come only from the rods (the LW-PLA skin is ignored).
"""
import math

# ---- inputs ----
SPAN_M = 0.90
MASS_KG = 1.27
LOAD_G = 3.0
T_MAX_N = 1.392 * 9.81          # one V2207 at 100% thrust
NACELLE_ARM_M = 0.15            # wing root to the front tilt pivot, spanwise
DEPTH_MM = 21.7                 # airfoil thickness at the spar (MH45: 9.85% of 220 mm mean chord)
SKIN_MM = 0.6                   # skin + glue cover over each rod
SAFETY = 1.5
E_GPA, STRENGTH_MPA = 125, 1000  # pultruded rod modulus; compressive strength, conservative
DENSITY_G_CM3 = 1.55


def section(d_mm, n, caps):
    """Second moment of area (m^4) and outer-fibre distance (m) for n rods."""
    a, i0 = math.pi * (d_mm / 1000) ** 2 / 4, math.pi * (d_mm / 1000) ** 4 / 64
    if not caps:                       # rods side by side on the chord line
        return n * i0, d_mm / 2000
    h = (DEPTH_MM / 2 - SKIN_MM - d_mm / 2) / 1000   # cap centre from the chord line
    per_cap = n // 2
    return 2 * per_cap * (i0 + a * h * h), h + d_mm / 2000


if __name__ == "__main__":
    i, c = section(4, 1, caps=False)
    assert abs(i - math.pi * 0.004 ** 4 / 64) < 1e-18 and c == 0.002  # self-check

    w = MASS_KG * 9.81
    m_hover = T_MAX_N * NACELLE_ARM_M
    m_flight = LOAD_G * w / 2 * 0.424 * SPAN_M / 2   # elliptic lift centroid
    m_design = SAFETY * max(m_hover, m_flight)
    print(f"root bending moment: hover {m_hover:.2f} N.m, flight {m_flight:.2f} N.m, "
          f"design (x{SAFETY}) {m_design:.2f} N.m\n")
    print(f"{'option':<34}{'stress MPa':>11}{'margin':>8}{'tip-of-nacelle':>16}{'rod mass':>10}")
    print(f"{'':<34}{'':>11}{'':>8}{'deflection mm':>16}{'g/wing':>10}")
    options = [("1 x 4 mm on chord line", 4, 1, False),
               ("2 x 4 mm side by side", 4, 2, False),
               ("2 x 2 mm, top and bottom caps", 2, 2, True),
               ("2 x 4 mm, top and bottom caps", 4, 2, True)]
    for name, d, n, caps in options:
        i, c = section(d, n, caps)
        stress = m_design * c / i / 1e6
        defl = T_MAX_N * NACELLE_ARM_M ** 3 / (3 * E_GPA * 1e9 * i) * 1000
        mass = n * math.pi * (d / 20) ** 2 * SPAN_M * 100 * DENSITY_G_CM3
        print(f"{name:<34}{stress:>11.0f}{STRENGTH_MPA/stress:>8.1f}{defl:>16.2f}{mass:>10.1f}")
