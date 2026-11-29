// Cut boxes out of a STEP solid with OpenCascade and write left + mirrored right copies (STEP and STL).
// Usage: ./boxcut in.step out_dir name_left name_right x0 y0 z0 x1 y1 z1 [more boxes...]
//   name_right "-" skips the mirrored copy. Mirror plane is y = 0 (MiniHawk's centre line).
// Build: same as stepcheck.cpp, plus $F/libTKDESTL.7.8.dylib $F/libTKFillet.7.8.dylib.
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
#include <gp_Ax2.hxx>
#include <cstdio>
#include <cstdlib>
#include <string>

static double vol(const TopoDS_Shape& s) { GProp_GProps g; BRepGProp::VolumeProperties(s, g); return g.Mass(); }

static void save(const TopoDS_Shape& s, const std::string& base) {
  STEPControl_Writer w;
  w.Transfer(s, STEPControl_AsIs);
  w.Write((base + ".step").c_str());
  BRepMesh_IncrementalMesh(s, 0.005, false, 0.1);  // facets already exact; fine deflection keeps holes round
  StlAPI_Writer stl;
  stl.Write(s, (base + ".stl").c_str());
}

int main(int argc, char** argv) {
  if (argc < 11 || (argc - 5) % 6) { fprintf(stderr, "usage: boxcut in.step out_dir left right x0 y0 z0 x1 y1 z1 ...\n"); return 1; }
  STEPControl_Reader r;
  if (r.ReadFile(argv[1]) != IFSelect_RetDone) { fprintf(stderr, "cannot read %s\n", argv[1]); return 1; }
  r.TransferRoots();
  TopoDS_Shape part = r.OneShape();
  TopTools_ListOfShape args, tools;
  args.Append(part);
  for (int i = 5; i < argc; i += 6)
    tools.Append(BRepPrimAPI_MakeBox(gp_Pnt(atof(argv[i]), atof(argv[i + 1]), atof(argv[i + 2])),
                                     gp_Pnt(atof(argv[i + 3]), atof(argv[i + 4]), atof(argv[i + 5]))).Shape());
  BRepAlgoAPI_Cut cut;
  cut.SetArguments(args);
  cut.SetTools(tools);
  cut.SetFuzzyValue(1e-4);
  cut.Build();
  if (!cut.IsDone()) { fprintf(stderr, "cut failed\n"); return 1; }
  TopoDS_Shape out = cut.Shape();
  bool ok = BRepCheck_Analyzer(out).IsValid();
  printf("%s: volume %.1f -> %.1f mm3 (removed %.1f), valid=%s\n", argv[3], vol(part), vol(out), vol(part) - vol(out),
         ok ? "yes" : "NO");
  if (!ok) return 2;
  std::string dir = argv[2];
  save(out, dir + "/" + argv[3]);
  if (std::string(argv[4]) != "-") {
    gp_Trsf m;
    m.SetMirror(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)));
    save(BRepBuilderAPI_Transform(out, m, true).Shape(), dir + "/" + argv[4]);
  }
  return 0;
}
