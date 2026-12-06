"""Printed tubes (STL), then stl2step.py for the STEP.
LNK_ScrewSpacer: slips over an M2 x 10 screw so the tip doesn't poke out under a servo horn.
  Stack: screw head, spacer 4.5, rod-end eye 3.0 (or horn adapter 3.0), servo horn ~2 -> tip about flush.
LNK_TailMotorRiser_2807: 4 under an EMAX 2807 on the tail. The tail's motor pocket is 30 mm wide and its rim
  stands up to 9.0 mm above the motor seat; a 2807 bell is ~34 mm wide, so the risers lift the motor above the rim.
  They sit on the 19 mm bolt circle (2807 is 19x19), inside the pocket. Screws: M3 x 20 from under the tail.
Usage: python3 screw_spacer.py OUT_DIR
"""
import math, struct, sys
from collections import Counter

N = 64
PARTS = {"LNK_ScrewSpacer": (5.0, 2.4, 4.5),          # ID 2.4: M2 slides through (vertical holes print ~0.1 mm small)
         "LNK_TailMotorRiser_2807": (7.0, 3.4, 9.5),  # OD, ID, height; 9.5 = rim 9.0 + 0.5
         **{f"LNK_OffsetWasher_{h}mm": (5.0, 2.4, float(h)) for h in (1, 2, 3)}}  # between a rod-end eye and its horn, to line a pushrod up


def tube(OD, ID, H):
    ro, ri, tris = OD / 2, ID / 2, []
    p = lambda r, i, z: (r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)
    for i in range(N):
        j = i + 1
        o0, o1, O0, O1 = p(ro, i, 0), p(ro, j, 0), p(ro, i, H), p(ro, j, H)
        i0, i1, I0, I1 = p(ri, i, 0), p(ri, j, 0), p(ri, i, H), p(ri, j, H)
        tris += [(o0, o1, O1), (o0, O1, O0)]      # outer wall, facing out
        tris += [(i0, I1, i1), (i0, I0, I1)]      # inner wall, facing the axis
        tris += [(O0, O1, I1), (O0, I1, I0)]      # top
        tris += [(o0, i1, o1), (o0, i0, i1)]      # bottom
    return tris


def closed(tris):  # every directed edge must be matched by its reverse exactly once
    key = lambda v: tuple(round(c, 6) for c in v)
    e = Counter((key(t[k]), key(t[(k + 1) % 3])) for t in tris for k in range(3))
    return all(e[(b, a)] == n == 1 for (a, b), n in e.items())


if __name__ == "__main__":
    for name, dims in PARTS.items():
        t = tube(*dims)
        assert closed(t), "mesh not closed"
        with open(sys.argv[1] + "/" + name + ".stl", "wb") as f:
            f.write(name.encode().ljust(80, b" ") + struct.pack("<I", len(t)))
            for a, b, c in t:
                u = [b[k] - a[k] for k in range(3)]; v = [c[k] - a[k] for k in range(3)]
                n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                m = math.sqrt(sum(x * x for x in n)) or 1
                f.write(struct.pack("<12fH", *(x / m for x in n), *a, *b, *c, 0))
        print(name, len(t), "triangles, closed")
