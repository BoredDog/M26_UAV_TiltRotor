// TPU elevon hinge for MiniHawk's diamond hinge pockets (3 per wing). OpenCascade, writes STEP + STL.
// The pocket is a widened stretch of the elevon V-groove: two sloped faces (about 25 deg on the elevon side,
// 30 deg on the wing side, measured from the wing STLs) with a 1.5-2.5 mm gap at the bottom where the printed
// living hinge is cut away. This part is a V of two flat leaves: their outer faces glue onto the sloped faces
// and the corner where they meet sits at the bottom gap, where the TPU flexes as the elevon moves.
// Symmetric (both leaves 27.5 deg) so it can't go in backwards; TPU takes up the few degrees of difference.
// Usage: ./elevon_hinge out_dir      Build: same as linkage_parts.cpp.
#include <STEPControl_Writer.hxx>
#include <BRepBuilderAPI_MakePolygon.hxx>
#include <BRepBuilderAPI_MakeFace.hxx>
#include <BRepPrimAPI_MakePrism.hxx>
#include <BRepMesh_IncrementalMesh.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepGProp.hxx>
#include <GProp_GProps.hxx>
#include <StlAPI_Writer.hxx>
#include <cmath>
#include <cstdio>
#include <string>

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: elevon_hinge out_dir\n"); return 1; }
  const double a = 27.5 * M_PI / 180;  // leaf angle above the wing's chord line
  const double L = 7.5;                // leaf length along the slope (pockets allow 8+ mm)
  const double t = 0.8;                // leaf thickness: 2 lines of a 0.4 mm nozzle
  const double W = 10.0;               // width along the span (pockets are 11-12 mm at their narrowest)
  // Profile in the x-y plane of the part (y = height), extruded along z. Outer corner at the origin.
  const double c = std::cos(a), s = std::sin(a);
  gp_Pnt O(0, 0, 0), Lo(-L * c, L * s, 0), Li(-L * c + t * s, L * s + t * c, 0), I(0, t / c, 0),
      Ri(L * c - t * s, L * s + t * c, 0), Ro(L * c, L * s, 0);
  BRepBuilderAPI_MakePolygon p;
  for (const gp_Pnt& q : {O, Lo, Li, I, Ri, Ro}) p.Add(q);
  p.Close();
  TopoDS_Shape h = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(), gp_Vec(0, 0, W)).Shape();
  bool ok = BRepCheck_Analyzer(h).IsValid();
  GProp_GProps g; BRepGProp::VolumeProperties(h, g);
  printf("TPU_ElevonHinge: volume %.1f mm3, valid=%s, opening angle %.0f deg\n", g.Mass(), ok ? "yes" : "NO", 180 - 2 * 27.5);
  std::string base = std::string(argv[1]) + "/TPU_ElevonHinge";
  STEPControl_Writer w;
  w.Transfer(h, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(h, 0.01, false, 0.1);
  StlAPI_Writer().Write(h, (base + ".stl").c_str());
  return ok ? 0 : 2;
}
