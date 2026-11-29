"""Convert STL meshes to faceted STEP solids that Fusion can open.

Flat areas become one planar face each (with holes). Cylindrical areas become true cylinders when
every vertex sits on one fitted cylinder within CYL_TOL and the facets are fine enough (no side over
CYL_MAX_STEP, so hex nut traps stay hexagons). This covers full holes and pins, whatever surface they
end on, holes crossed by other holes, and partial cylinders (fillets, slot ends, rounded edges).
Where a cylinder meets a neighbouring face, the shared edge is the exact curve where the cylinder
cuts that face's plane (circle or ellipse). Everything else stays as its original triangles.
Large parts can be simplified first with --max-faces (quadric decimation, error held below --tol
mm); cylinder vertices are never moved by simplification.

Usage: python3 stl2step.py OUT_DIR file1.stl [file2.stl ...] [--max-faces N] [--tol 0.02]
"""
import heapq
import math
import os
import struct
import sys
from collections import defaultdict, deque

WELD = 1e-4          # mm, vertices closer than this are the same point
PLANE_DOT = 0.99     # adjacent triangles facing the same way ...
PLANE_DIST = 1e-3    # ... and within this distance of the seed plane are one face
CYL_TOL = 0.002      # mm, max distance of any wall vertex from the fitted cylinder
CYL_MAX_STEP = 31.0  # deg between neighbouring wall facets: >= 12 sides, so hex nut traps stay hexagons
PART_MIN = 85.0      # deg, a partial cylinder must cover at least this much (slot ends, D-holes, edge fillets)
FOLD_H = 0.01        # mm, a folded-back sliver thinner than this is tessellation noise


# ---------------------------------------------------------------- mesh input
def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0] if len(data) >= 84 else 0
    if len(data) == 84 + 50 * n:
        tris = [struct.unpack("<9f", data[84 + 50 * i + 12:84 + 50 * i + 48]) for i in range(n)]
    else:
        vs = [tuple(map(float, l.split()[1:4])) for l in data.decode(errors="ignore").splitlines()
              if l.strip().startswith("vertex")]
        tris = [vs[i] + vs[i + 1] + vs[i + 2] for i in range(0, len(vs) - 2, 3)]
    index, verts, faces = {}, [], []
    for t in tris:
        ids = []
        for k in range(3):
            p = t[3 * k:3 * k + 3]
            key = tuple(round(c / WELD) for c in p)
            if key not in index:
                index[key] = len(verts)
                verts.append(tuple(float(c) for c in p))
            ids.append(index[key])
        if len(set(ids)) == 3 and area(verts, ids) > 1e-12:
            faces.append(tuple(ids))
    return verts, faces


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def ring(l): return zip(l, l[1:] + l[:1])                     # consecutive pairs of a closed loop
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi


def area(verts, f):
    c = cross(sub(verts[f[1]], verts[f[0]]), sub(verts[f[2]], verts[f[0]]))
    return math.sqrt(dot(c, c)) / 2


def normal(verts, f):
    c = cross(sub(verts[f[1]], verts[f[0]]), sub(verts[f[2]], verts[f[0]]))
    l = math.sqrt(dot(c, c))
    return (c[0] / l, c[1] / l, c[2] / l) if l else (0.0, 0.0, 0.0)


def edge_use(faces):
    use = defaultdict(int)
    for f in faces:
        for a, b in ring(f):
            use[(min(a, b), max(a, b))] += 1
    return use


def fix_folds(verts, faces):
    """Remove zero-volume flaps that CAD tessellators leave where a fillet runs out: a sliver under
    FOLD_H high, folded back more than 120 deg against its neighbour. CAD kernels reject such a shell.
    The shared edge is swapped, so no vertex moves."""
    faces = [tuple(f) for f in faces]
    for _ in range(10):
        by = defaultdict(list)
        for fi, f in enumerate(faces):
            for a, b in ring(f):
                by[(min(a, b), max(a, b))].append(fi)
        busy = set()
        for (a, b), fs in list(by.items()):
            if len(fs) != 2 or busy & set(fs):
                continue
            t, o = sorted(fs, key=lambda fi: area(verts, faces[fi]))
            no = normal(verts, faces[o])
            if dot(normal(verts, faces[t]), no) > -0.5 or \
                    2 * area(verts, faces[t]) / math.dist(verts[a], verts[b]) > FOLD_H:
                continue
            ft, fo = faces[t], faces[o]
            p, q = (a, b) if ft[(ft.index(a) + 1) % 3] == b else (b, a)   # t runs p -> q, o runs q -> p
            c = next(v for v in ft if v not in (a, b))
            x = next(v for v in fo if v not in (a, b))
            new = ((c, p, x), (c, x, q))
            if (min(c, x), max(c, x)) in by or min(dot(normal(verts, f), no) for f in new) < 0.5:
                continue                                       # shortcut: needle-shaped slivers are left as they are
            faces[t], faces[o] = new
            busy |= {t, o}
        if not busy:
            break
    return faces


