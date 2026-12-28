"""The trunnion: a square bar glued through the cheeks and the gun.

The bar prints lying on a face. Its holes are the same square stood on a corner, so
that they print without supports. Dimensions are in millimetres.

    just watch trunnion.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Part,
    Plane,
    Polygon,
    chamfer,
    extrude,
)
from ocp_vscode import show_object


@dataclass(frozen=True)
class TrunnionSpec:
    side: float = 3.0  # across the flats
    length: float = 22.0
    hole: float = 3.2  # across the flats

    relief: float = 0.25  # chamfer on the long edges
    entry: float = 0.3  # chamfer on the ends


def diamond_hole(spec: TrunnionSpec, length: float) -> Part:
    """A solid to subtract: the hole along y, centred on the origin."""
    corner = spec.hole / math.sqrt(2)
    with BuildPart() as hole:
        with BuildSketch(Plane.XZ):
            Polygon((corner, 0), (0, corner), (-corner, 0), (0, -corner), align=None)
        extrude(amount=length / 2, both=True)

    assert hole.part is not None
    return hole.part


def trunnion(spec: TrunnionSpec) -> Part:
    """The bar along x, lying as it prints."""
    with BuildPart() as bar:
        Box(spec.length, spec.side, spec.side, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(bar.edges().filter_by(Axis.X), spec.relief)
        chamfer(bar.faces().filter_by(Axis.X).edges(), spec.entry)

    assert bar.part is not None
    return bar.part


def model() -> Part:
    return trunnion(TrunnionSpec())


if __name__ == "__main__":
    show_object(model(), name="trunnion")
