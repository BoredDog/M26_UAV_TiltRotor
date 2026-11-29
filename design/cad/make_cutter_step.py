"""Write a box solid as a STEP file, in MiniHawk assembly coordinates (mm).

Used for the spar cutter: python3 make_cutter_step.py
Change SPAR_SIDE / CLEARANCE and rerun if the test print is too tight or loose.
"""
import itertools

SPAR_SIDE, CLEARANCE = 8.0, 0.3          # square rod, total extra on the side
CX, CZ = -25.0, -3.0                     # centre of MiniHawk's 7 mm spar hole (x, z)
Y_END = 320.0                            # hole runs y = -320 .. +320 (640 mm spar)
OUT = "spar_cutter_8mm_square.step"


def box_step(lo, hi, name):
    lines, n = [], [0]

    def e(s):
        n[0] += 1
        lines.append(f"#{n[0]} = {s};")
        return f"#{n[0]}"

    f = lambda v: f"{v:.6f}"
    # 8 corners, index bits = (x, y, z) high/low
    verts = {}
    for i, (bx, by, bz) in enumerate(itertools.product((0, 1), repeat=3)):
        p = (lo[0], hi[0])[bx], (lo[1], hi[1])[by], (lo[2], hi[2])[bz]
        verts[(bx, by, bz)] = (p, e(f"VERTEX_POINT('',{e(f'CARTESIAN_POINT(\'\',({f(p[0])},{f(p[1])},{f(p[2])}))')})"))

    edges = {}

    def edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in edges:
            (pa, va), (pb, vb) = verts[key[0]], verts[key[1]]
            d = [pb[k] - pa[k] for k in range(3)]
            length = max(abs(c) for c in d)
            dirn = e(f"DIRECTION('',({','.join(f(c / length) for c in d)}))")
            line = e(f"LINE('',{e(f'CARTESIAN_POINT(\'\',({f(pa[0])},{f(pa[1])},{f(pa[2])}))')},{e(f'VECTOR(\'\',{dirn},{f(length)})')})")
            edges[key] = e(f"EDGE_CURVE('',{va},{vb},{line},.T.)")
        return f"ORIENTED_EDGE('',*,*,{edges[key]},{'.T.' if a < b else '.F.'})"

    faces = []
    for axis in range(3):
        for side in (0, 1):
            normal = [0, 0, 0]
            normal[axis] = 1 if side else -1
            u, v = [k for k in range(3) if k != axis]
            # corners of this face, counter-clockwise seen from outside (right-hand rule on normal)
            quad = []
            for cu, cv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                c = [0, 0, 0]
                c[axis], c[u], c[v] = side, cu, cv
                quad.append(tuple(c))
            if (normal[axis] > 0) != ((u, v) in ((0, 1), (1, 2), (2, 0))):
                quad.reverse()
            loop = e(f"EDGE_LOOP('',({','.join(e(edge(quad[i], quad[(i + 1) % 4])) for i in range(4))}))")
            origin = verts[quad[0]][0]
            ref = [0, 0, 0]
            ref[u] = 1
            place = e(f"AXIS2_PLACEMENT_3D('',{e(f'CARTESIAN_POINT(\'\',({f(origin[0])},{f(origin[1])},{f(origin[2])}))')},"
                      f"{e(f'DIRECTION(\'\',({f(normal[0])},{f(normal[1])},{f(normal[2])}))')},"
                      f"{e(f'DIRECTION(\'\',({f(ref[0])},{f(ref[1])},{f(ref[2])}))')})")
            faces.append(e(f"ADVANCED_FACE('',({e(f'FACE_OUTER_BOUND(\'\',{loop},.T.)')}),{e(f'PLANE(\'\',{place})')},.T.)"))

    solid = e(f"MANIFOLD_SOLID_BREP('{name}',{e(f'CLOSED_SHELL(\'\',({','.join(faces)}))')})")
    mm = e("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    rad = e("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    sr = e("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-03),{mm},'distance_accuracy_value','')")
    ctx = e(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
            f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{rad},{sr})) REPRESENTATION_CONTEXT('',''))")
    world = e(f"AXIS2_PLACEMENT_3D('',{e('CARTESIAN_POINT(\'\',(0.,0.,0.))')},{e('DIRECTION(\'\',(0.,0.,1.))')},{e('DIRECTION(\'\',(1.,0.,0.))')})")
    rep = e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('',({world},{solid}),{ctx})")
    app = e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    prod = e(f"PRODUCT('{name}','{name}','',({e(f'PRODUCT_CONTEXT(\'\',{app},\'mechanical\')')}))")
    e(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({prod}))")
    pdf = e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pd = e(f"PRODUCT_DEFINITION('design','',{pdf},{e(f'PRODUCT_DEFINITION_CONTEXT(\'part definition\',{app},\'design\')')})")
    e(f"SHAPE_DEFINITION_REPRESENTATION({e(f'PRODUCT_DEFINITION_SHAPE(\'\',\'\',{pd})')},{rep})")

    header = ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('spar cutter'),'2;1');\n"
              f"FILE_NAME('{name}','2026-11-18T00:00:00',(''),(''),'','','');\n"
              "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
    return header + "\n".join(lines) + "\nENDSEC;\nEND-ISO-10303-21;\n", edges


if __name__ == "__main__":
    h = (SPAR_SIDE + CLEARANCE) / 2
    text, edges = box_step((CX - h, -Y_END, CZ - h), (CX + h, Y_END, CZ + h), "spar_cutter")
    # self-check: a closed box has 12 edges, each used once forwards and once backwards
    assert len(edges) == 12
    for ref in edges.values():
        assert text.count(f"*,{ref},.T.)") == 1 and text.count(f"*,{ref},.F.)") == 1, ref
    open(OUT, "w").write(text)
    print(f"wrote {OUT}: {SPAR_SIDE + CLEARANCE:.1f} mm square, x {CX - h:.2f}..{CX + h:.2f}, "
          f"y {-Y_END:.0f}..{Y_END:.0f}, z {CZ - h:.2f}..{CZ + h:.2f}")