# ---------------------------------------------------------------- decimation
def decimate(verts, faces, target, tol, keep=(), planes=None):
    """Garland-Heckbert edge collapse; stops at target faces or when error > tol (mm).
    Vertices in `keep` are never moved; a vertex listed in `planes` only moves within
    those planes, so flat faces stay exactly flat."""
    planes = defaultdict(list, planes or {})
    verts = [list(v) for v in verts]
    Q = [[0.0] * 10 for _ in verts]
    vf = defaultdict(set)
    for fi, f in enumerate(faces):
        n = normal(verts, f)
        d = -dot(n, verts[f[0]])
        a, b, c = n
        q = (a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d)
        for v in f:
            Q[v] = [x + y for x, y in zip(Q[v], q)]
            vf[v].add(fi)
    use = edge_use(faces)
    locked = {v for e, c in use.items() if c != 2 for v in e} | set(keep)  # open/non-manifold edges, cylinders
    faces = [list(f) for f in faces]
    alive = [True] * len(faces)
    gen = [0] * len(verts)

    def err(q, p):
        x, y, z = p
        return (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y
                + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9])

    def cost(u, v):
        q = [a + b for a, b in zip(Q[u], Q[v])]
        mid = tuple((verts[u][k] + verts[v][k]) / 2 for k in range(3))
        cands = [p for p in (verts[u], verts[v], mid)          # shortcut: endpoints/midpoint, no 3x3 solve
                 if all(abs(dot(n, sub(p, p0))) < PLANE_DIST / 10 for n, p0 in planes[u] + planes[v])]
        if not cands:
            return math.inf, None
        best = min(cands, key=lambda p: err(q, p))
        return max(err(q, best), 0.0), tuple(best)

    heap = []
    for (u, v) in use:
        if u not in locked and v not in locked:
            c, p = cost(u, v)
            if c < math.inf:
                heap.append((c, u, v, 0, 0, p))
    heapq.heapify(heap)
    nfaces = len(faces)
    tol2 = tol * tol
    while heap and nfaces > target:
        c, u, v, gu, gv, p = heapq.heappop(heap)
        if gu != gen[u] or gv != gen[v] or c > tol2:
            if c > tol2:
                break
            continue
        nu = {w for fi in vf[u] for w in faces[fi]} - {u}
        nv = {w for fi in vf[v] for w in faces[fi]} - {v}
        shared = [fi for fi in vf[u] if v in faces[fi]]
        if len(nu & nv) != 2 or len(shared) != 2:
            continue                                   # link condition: collapse would make it non-manifold
        ok = True
        for fi in (vf[u] | vf[v]) - set(shared):       # reject collapses that flip a triangle
            f = faces[fi]
            before = normal(verts, f)
            g = [(-1 if w in (u, v) else w) for w in f]
            pts = [p if w == -1 else tuple(verts[w]) for w in g]
            cn = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
            ln = math.sqrt(dot(cn, cn))
            if ln < 1e-12 or dot(before, (cn[0] / ln, cn[1] / ln, cn[2] / ln)) < 0.5:
                ok = False
                break
        if not ok:
            continue
        verts[u] = list(p)
        Q[u] = [a + b for a, b in zip(Q[u], Q[v])]
        planes[u] = planes[u] + [pl for pl in planes[v] if pl not in planes[u]]
        for fi in shared:
            alive[fi] = False
            for w in faces[fi]:
                vf[w].discard(fi)
            nfaces -= 1
        for fi in list(vf[v]):
            faces[fi] = [u if w == v else w for w in faces[fi]]
            vf[u].add(fi)
        vf[v] = set()
        gen[u] += 1
        gen[v] += 1
        for w in {x for fi in vf[u] for x in faces[fi]} - {u}:
            if w not in locked:
                c2, p2 = cost(u, w)
                if c2 < math.inf:
                    a, b = (u, w) if u < w else (w, u)
                    heapq.heappush(heap, (c2, a, b, gen[a], gen[b], p2))
    keep = [tuple(f) for f, a in zip(faces, alive) if a]
    return [tuple(v) for v in verts], keep


# ---------------------------------------------------------------- cylinders
def unit(v):
    l = math.sqrt(dot(v, v))
    return (v[0] / l, v[1] / l, v[2] / l)


def basis(ax):
    e1 = unit(cross(ax, (1.0, 0.0, 0.0) if abs(ax[0]) < 0.9 else (0.0, 1.0, 0.0)))
    return e1, cross(ax, e1)


