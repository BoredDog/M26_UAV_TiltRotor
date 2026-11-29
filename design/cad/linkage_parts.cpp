// Tilt-linkage parts for the MiniHawk build, made with OpenCascade (writes STEP + STL, checks validity).
//   1. LNK_RodEnd_1p5mm    : glue-on rod end for 1.5 mm solid CF rod, M2 pivot hole. Print flat, PETG/ABS.
//   2. LNK_TiltHornAdapter : bolts on top of the stock MG90S horn; puts the pushrod pivot at 19.3 mm
//                            (MiniHawk's required tilt-arm length). Print flat top down, PETG/ABS.
//   3. MH7_TiltMount_B_M2 (+ _mirrored): MiniHawk TiltMount_B with the 1.2 mm ball-stud hole widened
//                            to 1.7 mm so an M2 screw threads in.
// Usage: ./linkage_parts TiltMount_B.step out_dir
// Build: same as stepcheck.cpp, plus $F/libTKDESTL.7.8.dylib.
#include <STEPControl_Reader.hxx>
#include <STEPControl_Writer.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <BRepPrimAPI_MakeCylinder.hxx>
#include <BRepPrimAPI_MakePrism.hxx>
#include <BRepBuilderAPI_MakePolygon.hxx>
#include <BRepBuilderAPI_MakeFace.hxx>
#include <BRepBuilderAPI_Transform.hxx>
#include <BRepAlgoAPI_Fuse.hxx>
#include <BRepAlgoAPI_Cut.hxx>
#include <BRepMesh_IncrementalMesh.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepGProp.hxx>
#include <GProp_GProps.hxx>
#include <ShapeUpgrade_UnifySameDomain.hxx>
#include <StlAPI_Writer.hxx>
#include <gp_Ax2.hxx>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

static int fails = 0;

static double vol(const TopoDS_Shape& s) { GProp_GProps g; BRepGProp::VolumeProperties(s, g); return g.Mass(); }

static void save(TopoDS_Shape s, const std::string& base) {
  ShapeUpgrade_UnifySameDomain u(s, true, true, false);  // merge faces split by the booleans
  u.Build();
  s = u.Shape();
  bool ok = BRepCheck_Analyzer(s).IsValid();
  if (!ok) fails++;
  printf("%-40s volume %8.1f mm3  valid=%s\n", base.c_str(), vol(s), ok ? "yes" : "NO");
  STEPControl_Writer w;
  w.Transfer(s, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(s, 0.01, false, 0.1);
  StlAPI_Writer().Write(s, (base + ".stl").c_str());
}

// vertical cylinder (axis +z) at (x, y), from z0 to z1
static TopoDS_Shape zcyl(double x, double y, double r, double z0, double z1) {
  return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape();
}
static TopoDS_Shape fuse(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Fuse(a, b).Shape(); }
static TopoDS_Shape cut(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Cut(a, b).Shape(); }

static TopoDS_Shape prism(const std::vector<gp_Pnt>& pts, double h) {
  BRepBuilderAPI_MakePolygon p;
  for (auto& q : pts) p.Add(q);
  p.Close();
  return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(), gp_Vec(0, 0, h)).Shape();
}

