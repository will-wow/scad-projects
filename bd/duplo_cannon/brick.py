"""A 2x2 Duplo-compatible block without studs on top.

Each stud is held by two ribs and the centre tube. The origin is the centre of the
underside. Dimensions are in millimetres.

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
    Locations,
    Mode,
    Part,
    Plane,
    PolarLocations,
    Polygon,
    Rot,
    chamfer,
    extrude,
    insert,
    revolve,
)
from ocp_vscode import show_object

STUD_PITCH = 16.0

Outline = list[tuple[float, float]]


@dataclass(frozen=True)
class BrickSpec:
    side: float = 31.8
    height: float = 19.2

    socket: float = 28.6  # between opposite walls
    depth: float = 5.5  # to the foot of the 45 degree haunches
    haunch: float = 2.0  # how far they rise, and how far they narrow the roof's bridges

    opening: float = 9.3  # across a stud, as if a rib stood on both sides of it
    rib_width: float = 1.2

    tube: float = 13.1  # outside diameter
    tube_wall: float = 1.6  # as the outer walls

    web: float = 1.2  # ties the tube to the walls under the roof
    web_foot: float = 0.6  # least depth of a web below the roof

    edge: float = 0.3  # chamfer on the walls' bottom edges, inside and out
    lead_in: float = 0.6  # chamfer at the foot of the ribs and the tube

    @property
    def rib_tip(self) -> float:
        """Distance of a rib's tip from the block's centre plane."""
        return (STUD_PITCH + self.opening) / 2

    @property
    def roof(self) -> float:
        """Height at which the block is solid right across."""
        return self.depth + self.haunch


def _prism(outline: Outline, width: float) -> Part:
    """An (x, z) outline, extruded `width` along y and centred on it."""
    with BuildPart() as prism:
        with BuildSketch(Plane.XZ):
            Polygon(*outline, align=None)
        extrude(amount=width / 2, both=True)

    assert prism.part is not None
    return prism.part


def _turned(outline: Outline) -> Part:
    """An (r, z) outline, revolved about the z axis."""
    with BuildPart() as turned:
        with BuildSketch(Plane.XZ):
            Polygon(*outline, align=None)
        revolve(axis=Axis.Z)

    assert turned.part is not None
    return turned.part


def _quarter(spec: BrickSpec) -> Part:
    """The room between two walls and two webs."""
    wall = spec.socket / 2
    web = spec.web / 2
    across = _prism(
        [
            (web, 0),
            (wall + spec.edge, 0),
            (wall, spec.edge),
            (wall, spec.depth),
            (wall - spec.haunch, spec.roof),
            (web + spec.haunch, spec.roof),
            (web, spec.depth),
        ],
        2 * spec.side,
    )
    with BuildPart() as quarter:
        insert(across)
        insert(Rot(0, 0, 90) * across, mode=Mode.INTERSECT)

    assert quarter.part is not None
    return quarter.part


def _arch(spec: BrickSpec) -> Part:
    """The opening under the web at +x."""
    wall = spec.socket / 2
    tube = spec.tube / 2
    crown = spec.roof - spec.web_foot
    spring = crown - (wall - tube) / 2
    inside = tube - 1
    return _prism(
        [
            (inside, 0),
            (wall + spec.edge, 0),
            (wall, spec.edge),
            (wall, spring),
            ((wall + tube) / 2, crown),
            (inside, spring - 1),
        ],
        spec.web + 2 * spec.haunch,
    )


def _rib(spec: BrickSpec) -> Part:
    outside = spec.socket / 2 + spec.edge
    return _prism(
        [
            (spec.rib_tip + spec.lead_in, 0),
            (outside, 0),
            (outside, spec.roof),
            (spec.rib_tip, spec.roof),
            (spec.rib_tip, spec.lead_in),
        ],
        spec.rib_width,
    )


def _cavity(spec: BrickSpec) -> Part:
    """The room for the studs."""
    tube = spec.tube / 2
    bore = tube - spec.tube_wall
    post = _turned(
        [
            (0, 0),
            (tube - spec.lead_in, 0),
            (tube, spec.lead_in),
            (tube, spec.depth),
            (tube + spec.haunch, spec.roof),
            (0, spec.roof),
        ]
    )
    hollow = _turned(
        [(0, 0), (bore, 0), (bore, spec.depth), (bore - spec.haunch, spec.roof), (0, spec.roof)]
    )
    quarter, arch, rib = _quarter(spec), _arch(spec), _rib(spec)

    with BuildPart() as cavity:
        with PolarLocations(0, 4):
            insert(quarter)
            insert(arch)
        with PolarLocations(0, 4):
            with Locations((0, -STUD_PITCH / 2), (0, STUD_PITCH / 2)):
                insert(rib, mode=Mode.SUBTRACT)
        insert(post, mode=Mode.SUBTRACT)
        insert(hollow)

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