def add_point(s, x, y):
    z = x * x + y * y
    for k, val in enumerate((x, y, x * x, y * y, x * y, x * z, y * z, z, 1.0)):
        s[k] += val


def kasa(s):
    """Least-squares circle (Kasa) from running sums made by add_point. Returns (cx, cy, r)."""
    sx, sy, sxx, syy, sxy, sxz, syz, sz, n = s
    m = [[sxx, sxy, sx, -sxz], [sxy, syy, sy, -syz], [sx, sy, n, -sz]]
    for i in range(3):
        piv = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[piv] = m[piv], m[i]
        if abs(m[i][i]) < 1e-15:
            return None
        for r in range(3):
            if r != i:
                k = m[r][i] / m[i][i]
                m[r] = [a - k * b for a, b in zip(m[r], m[i])]
    D, E, F = (m[i][3] / m[i][i] for i in range(3))
    cx, cy = -D / 2, -E / 2
    r2 = cx * cx + cy * cy - F
    return (cx, cy, math.sqrt(r2)) if r2 > 0 else None


def fit_circle(pts):
    """Least-squares circle through 2D points, fitted about the first point for precision."""
    x0, y0 = pts[0]
    s = [0.0] * 9
    for x, y in pts:
        add_point(s, x - x0, y - y0)
    c = kasa(s)
    return c and (c[0] + x0, c[1] + y0, c[2])


def axis_fit(normals, weights, a0):
    """Direction most square to all the wall normals: smallest eigenvector of sum(w n n^T),
    by inverse iteration from a0."""
    M = [[sum(w * n[i] * n[j] for n, w in zip(normals, weights)) for j in range(3)] for i in range(3)]
    eps = 1e-9 * (M[0][0] + M[1][1] + M[2][2])
    for i in range(3):
        M[i][i] += eps
    det = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                     + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    d = det(M)
    x = a0
    for _ in range(6):                                         # Cramer's rule solve of M y = x
        x = unit([det([[x[r] if c == k else M[r][c] for c in range(3)] for r in range(3)]) / d for k in range(3)])
    return x if dot(x, a0) > 0 else (-x[0], -x[1], -x[2])


def find_cylinders(verts, faces):
    """Cylindrical patches: edge-connected triangles whose normals are square to one axis and whose
    vertices all lie within CYL_TOL of one circle. Returns dicts used by write_step."""
    nrm = [normal(verts, f) for f in faces]
    by_edge = defaultdict(list)
    for fi, f in enumerate(faces):
        for a, b in ring(f):
            by_edge[(min(a, b), max(a, b))].append(fi)
    max_cos = math.cos(math.radians(CYL_MAX_STEP))
    done = set()

    def neighbours(fi):
        for a, b in ring(faces[fi]):
            fs = by_edge[(min(a, b), max(a, b))]
            if len(fs) == 2:
                yield fs[0] if fs[1] == fi else fs[1]

    def grow(seed, ax):
        e1, e2 = basis(ax)
        o = verts[faces[seed][0]]
        x0, y0 = dot(o, e1), dot(o, e2)
        s, xy, lines = [0.0] * 9, {}, []                       # lines: distinct generator lines seen (2D)

        def add(v):
            if v not in xy:
                xy[v] = (dot(verts[v], e1) - x0, dot(verts[v], e2) - y0)
                add_point(s, *xy[v])
                if len(lines) < 4 and all(math.dist(xy[v], q) > 1e-3 for q in lines):
                    lines.append(xy[v])

        def fits(v, c):
            x, y = xy.get(v) or (dot(verts[v], e1) - x0, dot(verts[v], e2) - y0)
            return abs(math.hypot(x - c[0], y - c[1]) - c[2]) <= CYL_TOL

        def joins(g, fi):
            return g not in region and g not in done and abs(dot(nrm[g], ax)) < 0.01 and dot(nrm[g], nrm[fi]) > max_cos

        region = {seed}
        for v in faces[seed]:
            add(v)
        queue = deque([seed])            # start breadth-first, until 4 generator lines pin down the circle
        while queue and len(lines) < 4 and len(region) < 60:
            fi = queue.popleft()
            for g in neighbours(fi):
                if joins(g, fi):
                    region.add(g)
                    queue.append(g)
                    for v in faces[g]:
                        add(v)
        c = kasa(s) if len(lines) == 4 else None
        if not c or not all(fits(v, c) for v in xy):
            return None                                        # e.g. started on a flat tangent to a fillet
        def flat_side(g):                # coplanar with a neighbour that is off the cylinder: part of a flat (D-hole)
            return any(dot(nrm[h], nrm[g]) > 0.99999 and not all(fits(v, c) for v in faces[h]) for h in neighbours(g))

        stack = list(region)
        while stack:
            fi = stack.pop()
            for g in neighbours(fi):
                if joins(g, fi) and all(fits(v, c) for v in faces[g]) and not flat_side(g):
                    region.add(g)
                    stack.append(g)
                    for v in faces[g]:
                        add(v)
                    c = kasa(s) or c
        return region

    found = []
    for seed in sorted(range(len(faces)), key=lambda i: -area(verts, faces[i])):
        if seed in done:
            continue
        g = next((g for g in neighbours(seed) if g not in done and max_cos < dot(nrm[seed], nrm[g]) < 0.99985), None)
        if g is None:
            continue                                           # no 1..31 deg crease: not on a curved wall
        ax = unit(cross(nrm[seed], nrm[g]))
        region = grow(seed, ax)
        if not region or len(region) < 4:
            continue
        ax = axis_fit([nrm[f] for f in region], [area(verts, faces[f]) for f in region], ax)
        region = grow(seed, ax)                                # again with the accurate axis
        c = region and describe(verts, faces, nrm, region, ax)
        if c:
            c["ids"] = region
            found.append(c)
            done |= region
    # largest first; drop any that touches a kept one (their shared edge would be a cylinder-cylinder curve)
    owner, kept = {}, []
    for c in sorted(found, key=lambda c: -len(c["ids"])):
        if not any(owner.get(g) is not None for fi in c["ids"] for g in neighbours(fi) if g not in c["ids"]):
            kept.append(c)
            owner.update((fi, c) for fi in c["ids"])
    return kept


