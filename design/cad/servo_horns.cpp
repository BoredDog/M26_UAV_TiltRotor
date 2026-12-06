// Printed MG90S servo horns with M2-ready holes (the stock horns have ~1 mm holes). OpenCascade, writes STEP + STL.
// Hub: smooth bore, pressed onto the 21-tooth ~4.8 mm metal spline so the spline cuts its own grooves (a 0.4 mm
// nozzle can't print the teeth). Smooth bore also means the horn can be pressed on at ANY angle. The stock horn
// screw goes through the top web into the shaft. Bore 4.1 mm (spline measured 4.2 mm with calipers).
//   SRV_HornElevon_oN : holes at 9.5 / 12.5 mm (MiniHawk elevon arm ~9.5 mm)
//   SRV_HornTilt_oN   : holes at 16.3 / 19.3 mm (MiniHawk tilt arm 19.3 mm; replaces LNK_TiltHornAdapter + clamp screw)
//   oN = N mm boss on the rod-end side of the arm end, to line the pushrod up (N = 0..4).
// Arm holes 2.0 mm, arm 3 mm thick (+ boss). Origin = shaft axis, z = 0 at hub bottom.
// Usage: ./servo_horns out_dir      Build: same as linkage_parts.cpp.
#include <STEPControl_Writer.hxx>
#include <BRepPrimAPI_MakeCylinder.hxx>
#include <BRepPrimAPI_MakeCone.hxx>
#include <BRepPrimAPI_MakePrism.hxx>
#include <BRepBuilderAPI_MakePolygon.hxx>
#include <BRepBuilderAPI_MakeFace.hxx>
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
  ShapeUpgrade_UnifySameDomain u(s, true, true, false);
  u.Build();
  s = u.Shape();
  bool ok = BRepCheck_Analyzer(s).IsValid();
  if (!ok) fails++;
  printf("%-40s volume %7.1f mm3 (%.2f g PLA)  valid=%s\n", base.c_str(), vol(s), vol(s) * 1.24e-3, ok ? "yes" : "NO");
  STEPControl_Writer w;
  w.Transfer(s, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(s, 0.01, false, 0.1);
  StlAPI_Writer().Write(s, (base + ".stl").c_str());
}
static TopoDS_Shape zcyl(double x, double r, double z0, double z1) {
  return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, 0, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape();
}
static TopoDS_Shape fuse(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Fuse(a, b).Shape(); }
static TopoDS_Shape cut(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Cut(a, b).Shape(); }
// plate = convex hull of two circles on the x axis, z0..z1
static TopoDS_Shape hull2(double r1, double x2, double r2, double z0, double z1) {
  double c = (r1 - r2) / x2, s = std::sqrt(1 - c * c);
  BRepBuilderAPI_MakePolygon p;
  p.Add(gp_Pnt(r1 * c, r1 * s, z0)); p.Add(gp_Pnt(x2 + r2 * c, r2 * s, z0));
  p.Add(gp_Pnt(x2 + r2 * c, -r2 * s, z0)); p.Add(gp_Pnt(r1 * c, -r1 * s, z0));
  p.Close();
  TopoDS_Shape q = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(), gp_Vec(0, 0, z1 - z0)).Shape();
  return fuse(fuse(zcyl(0, r1, z0, z1), zcyl(x2, r2, z0, z1)), q);
}

// straight slot = hull of two equal circles on the x axis, z0..z1
static TopoDS_Shape slot(double x1, double x2, double r, double z0, double z1) {
  TopoDS_Shape s = fuse(zcyl(x1, r, z0, z1), zcyl(x2, r, z0, z1));
  if (x2 - x1 > 1e-6) {
    BRepBuilderAPI_MakePolygon p;
    p.Add(gp_Pnt(x1, r, z0)); p.Add(gp_Pnt(x2, r, z0)); p.Add(gp_Pnt(x2, -r, z0)); p.Add(gp_Pnt(x1, -r, z0));
    p.Close();
    s = fuse(s, BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(), gp_Vec(0, 0, z1 - z0)).Shape());
  }
  return s;
}

// boss: extra thickness on the TOP face (the rod-end side) around the arm holes, moves the rod end outward
static TopoDS_Shape horn(double bore, const std::vector<double>& holes, double rootR, double tipR, double boss) {
  const double hubR = 3.9, boreDepth = 3.4, web = 1.2, H = boreDepth + web;  // hub 7.8 mm wide, 4.6 mm tall
  const double armT = 3.0, armZ0 = H - armT;                                  // arm flush with the hub top
  const double screw = 2.7, hole = 2.0;                                       // stock horn screw passes; 2.0 arm holes (team's request)
  TopoDS_Shape s = fuse(zcyl(0, hubR, 0, H), hull2(rootR, holes.back(), tipR, armZ0, H));
  if (boss > 0) s = fuse(s, slot(holes.front(), holes.back(), tipR, H, H + boss));
  s = cut(s, zcyl(0, bore / 2, -1, boreDepth));
  // 0.5 mm entry chamfer: the first layer squashes outward (elephant foot) and closes the bore mouth
  s = cut(s, BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(0, 0, -0.01), gp_Dir(0, 0, 1)), bore / 2 + 0.5, bore / 2, 0.51).Shape());
  s = cut(s, zcyl(0, screw / 2, -1, H + 1));
  for (double x : holes) s = cut(s, zcyl(x, hole / 2, armZ0 - 1, H + boss + 1));
  return s;
}

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: servo_horns out_dir\n"); return 1; }
  std::string dir = argv[1];
  // Dec 2026: team measured the spline at 4.2 mm; 4.5-4.7 bores were loose. Pushrod was a couple of mm out of line,
  // so each horn comes with a 0-4 mm boss under the rod end. Holes spaced 3 mm so 2 mm holes don't merge.
  // 4.1 printed too tight (ABS), 4.5 loose; team chose 4.25.
  const double bore = 4.25;
  for (int b = 0; b <= 4; b++) {
    std::string t = "_o" + std::to_string(b);
    save(horn(bore, {9.5, 12.5}, 3.6, 3.2, b), dir + "/SRV_HornElevon" + t);
    save(horn(bore, {16.3, 19.3}, 3.9, 3.2, b), dir + "/SRV_HornTilt" + t);
  }
  return fails ? 2 : 0;
}
