// MH7_Empennage-Full with a wire-boot notch: the T-Motor V2207's wire boot (sticks out ~6 mm, ~12 mm wide) points
// aft from the motor and hits the wall between the motor pocket (underside) and the triangular window. This cuts a
// 15 mm wide notch through that wall, from below up to the motor seat, so the boot passes and the wires drop into
// the window. The seat is tilted ~10.4 deg (z = 1.0 + 0.183 (x + 151) on y = 0, measured from the STL), so the cut is
// tilted with it. Usage: ./tail_wire_notch in.step out_base     Build: same as servo_horns.cpp.
#include <STEPControl_Reader.hxx>
#include <STEPControl_Writer.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <BRepAlgoAPI_Cut.hxx>
#include <BRepBuilderAPI_Transform.hxx>
#include <BRepMesh_IncrementalMesh.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepGProp.hxx>
#include <GProp_GProps.hxx>
#include <StlAPI_Writer.hxx>
#include <TopTools_ListOfShape.hxx>
#include <gp_Ax1.hxx>
#include <cmath>
#include <cstdio>
#include <string>

static double vol(const TopoDS_Shape& s) { GProp_GProps g; BRepGProp::VolumeProperties(s, g); return g.Mass(); }

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: tail_wire_notch in.step out_base\n"); return 1; }
  STEPControl_Reader r;
  if (r.ReadFile(argv[1]) != IFSelect_RetDone) { fprintf(stderr, "cannot read %s\n", argv[1]); return 1; }
  r.TransferRoots();
  TopoDS_Shape part = r.OneShape();
  // pivot on the seat at the pocket's aft edge; box top 0.2 mm above the seat for clearance. Starts at x = -153,
  // past the aft motor-screw slots, so the seat under the screws stays flat.
  const double px = -151.0, pz = 1.0, half = 7.5;
  TopoDS_Shape box = BRepPrimAPI_MakeBox(gp_Pnt(-153, -half, -16), gp_Pnt(-134, half, pz + 0.2)).Shape();
  gp_Trsf t;
  t.SetRotation(gp_Ax1(gp_Pnt(px, 0, pz), gp_Dir(0, 1, 0)), -std::atan(0.183));  // z rises toward +x, like the seat
  box = BRepBuilderAPI_Transform(box, t, true).Shape();
  TopTools_ListOfShape args, tools;
  args.Append(part);
  tools.Append(box);
  BRepAlgoAPI_Cut cut;
  cut.SetArguments(args);
  cut.SetTools(tools);
  cut.SetFuzzyValue(1e-4);
  cut.Build();
  if (!cut.IsDone()) { fprintf(stderr, "cut failed\n"); return 1; }
  TopoDS_Shape out = cut.Shape();
  bool ok = BRepCheck_Analyzer(out).IsValid();
  printf("volume %.1f -> %.1f mm3 (removed %.1f), valid=%s\n", vol(part), vol(out), vol(part) - vol(out), ok ? "yes" : "NO");
  if (!ok) return 2;
  std::string base = argv[2];
  STEPControl_Writer w;
  w.Transfer(out, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(out, 0.005, false, 0.1);
  StlAPI_Writer().Write(out, (base + ".stl").c_str());
  return 0;
}
