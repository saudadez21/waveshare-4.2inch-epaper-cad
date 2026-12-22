"""Build the V2 display and folded flex cable."""

from math import atan2, cos, pi, sin

from geometry import MODELS, box, cut, join, write_assembly
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakePolygon,
    BRepBuilderAPI_MakeWire,
)
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec

# Panel dimensions in mm from the V2 manual, sections 3 and 4.
# Window tuples give width, height and inset from the top edge.
WIDTH, HEIGHT, THICKNESS = 91.0, 77.0, 1.20
ACTIVE = (84.8, 63.6, 3.10)
VIEW = (85.8, 64.5, 2.60)
FILM = (86.8, 69.0, 2.10)
PROTECTOR = (89.2, 71.4, 0.90)
GLASS = 0.70
TAPE = 0.30  # Gap for the cable behind the glass.

# J3 relative to the board center, viewed from the display (+X right, +Y up).
J3_X, J3_Y = -22.670001, -22.61
BOARD = 1.72
SEATING = 0.05  # KiCad offsets the models on both faces by this amount.
MOUTH_OFFSET = 4.40  # From the J3 origin to the front of the socket.
TAIL_WIDTH = 12.50
TAIL_CENTER_Z = -(BOARD + 2 * SEATING + 0.835)
SPAN, ROOT_WIDTH = 36.70, 15.90
WEB, STIFFENER = 0.12, 0.155
BEND_Y, BEND_RUN = -29.36, 4.90  # Bend location and run across the PCB slot.
NOSE = 0.55  # Straight run past the glass before the half-turn.
BOND = 0.90  # Landing on the ledge, inside the glass outline.

WHITE = (0.94, 0.94, 0.93)
EDGE = (0.73, 0.76, 0.77)
MASK = (0.86, 0.87, 0.87)
PAPER = (0.795, 0.818, 0.815)
PAD = (0.28, 0.29, 0.29)
AMBER = (0.67, 0.40, 0.15)
COVER = (0.40, 0.24, 0.11)


def rounded(left, right, bottom, top, z, height, radius):
    wire = BRepBuilderAPI_MakeWire()
    r = radius
    first = last = None
    for cx, cy, angle in (
        (right - r, top - r, 0),
        (left + r, top - r, pi / 2),
        (left + r, bottom + r, pi),
        (right - r, bottom + r, 3 * pi / 2),
    ):
        pts = [
            gp_Pnt(cx + r * cos(a), cy + r * sin(a), z)
            for a in (angle, angle + pi / 4, angle + pi / 2)
        ]
        if last is None:
            first = pts[0]
        else:
            wire.Add(BRepBuilderAPI_MakeEdge(last, pts[0]).Edge())
        wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(*pts).Value()).Edge())
        last = pts[-1]
    wire.Add(BRepBuilderAPI_MakeEdge(last, first).Edge())
    face = BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, height)).Shape()


def window(spec, z, thickness, radius=0):
    w, h, inset = spec
    top = HEIGHT / 2 - inset
    if radius:
        return rounded(-w / 2, w / 2, top - h, top, z, thickness, radius)
    return box(-w / 2, w / 2, top - h, top, z, z + thickness)


def panel(path):
    back = TAPE + GLASS
    face = TAPE + THICKNESS
    lip = face - 0.08
    # Keep the adhesive clear of the flex return and four corner holes.
    adhesive = rounded(-44, 44, -28.0, 37.0, 0, TAPE, 1.0)
    glass = window((WIDTH, HEIGHT, 0), TAPE, GLASS, 0.35)
    sheet = window(PROTECTOR, back, lip - back, 0.85)
    film = window(FILM, lip, face - lip, 0.32)
    notch = rounded(-39.4, 39.4, -34.0, -29.75, lip - 0.1, 0.3, 1.4)
    film = cut(film, notch)
    film = cut(film, window(VIEW, lip - 0.1, 0.3, 0.20))
    surround = cut(window(VIEW, lip, face - lip, 0.20), window(ACTIVE, lip - 0.1, 0.3))
    ink = window(ACTIVE, lip, face - lip)
    centers = [-41.26, 41.26]
    for x in centers:
        film = cut(
            film, rounded(x - 1.87, x + 1.87, -32.23, -28.78, lip - 0.1, 0.3, 0.22)
        )
    tab = rounded(-1.87, 1.87, -32.23, -28.78, lip, face - lip, 0.22)
    axis = gp_Ax2(gp_Pnt(0, -30.43, lip), gp_Dir(0, 0, 1))

    def disc(r):
        return BRepPrimAPI_MakeCylinder(axis, r, face - lip).Shape()

    driver = rounded(-6.7, 6.7, -36.65, -35.58, back, 0.16, 0.12)
    write_assembly(
        path,
        [
            ("Adhesive", adhesive, (0.26, 0.27, 0.27), [0]),
            ("Glass", glass, WHITE, [0]),
            ("ProtectiveSheet", sheet, WHITE, [0]),
            ("FilmBorder", film, MASK, [0]),
            ("ViewingBorder", surround, EDGE, [0]),
            ("ActiveArea", ink, PAPER, [0]),
            ("Terminal", cut(tab, disc(1.03)), (0.56, 0.57, 0.57), centers),
            ("Ring", cut(disc(1.03), disc(0.68)), PAD, centers),
            ("Center", disc(0.68), (0.89, 0.87, 0.79), centers),
            ("Driver", driver, EDGE, [0]),
        ],
    )


