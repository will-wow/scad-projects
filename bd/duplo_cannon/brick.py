"""A 1x1 Duplo-compatible block without a stud on top.

There is no centre tube, so four ribs do all the gripping. The origin is the
centre of the underside. Dimensions are in millimetres.

    just watch brick.py
"""

from __future__ import annotations

from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Mode,
    Part,
    Plane,
    PolarLocations,
    Polygon,
    Rot,
    chamfer,
    extrude,
    insert,
)
from ocp_vscode import show_object


@dataclass(frozen=True)
class BrickSpec:
    side: float = 15.8
    height: float = 19.2

    socket: float = 12.6  # between opposite walls
    depth: float = 5.5  # to the foot of the 45 degree vault
    opening: float = 9.4  # between opposite ribs
    rib_width: float = 1.2

    edge: float = 0.3  # chamfer on the bottom edges, inside and out
    lead_in: float = 0.6  # chamfer at the foot of each rib

    @property
    def apex(self) -> float:
        """Height of the vault's point above the underside."""
        return self.depth + self.socket / 2


def _prism(corners: list[tuple[float, float]], width: float) -> Part:
    """An (x, z) outline, extruded `width` along y and centred on it."""
    with BuildPart() as prism:
        with BuildSketch(Plane.XZ):
            Polygon(*corners, align=None)
        extrude(amount=width / 2, both=True)

    assert prism.part is not None
    return prism.part


def _cavity(spec: BrickSpec) -> Part:
    """The room for the stud."""
    wall = spec.socket / 2
    mouth = wall + spec.edge
    vaulted = _prism(
        [
            (-mouth, 0),
            (mouth, 0),
            (wall, spec.edge),
            (wall, spec.depth),
            (0, spec.apex),
            (-wall, spec.depth),
            (-wall, spec.edge),
        ],
        2 * mouth,
    )
    tip = spec.opening / 2
    rib = _prism(
        [
            (tip + spec.lead_in, 0),
            (mouth, 0),
            (mouth, spec.apex),
            (tip, spec.apex),
            (tip, spec.lead_in),
        ],
        spec.rib_width,
    )
    with BuildPart() as cavity:
        insert(vaulted)
        insert(Rot(0, 0, 90) * vaulted, mode=Mode.INTERSECT)
        with PolarLocations(0, 4):
            insert(rib, mode=Mode.SUBTRACT)

    assert cavity.part is not None
    return cavity.part


def brick(spec: BrickSpec) -> Part:
    """The block with its socket, standing as it prints."""
    cavity = _cavity(spec)
    with BuildPart() as block:
        Box(spec.side, spec.side, spec.height, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(block.faces().sort_by(Axis.Z)[0].edges(), spec.edge)
        insert(cavity, mode=Mode.SUBTRACT)

    assert block.part is not None
    return block.part


def model() -> Part:
    return brick(BrickSpec())


if __name__ == "__main__":
    show_object(model(), name="brick")