def describe(verts, faces, nrm, region, ax):
    """Final checks on a grown region; returns the cylinder or None."""
    e1, e2 = basis(ax)
    vids = {v for fi in region for v in faces[fi]}
    circ = fit_circle([(dot(verts[v], e1), dot(verts[v], e2)) for v in vids])
    if not circ:
        return None
    cx, cy, r = circ
    if any(abs(math.hypot(dot(verts[v], e1) - cx, dot(verts[v], e2) - cy) - r) > CYL_TOL for v in vids):
        return None
    ang = {v: math.atan2(dot(verts[v], e2) - cy, dot(verts[v], e1) - cx) for v in vids}
    loops = loops_for(faces, list(region))
    if not loops:
        return None
    winds = [sum(wrap(ang[b] - ang[a]) for a, b in ring(l)) for l in loops]
    rims = [w for w in winds if abs(abs(w) - 2 * math.pi) < 0.1]
    if len(rims) + sum(abs(w) < 0.1 for w in winds) != len(loops):
        return None                                            # a loop that winds oddly (e.g. a helix)
    full = len(rims) == 2 and rims[0] * rims[1] < 0
    if rims and not full:
        return None
    a = sorted(ang.values())
    gaps = [q - p for p, q in zip(a, a[1:] + [a[0] + 2 * math.pi])]
    if sum(g > 1e-3 / r for g in gaps) < (12 if full else 5):
        return None                                            # too few facets to tell a cylinder from a polygon
    if not full and 2 * math.pi - max(gaps) < math.radians(PART_MIN):
        return None                                            # small curved patch of a freeform blend
    origin = tuple(cx * e1[k] + cy * e2[k] for k in range(3))
    radial = sum(dot(nrm[fi], sub(centroid(verts, faces[fi]), origin)) for fi in region)
    return {"axis": ax, "e1": e1, "e2": e2, "cx": cx, "cy": cy, "origin": origin, "r": r, "full": full,
            "faces": {frozenset(faces[fi]) for fi in region}, "verts": vids,
            "boss": radial > 0}                                # normals point away from the axis: a pin


def centroid(verts, f):
    return tuple((verts[f[0]][k] + verts[f[1]][k] + verts[f[2]][k]) / 3 for k in range(3))


# ---------------------------------------------------------------- planar faces
def planar_groups(verts, faces):
    """Group edge-connected coplanar triangles. Returns list of (normal, point, [face idx])."""
    nrm = [normal(verts, f) for f in faces]
    by_edge = defaultdict(list)
    for fi, f in enumerate(faces):
        for a, b in ring(f):
            by_edge[(min(a, b), max(a, b))].append(fi)
    group = [-1] * len(faces)
    out = []
    # biggest triangles first: a sliver's normal is too noisy to define the plane
    for seed in sorted(range(len(faces)), key=lambda i: -area(verts, faces[i])):
        if group[seed] != -1:
            continue
        n0, p0 = nrm[seed], verts[faces[seed][0]]
        gid, stack, members = len(out), [seed], []
        group[seed] = gid
        while stack:
            fi = stack.pop()
            members.append(fi)
            for a, b in ring(faces[fi]):
                e = (min(a, b), max(a, b))
                if len(by_edge[e]) != 2:
                    continue                                   # never merge across a non-manifold edge
                for g in by_edge[e]:
                    if group[g] == -1 and dot(nrm[g], n0) > PLANE_DOT and \
                            all(abs(dot(n0, sub(verts[w], p0))) < PLANE_DIST for w in faces[g]):
                        group[g] = gid
                        stack.append(g)
        out.append((n0, p0, members))
    return out


