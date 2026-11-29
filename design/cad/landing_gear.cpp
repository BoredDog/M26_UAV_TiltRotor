// Landing sled + ESP32-CAM pod for the MiniHawk build, in assembly coordinates (mm, +z = down, y = 0 = centre line).
//   Saddle: top follows the belly (profile measured from Nose_B, x -48..18, +0.2 mm gap), bolts to the belly
//           with the 4 flight-controller-tray screws (tray posts at x -40 / 10, y +-25) threading into 2.6 mm holes.
//   Sled:   two runners (y +-48..56, bottom at z 76 = 34 mm below the belly) on four 45-degree struts.
//   Pod:    ESP32-CAM (27 x 40.5 mm) lies camera-down on 4 corner posts, lens over a 35 x 22 mm window,
//           slides in from the open front end; wires go up through a 7 mm hole in the saddle.
// Usage: ./landing_gear belly_profile.txt out_dir     (profile lines: "y z", z = belly bottom surface)
// Build: same as linkage_parts.cpp.
#include <STEPControl_Writer.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <BRepPrimAPI_MakeCylinder.hxx>
#include <BRepPrimAPI_MakePrism.hxx>
#include <BRepBuilderAPI_MakePolygon.hxx>
#include <BRepBuilderAPI_MakeFace.hxx>
#include <BRepAlgoAPI_Fuse.hxx>
#include <BRepAlgoAPI_Cut.hxx>
#include <BRepMesh_IncrementalMesh.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepGProp.hxx>
#include <GProp_GProps.hxx>
#include <Bnd_Box.hxx>
#include <BRepBndLib.hxx>
#include <ShapeUpgrade_UnifySameDomain.hxx>
#include <StlAPI_Writer.hxx>
#include <gp_Ax2.hxx>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

static TopoDS_Shape box(double x0, double y0, double z0, double x1, double y1, double z1) {
  return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape();
}
static TopoDS_Shape fuse(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Fuse(a, b).Shape(); }
static TopoDS_Shape cut(const TopoDS_Shape& a, const TopoDS_Shape& b) { return BRepAlgoAPI_Cut(a, b).Shape(); }
static TopoDS_Shape zcyl(double x, double y, double r, double z0, double z1) {
  return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape();
}
// polygon given in the y-z plane, extruded along x from x0 to x1
static TopoDS_Shape yzPrism(const std::vector<std::pair<double, double>>& yz, double x0, double x1) {
  BRepBuilderAPI_MakePolygon p;
  for (auto& q : yz) p.Add(gp_Pnt(x0, q.first, q.second));
  p.Close();
  return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(), gp_Vec(x1 - x0, 0, 0)).Shape();
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: landing_gear belly_profile.txt out_dir\n"); return 1; }
  std::vector<std::pair<double, double>> prof;
  std::ifstream in(argv[1]);
  for (double y, z; in >> y >> z;) if (y >= -31 && y <= 31) prof.push_back({y, z + 0.2});
  if (prof.size() < 10) { fprintf(stderr, "profile too short\n"); return 1; }

  const double sx0 = -48, sx1 = 18, sBot = 46;             // saddle extent along x, flat underside
  const double rY0 = 48, rY1 = 56, rTop = 71, rBot = 76;   // runner cross-section (each side)
  const double rx0 = -70, rx1 = 80;                        // runner length
  const double strutX[2] = {-40, 10}, strutW = 8;          // struts under the screw posts
  const double podX = -15, podIn[2] = {41.5, 28}, wall = 1.6, podH = 20, floorT = 1.6;
  const double postTop = podH - 10.5;                      // board sits 10.5 mm above the floor (camera stack)

  // saddle
  std::vector<std::pair<double, double>> sp = prof;
  sp.push_back({prof.back().first, sBot});
  sp.push_back({prof.front().first, sBot});
  TopoDS_Shape g = yzPrism(sp, sx0, sx1);

  // struts + runners, both sides
  for (int side = -1; side <= 1; side += 2) {
    for (double sx : strutX) {
      std::vector<std::pair<double, double>> q = {{side * 24.0, sBot - 1}, {side * 32.0, sBot - 1},
                                                  {side * rY1, rTop + 0.5}, {side * rY0, rTop + 0.5}};
      if (side < 0) std::swap(q[0], q[1]), std::swap(q[2], q[3]);
      g = fuse(g, yzPrism(q, sx - strutW / 2, sx + strutW / 2));
    }
    double ya = side > 0 ? rY0 : -rY1, yb = side > 0 ? rY1 : -rY0;
    g = fuse(g, box(rx0, ya, rTop, rx1, yb, rBot));
  }

  // camera pod
  double ox = podIn[0] / 2 + wall, oy = podIn[1] / 2 + wall, zf = sBot + podH;  // zf = floor top
  g = fuse(g, box(podX - ox, -oy, sBot - 0.5, podX + ox, oy, zf + floorT));
  g = cut(g, box(podX - podIn[0] / 2, -podIn[1] / 2, sBot, podX + ox + 1, podIn[1] / 2, zf));  // cavity, front end open
  g = cut(g, box(podX - 17.5, -11, zf - 0.5, podX + 17.5, 11, zf + floorT + 1));               // lens window
  for (int i = -1; i <= 1; i += 2)
    for (int j = -1; j <= 1; j += 2) {
      double cx = podX + i * (podIn[0] / 2 - 1), cy = j * (podIn[1] / 2 - 1);
      g = fuse(g, box(cx - 1, cy - 1, sBot + postTop, cx + 1, cy + 1, zf + 0.1));               // 2 x 2 corner posts
    }

  // holes: M3 pilots under the tray posts, wire hole into the pod
  for (double sx : strutX)
    for (int s = -1; s <= 1; s += 2) g = cut(g, zcyl(sx, s * 25.0, 1.3, 30, sBot + 0.5));
  g = cut(g, zcyl(podX, 0, 3.5, 30, sBot + 0.5));

  ShapeUpgrade_UnifySameDomain u(g, true, true, false);
  u.Build();
  g = u.Shape();
  bool ok = BRepCheck_Analyzer(g).IsValid();
  GProp_GProps gp; BRepGProp::VolumeProperties(g, gp);
  Bnd_Box bb; BRepBndLib::Add(g, bb);
  double a, b, c, d, e, f; bb.Get(a, b, c, d, e, f);
  printf("LNK_LandingSled_CamPod: volume %.0f mm3 (solid PETG %.0f g), valid=%s, box x %.0f..%.0f y %.0f..%.0f z %.1f..%.1f\n",
         gp.Mass(), gp.Mass() * 1.27e-3, ok ? "yes" : "NO", a, d, b, e, c, f);
  std::string base = std::string(argv[2]) + "/LNK_LandingSled_CamPod";
  STEPControl_Writer w;
  w.Transfer(g, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(g, 0.02, false, 0.2);
  StlAPI_Writer().Write(g, (base + ".stl").c_str());
  return ok ? 0 : 2;
}