// plate = convex hull of two circles (stadium), thickness z0..z1
static TopoDS_Shape hull2(double x1, double y1, double r1, double x2, double y2, double r2, double z0, double z1) {
  double dx = x2 - x1, dy = y2 - y1, d = std::hypot(dx, dy), ux = dx / d, uy = dy / d;
  double c = (r1 - r2) / d, s = std::sqrt(1 - c * c);
  double n1x = c * ux - s * uy, n1y = c * uy + s * ux, n2x = c * ux + s * uy, n2y = c * uy - s * ux;
  std::vector<gp_Pnt> q = {gp_Pnt(x1 + r1 * n1x, y1 + r1 * n1y, z0), gp_Pnt(x2 + r2 * n1x, y2 + r2 * n1y, z0),
                           gp_Pnt(x2 + r2 * n2x, y2 + r2 * n2y, z0), gp_Pnt(x1 + r1 * n2x, y1 + r1 * n2y, z0)};
  TopoDS_Shape out = fuse(zcyl(x1, y1, r1, z0, z1), zcyl(x2, y2, r2, z0, z1));
  return fuse(out, prism(q, z1 - z0));
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: linkage_parts TiltMount_B.step out_dir\n"); return 1; }
  std::string dir = argv[2];

  // ---- 1. Rod end: eye (pivot axis z) at origin, rod along +x. Flat bottom at z = 0.
  {
    const double eyeR = 3.25, eyeT = 3.0, pivot = 2.3;     // M2 turns freely in a printed 2.3 mm hole
    const double sh0 = 3.5, sh1 = 16.0, shW = 5.0, shH = 5.0;  // shank box; starts past the screw head
    const double bore = 1.8, depth = 10.0;                  // 1.5 mm rod + glue gap (sideways holes print ~0.1 mm small)
    TopoDS_Shape s = zcyl(0, 0, eyeR, 0, eyeT);
    s = fuse(s, BRepPrimAPI_MakeBox(gp_Pnt(0, -shW / 2, 0), gp_Pnt(sh0, shW / 2, eyeT)).Shape());
    s = fuse(s, BRepPrimAPI_MakeBox(gp_Pnt(sh0, -shW / 2, 0), gp_Pnt(sh1, shW / 2, shH)).Shape());
    s = cut(s, zcyl(0, 0, pivot / 2, -1, eyeT + 1));
    s = cut(s, BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(sh1 - depth, 0, shH / 2), gp_Dir(1, 0, 0)), bore / 2, depth + 1).Shape());
    save(s, dir + "/LNK_RodEnd_1p5mm");
  }

  // ---- 2. Tilt horn adapter. Origin = servo axis; stock horn arm points along +x; horn top face at z = 0.
  {
    const double T = 3.0;                                    // plate thickness above the horn
    const double headHole = 4.6;                             // clears the horn's centre screw head, locates the adapter
    const double clampR = 15.5, slotHalf = 1.0, clampW = 2.3;  // stock horn's outer hole (~15.5 mm), slot covers 14.5-16.5
    const double armL = 19.3, ang = 22.0 * M_PI / 180;       // pivot radius (MiniHawk) and offset from the horn arm
    const double px = armL * std::cos(ang), py = armL * std::sin(ang);
    const double bossR = 3.0, bossDown = 2.0, tap = 1.7;     // M2 threads into 1.7 mm; boss sits beside the horn arm
    TopoDS_Shape s = hull2(0, 0, 4.0, clampR, 0, 3.6, 0, T);
    s = fuse(s, hull2(0, 0, 4.0, px, py, bossR, 0, T));
    s = fuse(s, hull2(clampR, 0, 3.6, px, py, bossR, 0, T));
    std::vector<gp_Pnt> tri = {gp_Pnt(0, 0, 0), gp_Pnt(clampR, 0, 0), gp_Pnt(px, py, 0)};
    s = fuse(s, prism(tri, T));
    s = fuse(s, zcyl(px, py, bossR, -bossDown, 0));
    s = cut(s, zcyl(0, 0, headHole / 2, -1, T + 1));
    s = cut(s, zcyl(clampR - slotHalf, 0, clampW / 2, -1, T + 1));
    s = cut(s, zcyl(clampR + slotHalf, 0, clampW / 2, -1, T + 1));
    s = cut(s, BRepPrimAPI_MakeBox(gp_Pnt(clampR - slotHalf, -clampW / 2, -1), gp_Pnt(clampR + slotHalf, clampW / 2, T + 1)).Shape());
    s = cut(s, zcyl(px, py, tap / 2, -bossDown - 1, T + 1));
    save(s, dir + "/LNK_TiltHornAdapter");
  }

  // ---- 3. TiltMount_B: widen the ball-stud hole (axis y, at x = 114.69, z = 13.29, y -137.5..-129.5) to 1.7 mm.
  {
    STEPControl_Reader r;
    if (r.ReadFile(argv[1]) != IFSelect_RetDone) { fprintf(stderr, "cannot read %s\n", argv[1]); return 1; }
    r.TransferRoots();
    TopoDS_Shape part = r.OneShape();
    TopoDS_Shape hole = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(114.69, -138.5, 13.29), gp_Dir(0, 1, 0)), 0.85, 10.0).Shape();
    BRepAlgoAPI_Cut c(part, hole);
    c.SetFuzzyValue(1e-4);
    c.Build();
    TopoDS_Shape out = c.Shape();
    printf("TiltMount_B: removed %.2f mm3 (expected ~%.2f)\n", vol(part) - vol(out), M_PI * (0.85 * 0.85 - 0.6 * 0.6) * 8.0);
    save(out, dir + "/MH7_TiltMount_B_M2");
    gp_Trsf m;
    m.SetMirror(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)));
    save(BRepBuilderAPI_Transform(out, m, true).Shape(), dir + "/MH7_TiltMount_B_M2_mirrored");
  }
  return fails ? 2 : 0;
}
