// Tilt hinge for an M3 x 40 screw (no bearings, no nut) + TPU flight-controller grommets. OpenCascade.
//   Nacelle walls: 3.0 -> 3.4 mm (screw turns freely). Tilt mount A bore: 3.0 -> 3.3 mm except the last 8 mm
//   at the inboard end, which stays 3.0 so the screw threads in and is held without a nut.
//   Hinge stack (MiniHawk Bearing version, left side): nacelle B wall y -137.6..-136.4, tilt mount -136..-104,
//   nacelle A wall -103.6..-102.4; 6 mm bearing pockets open outward from each wall.
// Usage: ./hinge_grommet_parts STEP-clean_dir petg_dir tpu_dir
// Build: same as linkage_parts.cpp.
#include <STEPControl_Reader.hxx>
#include <STEPControl_Writer.hxx>
#include <BRepPrimAPI_MakeCylinder.hxx>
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

static int fails = 0;
static double vol(const TopoDS_Shape& s) { GProp_GProps g; BRepGProp::VolumeProperties(s, g); return g.Mass(); }

static void save(TopoDS_Shape s, const std::string& base, bool unify = true) {
  if (unify) { ShapeUpgrade_UnifySameDomain u(s, true, true, false); u.Build(); s = u.Shape(); }
  bool ok = BRepCheck_Analyzer(s).IsValid();
  if (!ok) fails++;
  printf("%-44s volume %9.1f mm3  valid=%s\n", base.c_str(), vol(s), ok ? "yes" : "NO");
  STEPControl_Writer w;
  w.Transfer(s, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(s, 0.01, false, 0.1);
  StlAPI_Writer().Write(s, (base + ".stl").c_str());
}
static TopoDS_Shape read(const std::string& f) {
  STEPControl_Reader r;
  if (r.ReadFile(f.c_str()) != IFSelect_RetDone) { fprintf(stderr, "cannot read %s\n", f.c_str()); exit(1); }
  r.TransferRoots();
  return r.OneShape();
}
static TopoDS_Shape zcyl(double r, double z0, double z1) {
  return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(0, 0, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape();
}
// cylinder along +y at (x, z), from y0 to y1
static TopoDS_Shape ycyl(double x, double z, double r, double y0, double y1) {
  return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y0, z), gp_Dir(0, 1, 0)), r, y1 - y0).Shape();
}
static TopoDS_Shape fuzzycut(const TopoDS_Shape& a, const TopoDS_Shape& b) {
  BRepAlgoAPI_Cut c(a, b); c.SetFuzzyValue(1e-4); c.Build(); return c.Shape();
}
static TopoDS_Shape mirror(const TopoDS_Shape& s) {
  gp_Trsf m; m.SetMirror(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)));
  return BRepBuilderAPI_Transform(s, m, true).Shape();
}
// widen a hole, report removed vs expected (unify=false: keep MiniHawk's faceted faces untouched)
static void widen(const std::string& in, const std::string& out, TopoDS_Shape tool, double expect) {
  TopoDS_Shape part = read(in), cutp = fuzzycut(part, tool);
  printf("%s: removed %.2f mm3 (expected about %.2f)\n", out.c_str(), vol(part) - vol(cutp), expect);
  save(cutp, out, false);
  // mirror the original, then cut: mirroring the new cylinder faces gave an invalid STEP (Nacelle A)
  TopoDS_Shape mp = mirror(part), mc = fuzzycut(mp, mirror(tool));
  printf("%s_mirrored: removed %.2f mm3\n", out.c_str(), vol(mp) - vol(mc));
  save(mc, out + "_mirrored", false);
}

int main(int argc, char** argv) {
  if (argc < 4) { fprintf(stderr, "usage: hinge_grommet_parts STEP-clean_dir petg_dir tpu_dir\n"); return 1; }
  std::string src = argv[1], petg = argv[2], tpu = argv[3];
  const double ring = M_PI * (1.7 * 1.7 - 1.5 * 1.5);

  // Nacelle walls (1.2 mm thick) at hinge x = 97.4, z = 7.4: 3.0 -> 3.4 mm
  widen(src + "/MH7_Nacelle_A-Bearing.step", petg + "/MH7_Nacelle_A-Bearing_M3",
        ycyl(97.4, 7.4, 1.7, -105.0, -99.0), ring * 1.2);
  widen(src + "/MH7_Nacelle_B-Bearing.step", petg + "/MH7_Nacelle_B-Bearing_M3",
        ycyl(97.4, 7.4, 1.7, -141.5, -135.5), ring * 1.2);
  // Tilt mount A bore at x = 127.7, z = 2.3: 3.3 mm from the outboard end (-136) to -112; -112..-104 stays 3.0
  widen(src + "/MH7_TiltMount_A-Bearing.step", petg + "/MH7_TiltMount_A-Bearing_M3",
        ycyl(127.7, 2.3, 1.65, -137.0, -112.0), M_PI * (1.65 * 1.65 - 1.5 * 1.5) * 24.0);

  // Bushing for the 6 mm bearing pocket (2.5 mm deep): replaces an MR63 bearing
  save(fuzzycut(zcyl(3.0, 0, 2.5), zcyl(1.7, -1, 3.5)), petg + "/LNK_HingeBushing");

  // TPU grommets for a 30.5 mm flight controller with 4 mm holes, M3 screws, 1.6 mm board.
  // Bottom: 6.5 mm cushion under the board + 3.9 mm neck through the board hole (1.4 mm, shorter than the
  // board so the top washer clamps it). Top: 6.5 mm washer. M3 passes through a 3.2 mm hole.
  save(fuzzycut(BRepAlgoAPI_Fuse(zcyl(3.25, 0, 2.5), zcyl(1.95, 2.5, 3.9)).Shape(), zcyl(1.6, -1, 5)), tpu + "/FC_Grommet_Bottom");
  save(fuzzycut(zcyl(3.25, 0, 1.5), zcyl(1.6, -1, 3)), tpu + "/FC_Grommet_Top");
  return fails ? 2 : 0;
}
