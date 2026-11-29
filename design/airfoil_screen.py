"""Quick pre-screen of airfoil .dat files before running flow5.

Thin-airfoil theory on the camber line gives the zero-lift angle and the
pitching moment about the quarter chord (Cm0). For a flying wing, Cm0 must be
close to zero or positive (reflexed), otherwise the wing will not trim.
These are inviscid estimates for ranking only; flow5/XFoil gives the real polars.

Usage: python3 airfoil_screen.py airfoils/*.dat
"""
import math
import sys


def read_dat(path):
    pts = []
    with open(path) as f:
        for line in f:
            parts = line.replace(",", " ").split()
            if len(parts) < 2:
                continue
            try:
                pts.append((float(parts[0]), float(parts[1])))
            except ValueError:
                continue  # title line
    # Lednicer format: first point holds the point counts of each surface
    if pts and pts[0][0] > 1.5:
        nu, nl = int(pts[0][0]), int(pts[0][1])
        up, lo = pts[1:1 + nu], pts[1 + nu:1 + nu + nl]
        return up, lo
    # Selig format: TE -> upper -> LE -> lower -> TE
    i_le = min(range(len(pts)), key=lambda i: pts[i][0])
    up = pts[:i_le + 1][::-1]
    lo = pts[i_le:]
    return up, lo


def normalise(up, lo):
    """Rotate and scale so the chord runs from (0,0) to (1,0)."""
    le = min(up + lo, key=lambda p: p[0])
    te = ((up[-1][0] + lo[-1][0]) / 2, (up[-1][1] + lo[-1][1]) / 2)
    ang = math.atan2(te[1] - le[1], te[0] - le[0])
    c = math.hypot(te[0] - le[0], te[1] - le[1])
    ca, sa = math.cos(-ang), math.sin(-ang)

    def tf(p):
        x, y = p[0] - le[0], p[1] - le[1]
        return ((x * ca - y * sa) / c, (x * sa + y * ca) / c)

    up = sorted(map(tf, up))
    lo = sorted(map(tf, lo))
    return up, lo


def interp(surf, x):
    for (x0, y0), (x1, y1) in zip(surf, surf[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return surf[0][1] if x < surf[0][0] else surf[-1][1]


def analyse(path, n=400):
    up, lo = normalise(*read_dat(path))
    th = [math.pi * (i + 0.5) / n for i in range(n)]  # midpoint rule in theta
    xs = [(1 - math.cos(t)) / 2 for t in th]
    h = 1e-4

    def camber(x):
        return (interp(up, x) + interp(lo, x)) / 2

    slope = [(camber(min(x + h, 1)) - camber(max(x - h, 0))) / (min(x + h, 1) - max(x - h, 0)) for x in xs]
    dth = math.pi / n
    a0_int = sum(s * (math.cos(t) - 1) for s, t in zip(slope, th)) * dth
    alpha_l0 = -a0_int / math.pi
    A = {k: 2 / math.pi * sum(s * math.cos(k * t) for s, t in zip(slope, th)) * dth for k in (1, 2)}
    cm0 = math.pi / 4 * (A[2] - A[1])
    grid = [i / 200 for i in range(201)]
    thick = [(interp(up, x) - interp(lo, x), x) for x in grid]
    cam = [(camber(x), x) for x in grid]
    t_max, x_t = max(thick)
    c_max, x_c = max(cam)
    return t_max, x_t, c_max, x_c, math.degrees(alpha_l0), cm0


if __name__ == "__main__":
    # self-check: a flat plate has zero camber, zero-lift angle and Cm0
    import os, tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".dat", delete=False) as f:
        f.write("flat\n1 0.005\n0.5 0.01\n0 0\n0.5 -0.01\n1 -0.005\n")
    r = analyse(f.name)
    os.unlink(f.name)
    assert abs(r[4]) < 1e-6 and abs(r[5]) < 1e-6, r

    rows = []
    for p in sys.argv[1:]:
        try:
            rows.append((os.path.basename(p)[:-4],) + analyse(p))
        except Exception as e:  # bad file: report and keep going
            print(f"skip {p}: {e}")
    rows.sort(key=lambda r: -r[6])
    print(f"{'airfoil':<12}{'t/c %':>7}{'at x':>6}{'camber %':>10}{'at x':>6}{'aL0 deg':>9}{'Cm0':>9}")
    for name, t, xt, cmb, xc, al0, cm0 in rows:
        print(f"{name:<12}{t*100:>7.2f}{xt:>6.2f}{cmb*100:>10.2f}{xc:>6.2f}{al0:>9.2f}{cm0:>9.4f}")