def flat_planes(verts, faces):
    """For each vertex, the planes of the flat faces (3+ triangles) it lies on."""
    planes = defaultdict(list)
    for n, p0, members in planar_groups(verts, faces):
        if len(members) >= 3:
            for v in {v for fi in members for v in faces[fi]}:
                planes[v].append((n, p0))
    return planes


def loops_for(faces, members):
    """Boundary loops of a group, as vertex lists, or None if the boundary pinches."""
    half = {}
    inside = set()
    for fi in members:
        for a, b in ring(faces[fi]):
            inside.add((a, b))
    for (a, b) in inside:
        if (b, a) not in inside:
            if a in half:
                return None                                    # two boundary edges leave one vertex
            half[a] = b
    loops = []
    while half:
        start, _ = next(iter(half.items()))
        loop, v = [], start
        while True:
            loop.append(v)
            v = half.pop(v)
            if v == start:
                break
        loops.append(loop)
    return loops


def signed_area(verts, loop, n):
    s = (0.0, 0.0, 0.0)
    for a, b in ring(loop):
        c = cross(verts[a], verts[b])
        s = (s[0] + c[0], s[1] + c[1], s[2] + c[2])
    return dot(s, n) / 2


# ---------------------------------------------------------------- STEP output
def write_step(path, name, verts, faces, cyls=()):
    verts = list(verts)                                        # seam and split points are appended
    use = edge_use(faces)
    closed = all(c == 2 for c in use.values())
    lines = []

    def e(s):
        lines.append(s)
        return f"#{len(lines)}"

    f6 = lambda x: f"{x:.6f}"
    pt = lambda p: e(f"CARTESIAN_POINT('',({f6(p[0])},{f6(p[1])},{f6(p[2])}))")
    dirn = lambda d: e(f"DIRECTION('',({f6(d[0])},{f6(d[1])},{f6(d[2])}))")
    vref = {}

    def vertex(i):
        if i not in vref:
            vref[i] = e(f"VERTEX_POINT('',{pt(verts[i])})")
        return vref[i]

    def placement(p, z, x):
        return e(f"AXIS2_PLACEMENT_3D('',{pt(p)},{dirn(z)},{dirn(x)})")

    def line(p, q):
        d = sub(q, p)
        return e(f"LINE('',{pt(p)},{e(f'VECTOR(chr0,{dirn(unit(d))},{f6(math.sqrt(dot(d, d)))})'.replace('chr0', chr(39) * 2))})")

    def section(c, n, p0):
        """Where cylinder c cuts the plane (n, p0): centre, normal, major direction, semi-axes."""
        ax, r, o = c["axis"], c["r"], c["origin"]
        k = dot(n, ax)
        ctr = tuple(o[i] + dot(n, sub(p0, o)) / k * ax[i] for i in range(3))
        if abs(k) > 1 - 1e-9:
            return ctr, n, unit(tuple(c["e1"][i] - dot(c["e1"], n) * n[i] for i in range(3))), r, r
        return ctr, n, cross(n, unit(cross(ax, n))), r / abs(k), r   # minor axis is square to the cylinder axis

    def phi(sec, p):                                           # ellipse parameter of a point on it
        ctr, n, x, A, B = sec
        d = sub(p, ctr)
        return math.atan2(dot(d, cross(n, x)) / B, dot(d, x) / A)

    def on_section(sec, t):
        ctr, n, x, A, B = sec
        y = cross(n, x)
        return tuple(ctr[i] + A * math.cos(t) * x[i] + B * math.sin(t) * y[i] for i in range(3))

    def curve_of(c, n, p0):
        """The section as a STEP curve. Returns (ref, section)."""
        sec = section(c, n, p0)
        ctr, n, x, A, B = sec
        if A == B:
            return e(f"CIRCLE('',{placement(ctr, n, x)},{f6(A)})"), sec
        return e(f"ELLIPSE('',{placement(ctr, n, x)},{f6(A)},{f6(B)})"), sec

    curved = {}     # edge (lo, hi) -> (cylinder, plane normal, plane point): an arc, not a straight line
    split = {}      # edge (lo, hi) -> vertex inserted on it (a seam end)
    rim_curve = {}  # frozenset(loop) -> (cylinder, normal, point, vertex): the whole loop is one closed curve
    eref, rim_edge = {}, {}

    def oriented(a, b):
        key = (min(a, b), max(a, b))
        if key not in eref:
            p, q = verts[key[0]], verts[key[1]]
            if key in curved:
                ci, n, p0 = curved[key]
                cref, sec = curve_of(cyls[ci], n, p0)
                fwd = wrap(phi(sec, q) - phi(sec, p)) > 0      # arcs are short (checked), so this is the way round
                eref[key] = e(f"EDGE_CURVE('',{vertex(key[0])},{vertex(key[1])},{cref},{'.T.' if fwd else '.F.'})")
            else:
                eref[key] = e(f"EDGE_CURVE('',{vertex(key[0])},{vertex(key[1])},{line(p, q)},.T.)")
        return e(f"ORIENTED_EDGE('',*,*,{eref[key]},{'.T.' if a < b else '.F.'})")

    def loop_edges(l):
        key = frozenset(l)
        if key in rim_curve:                                   # hole outline: one closed circle/ellipse
            if key not in rim_edge:
                ci, n, p0, s = rim_curve[key]
                cref, sec = curve_of(cyls[ci], n, p0)
                rim_edge[key] = (e(f"EDGE_CURVE('',{vertex(s)},{vertex(s)},{cref},.T.)"), sec)
            ref, sec = rim_edge[key]
            turn = sum(wrap(phi(sec, verts[b]) - phi(sec, verts[a])) for a, b in ring(l))
            return [e(f"ORIENTED_EDGE('',*,*,{ref},{'.T.' if turn > 0 else '.F.'})")]
        out = []
        for a, b in ring(l):
            s = split.get((min(a, b), max(a, b)))
            out += [oriented(a, s), oriented(s, b)] if s is not None else [oriented(a, b)]
        return out

    def face(n, p0, loops):
        bounds = []
        outer = max(loops, key=lambda l: signed_area(verts, l, n))
        for l in loops:
            loop = e(f"EDGE_LOOP('',({','.join(loop_edges(l))}))")
            kind = "FACE_OUTER_BOUND" if l is outer else "FACE_BOUND"
            bounds.append(e(f"{kind}('',{loop},.T.)"))
        ref = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        return e(f"ADVANCED_FACE('',({','.join(bounds)}),{e(f'PLANE(chr0,{placement(p0, n, unit(cross(n, cross(ref, n))))})'.replace('chr0', chr(39) * 2))},.T.)")

    # 1. pick cylinders, largest first; one touching an already picked one stays faceted
    #    (the shared edge would be a cylinder-cylinder curve)
    face_of = {frozenset(f): f for f in faces}
    holder = {(a, b): frozenset(f) for f in faces for a, b in ring(f)}
    taken, picked = set(), []
    for ci in sorted(range(len(cyls)), key=lambda i: -len(cyls[i]["faces"])):
        c = cyls[ci]
        if not closed or not all(k in face_of for k in c["faces"]):
            continue                                           # open mesh, or simplification changed the wall
        wall = [face_of[k] for k in c["faces"]]
        loops = loops_for(wall, range(len(wall)))
        if loops and not any(holder[(b, a)] in taken for l in loops for a, b in ring(l)):
            picked.append((ci, wall, loops))
            taken |= c["faces"]
    rest = [f for f in faces if frozenset(f) not in taken]

    # 2. flat faces from everything else; record the plane on the far side of every edge
    groups = []
    for n, p0, members in planar_groups(verts, rest):
        loops = loops_for(rest, members) if len(members) > 1 else None
        ok = loops and sum(1 for l in loops if signed_area(verts, l, n) > 0) == 1
        groups.append((n, p0, members, loops if ok else None))
    plane = {}
    for gi, (n, p0, members, loops) in enumerate(groups):
        for fi in members:
            f = rest[fi]
            for a, b in ring(f):
                plane[(a, b)] = (n, p0, gi) if loops else (normal(verts, f), verts[f[0]], ("tri", fi))

    # 3. per cylinder: arcs along its border, closed rims, and a seam for full ones
    plan, faceted = [], []
    for ci, wall, loops in picked:
        c = cyls[ci]
        ax, r, eps = c["axis"], c["r"], 1e-6 / c["r"]
        t = {v: math.atan2(dot(verts[v], c["e2"]) - c["cy"], dot(verts[v], c["e1"]) - c["cx"]) for l in loops for v in l}
        arcs, ok = {}, True
        for l in loops:
            for a, b in ring(l):
                n, p0, _ = plane[(b, a)]
                if r * abs(wrap(t[b] - t[a])) < 1e-4:
                    continue                                   # runs along the axis: a straight line is exact
                if abs(dot(n, ax)) < 0.01:
                    ok = False                                 # neighbour plane (nearly) parallel to the axis
                    break
                # the arc must follow the mesh edge; a long thin ellipse can put a and b on opposite sides
                sec = section(c, n, p0)
                pa, pb = verts[a], verts[b]
                ta = phi(sec, pa)
                mid = on_section(sec, ta + wrap(phi(sec, pb) - ta) / 2)
                if math.dist(mid, tuple((pa[i] + pb[i]) / 2 for i in range(3))) > 0.1 * math.dist(pa, pb) + 1e-4:
                    ok = False
                    break
                arcs[(min(a, b), max(a, b))] = (ci, n, p0)
        if not ok:
            faceted.append(wall)
            continue
        winds = [sum(wrap(t[b] - t[a]) for a, b in ring(l)) for l in loops]
        rims = [l for l, w in zip(loops, winds) if abs(w) > math.pi]
        inner = [l for l, w in zip(loops, winds) if abs(w) <= math.pi]
        sides = [{plane[(b, a)][2] for a, b in ring(l)} for l in rims]
        whole = [len(s) == 1 and isinstance(next(iter(s)), int) for s in sides]   # rim lies in one flat face
        seam = None
        if c["full"]:
            # seam along one generator line from rim 0 to rim 1, crossing nothing else
            cands = rims[0] if not whole[0] else rims[1] if not whole[1] else rims[0]
            for v0 in cands:
                th, hits, clash = t[v0], [[], []], False
                for li, l in enumerate(rims + inner):
                    for a, b in ring(l):
                        d, x = wrap(t[b] - t[a]), wrap(t[v0] - t[a])
                        if abs(x) < eps:
                            hit = (a,)
                        elif eps < x < d - eps or d + eps < x < -eps:
                            hit = (a, b)
                        else:
                            continue
                        clash |= li >= 2
                        if li < 2:
                            hits[li].append(hit)
                if not clash and all(len(h) == 1 for h, w in zip(hits, whole) if not w):
                    seam = (th, hits)
                    break
            if seam is None:
                faceted.append(wall)
                continue
        # commit this cylinder
        curved.update(arcs)
        ends, chains = [], []
        if seam:
            th, hits = seam
            u = (math.cos(th), math.sin(th))

            def at(n, p0):                                     # the point at angle th on the cylinder, in plane (n, p0)
                base = tuple(c["origin"][k] + r * (u[0] * c["e1"][k] + u[1] * c["e2"][k]) for k in range(3))
                h = dot(n, sub(p0, base)) / dot(n, ax)
                return tuple(base[k] + h * ax[k] for k in range(3))

            for li, l in enumerate(rims):
                if whole[li]:
                    n, p0, _ = plane[(l[1], l[0])]
                    verts.append(at(n, p0))
                    rim_curve[frozenset(l)] = (ci, n, p0, len(verts) - 1)
                    ends.append(len(verts) - 1)
                    chains.append(None)
                    continue
                h = hits[li][0]
                seq = list(l)
                if len(h) == 1:
                    s = h[0]
                else:                                          # seam lands mid-edge: split that arc there
                    a, b = h
                    n, p0, _ = plane[(b, a)]
                    verts.append(at(n, p0))
                    s = len(verts) - 1
                    split[(min(a, b), max(a, b))] = s
                    curved[(min(a, s), max(a, s))] = curved[(min(s, b), max(s, b))] = (ci, n, p0)
                    seq.insert(seq.index(a) + 1, s)
                i = seq.index(s)
                ends.append(s)
                chains.append(seq[i:] + seq[:i])
        plan.append((ci, loops, rims, inner, ends, chains))
    if path is None:
        return [p[0] for p in plan]                            # dry run: which cylinders would be used

    # 4. write faces
    face_refs, planar = [], 0
    for n, p0, members, loops in groups:
        if loops:
            face_refs.append(face(n, p0, loops))
            planar += 1
        else:                                                  # pinched or single triangle: keep triangles
            for fi in members:
                f = rest[fi]
                face_refs.append(face(normal(verts, f), verts[f[0]], [list(f)]))
    for wall in faceted:
        for f in wall:
            face_refs.append(face(normal(verts, f), verts[f[0]], [list(f)]))
    for ci, loops, rims, inner, ends, chains in plan:
        c = cyls[ci]
        if c["full"]:
            seam = e(f"EDGE_CURVE('',{vertex(ends[0])},{vertex(ends[1])},{line(verts[ends[0]], verts[ends[1]])},.T.)")
            parts = []
            for li in (0, 1):
                parts += loop_edges(rims[li]) if chains[li] is None else \
                    [oriented(a, b) for a, b in ring(chains[li])]
                parts.append(e(f"ORIENTED_EDGE('',*,*,{seam},{'.T.' if li == 0 else '.F.'})"))
            bound_loops = [parts] + [loop_edges(l) for l in inner]
        else:
            bound_loops = [loop_edges(l) for l in loops]
        bounds = [e(f"FACE_BOUND('',{e(chr(39).join(['EDGE_LOOP(', '', ',(' + ','.join(p) + '))']))},.T.)")
                  for p in bound_loops]
        surf = e(f"CYLINDRICAL_SURFACE('',{placement(c['origin'], c['axis'], c['e1'])},{f6(c['r'])})")
        face_refs.append(e(f"ADVANCED_FACE('',({','.join(bounds)}),{surf},{'.T.' if c['boss'] else '.F.'})"))

    shell = e(f"{'CLOSED_SHELL' if closed else 'OPEN_SHELL'}('',({','.join(face_refs)}))")
    body = e(f"MANIFOLD_SOLID_BREP('{name}',{shell})") if closed else \
        e(f"SHELL_BASED_SURFACE_MODEL('{name}',({shell}))")
    mm = e("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    rad = e("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    sr = e("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-03),{mm},'distance_accuracy_value','')")
    ctx = e(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
            f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{rad},{sr})) REPRESENTATION_CONTEXT('',''))")
    world = placement((0, 0, 0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    kind = "ADVANCED_BREP_SHAPE_REPRESENTATION" if closed else "MANIFOLD_SURFACE_SHAPE_REPRESENTATION"
    rep = e(f"{kind}('',({world},{body}),{ctx})")
    app = e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    prod = e(f"PRODUCT('{name}','{name}','',({e(f'PRODUCT_CONTEXT(chr0,{app},chr1mechanicalchr1)'.replace('chr0', chr(39) * 2).replace('chr1', chr(39)))}))")
    e(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({prod}))")
    pdf = e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pdc = e(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
    pd = e(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
    e(f"SHAPE_DEFINITION_REPRESENTATION({e(f'PRODUCT_DEFINITION_SHAPE(chr0,chr0,{pd})'.replace('chr0', chr(39) * 2))},{rep})")

    with open(path, "w") as fh:
        fh.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('faceted from STL'),'2;1');\n"
                 f"FILE_NAME('{name}','2026-11-18T00:00:00',(''),(''),'stl2step.py','','');\n"
                 "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
        for i, s in enumerate(lines, 1):
            fh.write(f"#{i} = {s};\n")
        fh.write("ENDSEC;\nEND-ISO-10303-21;\n")
    full = sum(1 for p in plan if cyls[p[0]]["full"])
    return len(face_refs), planar, closed, (full, len(plan) - full)


def check(path):
    """Re-read a written file: every edge must be used once each way in a closed shell."""
    import re
    text = open(path).read()
    fwd = defaultdict(int)
    for ref, sense in re.findall(r"ORIENTED_EDGE\('',\*,\*,(#\d+),\.([TF])\.\)", text):
        fwd[(ref, sense)] += 1
    edges = {r for r, _ in fwd}
    return all(fwd[(r, "T")] == 1 and fwd[(r, "F")] == 1 for r in edges)


if __name__ == "__main__":
    args = sys.argv[1:]
    max_faces = int(args[args.index("--max-faces") + 1]) if "--max-faces" in args else 0
    tol = float(args[args.index("--tol") + 1]) if "--tol" in args else 0.02
    skip = {args.index(k) + 1 for k in ("--max-faces", "--tol") if k in args}
    files = [a for i, a in enumerate(args) if not a.startswith("--") and i not in skip]
    out_dir, files = files[0], files[1:]
    os.makedirs(out_dir, exist_ok=True)
    for path in files:
        name = os.path.splitext(os.path.basename(path))[0]
        verts, faces = read_stl(path)
        n0 = len(faces)
        faces = fix_folds(verts, faces)
        cyls = find_cylinders(verts, faces)
        if max_faces and n0 > max_faces:
            cyls = [cyls[i] for i in write_step(None, name, verts, faces, cyls)]  # lock only cylinders that get used
            verts, faces = decimate(verts, faces, max_faces, tol, keep={v for c in cyls for v in c["verts"]},
                                    planes=flat_planes(verts, faces))
            faces = fix_folds(verts, faces)
        out = os.path.join(out_dir, name + ".step")
        nf, planar, closed, (full, part) = write_step(out, name, verts, faces, cyls)
        ok = check(out) if closed else "open"
        print(f"{name:<36} tris {n0:>6} -> {len(faces):>6}  STEP faces {nf:>6} ({planar} flat, "
              f"{full} holes/pins + {part} partial cylinders of {len(cyls)} found)  "
              f"{'solid' if closed else 'SURFACE (mesh has gaps)'}  edges-check {ok}  "
              f"{os.path.getsize(out) / 1e6:5.1f} MB")
