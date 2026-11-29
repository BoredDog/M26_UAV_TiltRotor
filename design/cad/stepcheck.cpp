// Check STEP files with OpenCascade (the CAD kernel inside KiCad): solids, faces by type, validity,
// largest tolerance OCC needed (= biggest gap), volume. WHY=1 lists what is wrong in invalid files.
//
// Build (macOS with KiCad 10 installed, which ships OCCT 7.8.1 libraries but no headers):
//   1. Download github.com/Open-Cascade-SAS/OCCT/archive/refs/tags/V7_8_1.tar.gz and copy every
//      src/*/*.hxx, .lxx, .gxx into one folder, INC.
//   2. F=/Applications/KiCad/KiCad.app/Contents/Frameworks
//      clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -O1 -w -I $INC stepcheck.cpp \
//        $F/libTKDESTEP.7.8.dylib $F/libTKXSBase.7.8.dylib $F/libTKDE.7.8.dylib $F/libTKBRep.7.8.dylib \
//        $F/libTKTopAlgo.7.8.dylib $F/libTKG3d.7.8.dylib $F/libTKG2d.7.8.dylib $F/libTKGeomBase.7.8.dylib \
//        $F/libTKGeomAlgo.7.8.dylib $F/libTKMath.7.8.dylib $F/libTKernel.7.8.dylib $F/libTKShHealing.7.8.dylib \
//        $F/libTKBO.7.8.dylib $F/libTKPrim.7.8.dylib $F/libTKXCAF.7.8.dylib $F/libTKCAF.7.8.dylib \
//        $F/libTKLCAF.7.8.dylib $F/libTKCDF.7.8.dylib $F/libTKMesh.7.8.dylib $F/libTKBool.7.8.dylib \
//        -Wl,-rpath,$F -o stepcheck
// Usage: ./stepcheck file1.step [file2.step ...]
// Load STEP files with OpenCascade and report: solids, faces by type, validity, max tolerance, volume.
#include <STEPControl_Reader.hxx>
#include <TopoDS.hxx>
#include <TopoDS_Shape.hxx>
#include <TopExp_Explorer.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepGProp.hxx>
#include <GProp_GProps.hxx>
#include <BRepAdaptor_Surface.hxx>
#include <ShapeAnalysis_ShapeTolerance.hxx>
#include <cstdio>
#include <map>
#include <string>
#include <sstream>
#include <BRepCheck.hxx>
#include <BRepCheck_Result.hxx>
#include <BRepCheck_ListOfStatus.hxx>
#include <BRepAdaptor_Curve.hxx>
#include <cstdlib>
#include <Interface_Static.hxx>
#include <TopExp.hxx>
#include <TopTools_IndexedDataMapOfShapeListOfShape.hxx>
#include <BRep_Tool.hxx>
#include <TopoDS_Vertex.hxx>
int main(int argc, char** argv) {
  for (int i = 1; i < argc; i++) {
    STEPControl_Reader r;
    if (getenv("PREC")) { Interface_Static::SetIVal("read.precision.mode", 1); Interface_Static::SetRVal("read.precision.val", atof(getenv("PREC"))); }
    if (r.ReadFile(argv[i]) != IFSelect_RetDone) { printf("%s READ-FAIL\n", argv[i]); continue; }
    r.TransferRoots();
    TopoDS_Shape s = r.OneShape();
    int sol = 0, pl = 0, cyl = 0, oth = 0;
    for (TopExp_Explorer e(s, TopAbs_SOLID); e.More(); e.Next()) sol++;
    for (TopExp_Explorer e(s, TopAbs_FACE); e.More(); e.Next()) {
      GeomAbs_SurfaceType t = BRepAdaptor_Surface(TopoDS::Face(e.Current())).GetType();
      if (t == GeomAbs_Plane) pl++; else if (t == GeomAbs_Cylinder) cyl++; else oth++;
    }
    BRepCheck_Analyzer an(s);
    GProp_GProps g; BRepGProp::VolumeProperties(s, g);
    ShapeAnalysis_ShapeTolerance st;
    printf("%s solids=%d planes=%d cylinders=%d other=%d valid=%s maxtol=%.2g volume=%.1f\n", argv[i], sol, pl, cyl, oth,
           an.IsValid() ? "yes" : "NO", st.Tolerance(s, 1), g.Mass());
    if (!an.IsValid() && getenv("WHY")) {
      std::map<std::string, int> why;
      const TopAbs_ShapeEnum kinds[] = {TopAbs_VERTEX, TopAbs_EDGE, TopAbs_WIRE, TopAbs_FACE, TopAbs_SHELL, TopAbs_SOLID};
      const char* kn[] = {"vertex", "edge", "wire", "face", "shell", "solid"};
      for (int k = 0; k < 6; k++)
        for (TopExp_Explorer e(s, kinds[k]); e.More(); e.Next()) {
          Handle(BRepCheck_Result) res = an.Result(e.Current());
          if (res.IsNull()) continue;
          for (res->InitContextIterator(); res->MoreShapeInContext(); res->NextShapeInContext())
            for (BRepCheck_ListOfStatus::Iterator it(res->StatusOnShape()); it.More(); it.Next())
              if (it.Value() != BRepCheck_NoError) {
                std::ostringstream os; BRepCheck::Print(it.Value(), os);
                std::string w = std::string(kn[k]) + ": " + os.str(); w.erase(w.find_last_not_of("\n") + 1);
                if (why[w]++ == 0 && kinds[k] == TopAbs_FACE) {
                  BRepAdaptor_Surface a(TopoDS::Face(e.Current()));
                  printf("   first bad face: surface type %d\n", (int)a.GetType());
                }
              }
        }
      for (auto& [w, n] : why) printf("   %s x%d\n", w.c_str(), n);
      // edges used in the same direction by both faces (face orientation applied)
      TopTools_IndexedDataMapOfShapeListOfShape ef;
      TopExp::MapShapesAndAncestors(s, TopAbs_EDGE, TopAbs_FACE, ef);
      int shown = 0;
      for (int k = 1; k <= ef.Extent() && shown < 5; k++) {
        const TopTools_ListOfShape& fl = ef(k);
        if (fl.Extent() != 2) { printf("   edge with %d faces\n", fl.Extent()); shown++; continue; }
        TopAbs_Orientation o[2]; int j = 0; int types[2];
        for (TopTools_ListOfShape::Iterator it(fl); it.More(); it.Next(), j++) {
          TopoDS_Face f = TopoDS::Face(it.Value());
          types[j] = (int)BRepAdaptor_Surface(f).GetType();
          for (TopExp_Explorer x(f, TopAbs_EDGE); x.More(); x.Next())
            if (x.Current().IsSame(ef.FindKey(k))) { o[j] = x.Current().Orientation(); break; }
        }
        if (o[0] == o[1]) {
          gp_Pnt p = BRep_Tool::Pnt(TopExp::FirstVertex(TopoDS::Edge(ef.FindKey(k))));
          printf("   same-direction edge at (%.3f, %.3f, %.3f) between surface types %d and %d\n", p.X(), p.Y(), p.Z(), types[0], types[1]);
          shown++;
        }
      }
    }
  }
}
