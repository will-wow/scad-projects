"""The base: a 2x2 block with a cradle for the gun and a cheek on either side of it.

The origin is the centre of the block's underside, with the muzzle towards +x.
Dimensions are in millimetres.

    just watch base.py
"""

from __future__ import annotations

from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    GeomType,
    Line,
    Location,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    Rot,
    Sketch,
    ThreePointArc,
    chamfer,
    extrude,
    insert,
    make_face,
    offset,
    revolve,
)
from ocp_vscode import show_object

from brick import BrickSpec, brick
from gun import GunSpec, profile
from trunnion import diamond_hole

# The fit on the studs. To loosen it, comment out the first line and use the second.
SOCKET = BrickSpec(opening=9.3, tube=12.9)  # two notches on the test pieces
# SOCKET = BrickSpec(opening=9.4, tube=12.9)  # four notches


FAR = 100.0


@dataclass(frozen=True)
class BaseSpec:
    block: BrickSpec = SOCKET
    gun: GunSpec = GunSpec()

    bar_x: float = 8.0
    bar_z: float = 20.7

    clearance: float = 0.25  # round the gun in its cradle
    mouth: float = 8.0  # radius of the cradle's flare at the front of the block

    cheek: float = 3.6  # thickness
    between: float = 14.8  # from one cheek to the other
    cheek_back: float = 3.0
    cheek_front: float = 13.0
    cheek_top: float = 26.2
    cut_back: float = 2.6  # chamfer on the cheeks' upper corners

    edge: float = 0.6  # chamfer on exposed edges


def seat(spec: BaseSpec) -> Location:
    """Where the gun goes, from standing on its muzzle."""
    return Pos(spec.bar_x, 0, spec.bar_z) * Rot(0, -90, 0) * Pos(0, 0, -spec.gun.trunnion_at)


def _grown(spec: BaseSpec) -> Sketch:
    """The gun's outline with the clearance round it.

    The arcs are redrawn because cutting with the ones `offset` returns removes nothing.
    """
    with BuildSketch() as wide:
        insert(offset(profile(spec.gun), spec.clearance))
        Rectangle(FAR, FAR, align=(Align.MIN, Align.CENTER), mode=Mode.INTERSECT)
    with BuildSketch() as grown:
        with BuildLine():
            for edge in wide.sketch.edges():
                if edge.geom_type == GeomType.LINE:
                    Line(edge @ 0, edge @ 1)
                else:
                    ThreePointArc(edge @ 0, edge @ 0.5, edge @ 1)
        make_face()

    return grown.sketch


def _cradle(spec: BaseSpec) -> Part:
    """The room for the gun, where the gun sits, flared at the front of the block."""
    front = spec.gun.trunnion_at + spec.bar_x - spec.block.side / 2
    mouth = spec.mouth + 1
    with BuildPart() as room:
        with BuildSketch(Plane.XZ):
            insert(_grown(spec))
            Polygon((0, front - 1), (mouth, front - 1), (0, front - 1 + mouth), align=None)
        revolve(axis=Axis.Z)

    assert room.part is not None
    return seat(spec) * room.part


def _cheek(spec: BaseSpec) -> Part:
    """One cheek, centred on y = 0."""
    foot, top = spec.block.height, spec.cheek_top
    back, front, cut = spec.cheek_back, spec.cheek_front, spec.cut_back
    with BuildPart() as cheek:
        with BuildSketch(Plane.XZ):
            Polygon(
                (back, foot),
                (front, foot),
                (front, top - cut),
                (front - cut, top),
                (back + cut, top),
                (back, top - cut),
                align=None,
            )
        extrude(amount=spec.cheek / 2, both=True)
        sides = cheek.faces().filter_by(Axis.Y).edges()
        chamfer(sides.filter_by(lambda e: foot + 1e-6 < e.center().Z), spec.edge)

    assert cheek.part is not None
    return cheek.part


def base(spec: BaseSpec) -> Part:
    """The base, standing as it prints."""
    block, cradle, cheek = brick(spec.block), _cradle(spec), _cheek(spec)
    with BuildPart() as whole:
        insert(block)
        chamfer(whole.faces().sort_by(Axis.Z)[-1].edges(), spec.edge)
        insert(cradle, mode=Mode.SUBTRACT)
        out = (spec.between + spec.cheek) / 2
        with Locations((0, -out, 0), (0, out, 0)):
            insert(cheek)
        with Locations((spec.bar_x, 0, spec.bar_z)):
            insert(diamond_hole(spec.gun.trunnion, 2 * spec.block.side), mode=Mode.SUBTRACT)

    assert whole.part is not None
    return whole.part


def model() -> Part:
    return base(BaseSpec())


if __name__ == "__main__":
    show_object(model(), name="base")