def plan(points, low, high):
    wire = BRepBuilderAPI_MakePolygon()
    for x, y in points:
        wire.Add(gp_Pnt(x, y, low))
    wire.Close()
    face = BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, high - low)).Shape()


def strip(left, right, path):
    """Extrude a YZ path. A pair of points denotes an arc midpoint and end."""

    def point(p):
        return gp_Pnt(left, *p)

    wire = BRepBuilderAPI_MakeWire()
    start = point(path[0])
    for segment in path[1:] + path[:1]:
        if isinstance(segment[0], tuple):
            mid, end = map(point, segment)
            wire.Add(
                BRepBuilderAPI_MakeEdge(
                    GC_MakeArcOfCircle(start, mid, end).Value()
                ).Edge()
            )
        else:
            end = point(segment)
            wire.Add(BRepBuilderAPI_MakeEdge(start, end).Edge())
        start = end
    face = BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(right - left, 0, 0)).Shape()


def cable(path):
    left, right = J3_X - TAIL_WIDTH / 2, J3_X + TAIL_WIDTH / 2
    root = left + SPAN
    mouth = J3_Y - MOUTH_OFFSET
    start = BEND_Y
    finish = start - BEND_RUN
    half = WEB / 2
    low = TAIL_CENTER_Z
    mid = TAPE / 2
    high = TAPE + GLASS + half
    # Two tangent arcs carry the cable through the PCB slot.
    rise = mid - low
    radius = (BEND_RUN**2 + rise**2) / (4 * rise)
    angle = 2 * atan2(rise, BEND_RUN)
    fold = (high - mid) / 2
    edge = -HEIGHT / 2
    nose = edge - NOSE
    if not nose < finish < start < mouth or TAPE <= WEB or fold <= half:
        raise ValueError("Check the socket, slot and glass clearances")

    def ramp(h):
        a, b = radius - h, radius + h
        return [
            (start, low + h),
            (start - a * sin(angle / 2), low + radius - a * cos(angle / 2)),
            (start - a * sin(angle), low + radius - a * cos(angle)),
            (finish + b * sin(angle / 2), mid - radius + b * cos(angle / 2)),
            (finish, mid + h),
        ]

    a, b, c, d, e = ramp(-half)
    f, g, h, i, j = ramp(half)
    tail = strip(
        left,
        right,
        [
            (mouth, low - half),
            a,
            (b, c),
            (d, e),
            j,
            (i, h),
            (g, f),
            (mouth, low + half),
        ],
    )

    # Widen the cable only after it clears the slot.
    under = plan(
        [
            (left, finish),
            (right, finish),
            (right + 2.3, finish + 2.3),
            (root - 0.5, finish + 2.3),
            (root, finish + 1.8),
            (root, nose),
            (root - ROOT_WIDTH, nose),
            (root - ROOT_WIDTH, edge + 0.6),
            (root - ROOT_WIDTH - 0.6, edge + 1.2),
            (left + 0.6, edge + 1.2),
            (left, edge + 1.8),
        ],
        mid - half,
        mid + half,
    )

    # Keep the cable thickness constant around the glass edge.
    end = edge + BOND
    loop = strip(
        root - ROOT_WIDTH,
        root,
        [
            (nose, mid - half),
            ((nose - fold - half, mid + fold), (nose, high + half)),
            (end, high + half),
            (end, high - half),
            (nose, high - half),
            ((nose - fold + half, mid + fold), (nose, mid + half)),
        ],
    )
    web = join(join(tail, under), loop)
    seal = box(root - ROOT_WIDTH, root, edge, end, high + half, high + half + 0.04)
    stiffener = box(left, right, start, mouth, low - half - STIFFENER, low - half)
    write_assembly(
        path,
        [
            ("Polyimide", web, AMBER, [0]),
            ("BondCover", seal, WHITE, [0]),
            ("Stiffener", stiffener, COVER, [0]),
        ],
    )
    print(f"FPC bend radii: {fold:.3f} and {radius:.3f} mm")


if __name__ == "__main__":
    panel(MODELS / "EPD-4in2-V2.step")
    cable(MODELS / "FPC-24-Folded.step")
