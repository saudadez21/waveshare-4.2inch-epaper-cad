"""Build the side-entry PH connector (P2)."""

from geometry import IVORY, MODELS, TIN, box, cut, join, profile, write_assembly
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt

# P2 pin numbers increase from +X to -X, opposite the order below.
PINS = range(-7, 8, 2)


def housing():
    shell = box(-9.15, 9.15, -4.4, 1.6, 0.1, 5.5)
    wing = [(-4.4, 0.1), (3.2, 0.1), (3.2, 2.85), (1.6, 3.75), (1.6, 5.5), (-4.4, 5.5)]
    for x in (-9.95, 9.15):
        shell = join(shell, profile(x, x + 0.8, wing))

    # Leave clearance for the plug latch and side keys.
    shell = cut(shell, box(-8.3, 8.3, -4.5, 0.36, 0.65, 4.4))
    shell = cut(shell, box(-5.8, 5.8, -4.5, 0.36, 4.35, 5.08))
    shell = cut(shell, box(-10, 10, -4.6, -2.9, 2.64, 3.4))
    axis = gp_Ax2(gp_Pnt(-10, -2.9, 3.02), gp_Dir(1, 0, 0))
    shell = cut(shell, BRepPrimAPI_MakeCylinder(axis, 0.38, 20).Shape())
    for side in (-1, 1):
        outer = 10 * side
        shell = cut(shell, box(9.05 * side, outer, -3.6, 1.1, 2.64, 4.7))
        shell = cut(shell, box(8.87 * side, outer, -4.55, -1.36, 0, 1.28))
        shell = cut(shell, box(9.0 * side, outer, -4.55, -3.56, 1.2, 2.2))
        shell = cut(shell, box(9.55 * side, outer, -3.7, -1.36, 1.2, 2.4))

    # Pin openings and guides.
    for x in PINS:
        shell = cut(shell, box(x - 0.25, x + 0.25, 0.26, 1.7, 2.84, 3.34))
        shell = join(shell, box(x - 0.24, x + 0.24, -3.7, 0.9, 0, 0.1))
    for x in (-6, -4, 4, 6):
        shell = join(
            shell,
            profile(
                x - 0.2, x + 0.2, [(-3, 0.65), (0.36, 0.65), (0.36, 0.95), (-2.7, 0.95)]
            ),
        )
    return cut(shell, box(-8.3, -7.3, -4.45, -4.16, 5.0, 5.6))


def terminal():
    return profile(
        -0.25,
        0.25,
        [
            (-3.45, 3.24),
            (-3.05, 3.34),
            (1.88, 3.34),
            (2.14, 3.29),
            (2.36, 3.14),
            (2.5, 2.92),
            (2.55, 2.66),
            (2.55, 0.68),
            (2.6, 0.55),
            (2.73, 0.5),
            (3.92, 0.5),
            (4.2, 0.4),
            (4.2, 0.08),
            (3.92, 0),
            (2.73, 0),
            (2.47, 0.05),
            (2.25, 0.2),
            (2.1, 0.42),
            (2.05, 0.68),
            (2.05, 2.66),
            (2, 2.79),
            (1.88, 2.84),
            (-3.05, 2.84),
            (-3.45, 2.94),
        ],
    )


def hold_down():
    return profile(
        -0.21,
        0.21,
        [
            (-4.35, 0.12),
            (-4.23, 0),
            (-1.65, 0),
            (-1.46, 0.2),
            (-1.46, 1.28),
            (-1.84, 1.28),
            (-1.84, 0.46),
            (-4, 0.46),
            (-4, 1.95),
            (-4.35, 1.95),
        ],
    )


def export(path):
    write_assembly(
        path,
        [
            ("Housing", housing(), IVORY, [0]),
            ("Contact", terminal(), TIN, PINS),
            ("HoldDown", hold_down(), TIN, [-9.35, 9.35]),
        ],
    )


if __name__ == "__main__":
    export(MODELS / "PH-8-SMT.step")
