"""Shared geometry and STEP export. All dimensions are in mm."""

from pathlib import Path

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Trsf, gp_Vec
from OCP.IFSelect import IFSelect_RetDone
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_ColorSurf, XCAFDoc_DocumentTool

MODELS = Path(__file__).resolve().parents[1] / "kicad" / "Module.3dshapes"
IVORY = (0.98, 0.96, 0.89)
TIN = (0.77, 0.79, 0.81)


def box(x1, x2, y1, y2, z1, z2):
    return BRepPrimAPI_MakeBox(gp_Pnt(x1, y1, z1), gp_Pnt(x2, y2, z2)).Shape()


def profile(x1, x2, yz):
    """Extrude a YZ outline along X."""
    path = BRepBuilderAPI_MakePolygon()
    for y, z in yz:
        path.Add(gp_Pnt(x1, y, z))
    path.Close()
    face = BRepBuilderAPI_MakeFace(path.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(x2 - x1, 0, 0)).Shape()


def join(a, b):
    op = BRepAlgoAPI_Fuse(a, b)
    op.SimplifyResult()
    return op.Shape()


def cut(a, b):
    return BRepAlgoAPI_Cut(a, b).Shape()


def write_assembly(path, parts):
    """Write colored STEP parts with optional repeated positions along X."""
    doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
    shapes = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    colors = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    assembly = shapes.NewShape()
    TDataStd_Name.Set_s(assembly, TCollection_ExtendedString(path.stem))

    def add(name, solid, rgb, positions):
        if not BRepCheck_Analyzer(solid).IsValid():
            raise ValueError(f"Invalid geometry for {name}")
        label = shapes.AddShape(solid, False)
        TDataStd_Name.Set_s(label, TCollection_ExtendedString(name))
        colors.SetColor(
            label, Quantity_Color(*rgb, Quantity_TOC_sRGB), XCAFDoc_ColorSurf
        )
        for i, x in enumerate(positions, 1):
            t = gp_Trsf()
            t.SetTranslation(gp_Vec(x, 0, 0))
            instance = shapes.AddComponent(assembly, label, TopLoc_Location(t))
            TDataStd_Name.Set_s(instance, TCollection_ExtendedString(f"{name}_{i}"))

    for part in parts:
        add(*part)
    shapes.UpdateAssemblies()
    writer = STEPCAFControl_Writer()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not writer.Transfer(doc) or writer.Write(str(path)) != IFSelect_RetDone:
        raise OSError(f"Failed to export {path}")
