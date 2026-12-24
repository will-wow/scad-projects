"""The cannon: a short, fat muzzle-loader, turned as one solid.

It stands as it prints: muzzle face on the bed at the origin, bore along +z. Shapes are
in calibres (bore diameters), and fits are in millimetres.

    just watch gun.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from build123d import (
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Line,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    Polyline,
    SagittaArc,
    Sketch,
    ThreePointArc,
    insert,
    make_face,
    revolve,
)
from ocp_vscode import show_object

from trunnion import TrunnionSpec, diamond_hole

LEAN = math.radians(45)  # steepest a ring's underside may lean


@dataclass(frozen=True)
class Ring:
    """A raised, rounded ring round the barrel."""

    at: float  # centre, as a fraction of the length from the muzzle face
    proud: float  # calibres


@dataclass(frozen=True)
class GunSpec:
    calibre: float = 6.2  # mm
    length: float = 36.0  # mm, muzzle face to the back of the base ring

    # Diameters, in calibres.
    swell: float = 2.05  # at the muzzle face
    neck: float = 1.8
    breech: float = 2.4
    cascabel: float = 0.8

    # Along the axis, in calibres.
    lip: float = 0.2  # the straight band at the muzzle face
    muzzle: float = 0.9  # muzzle face to the neck
    base_of_breech: float = 0.25
    cascabel_length: float = 0.12  # without its dome

    rings: tuple[Ring, ...] = (Ring(0.24, 0.09), Ring(0.47, 0.08), Ring(0.84, 0.08))
    base_ring: float = 0.09  # proud

    bore_depth: float = 13.6  # mm, to its point
    edge: float = 0.3  # mm, chamfer round the muzzle face and the mouth of the bore

    trunnion: TrunnionSpec = TrunnionSpec()
    trunnion_at: float = 23.9  # mm from the muzzle face


def _teardrop(start: tuple[float, float], radius: float) -> tuple[float, float]:
    """Draw a round moulding with a chamfered underside, and return its top."""
    x, y = start
    middle = y + radius / math.sin(LEAN)
    tangent = (x + radius * math.cos(LEAN), middle - radius * math.sin(LEAN))
    top = (x, middle + radius)
    Line(start, tangent)
    ThreePointArc(tangent, (x + radius, middle), top)
    return top


def profile(spec: GunSpec) -> Sketch:
    """Half the gun's outline, without its bore: x is the radius, y the height."""
    cal = spec.calibre
    swell = spec.swell * cal / 2
    neck = (spec.neck * cal / 2, spec.muzzle * cal)
    breech = spec.breech * cal / 2
    cascabel = spec.cascabel * cal / 2

    def barrel(y: float) -> tuple[float, float]:
        along = (y - neck[1]) / (spec.length - neck[1])
        return neck[0] + (breech - neck[0]) * along, y

    with BuildSketch() as half:
        with BuildLine():
            lip = (swell, spec.lip * cal)
            Polyline((0, 0), (swell - spec.edge, 0), (swell, spec.edge), lip)
            SagittaArc(lip, neck, 0.15 * cal)

            here = neck
            for ring in spec.rings:
                radius = ring.proud * cal
                foot = barrel(ring.at * spec.length - radius / math.sin(LEAN))
                Line(here, foot)
                here = _teardrop(foot, radius)

            radius = spec.base_ring * cal
            foot = barrel(spec.length - radius - radius / math.sin(LEAN))
            Line(here, foot)
            here = _teardrop(foot, radius)

            stub = (cascabel, spec.length + spec.base_of_breech * cal)
            SagittaArc(here, stub, -0.2 * spec.base_of_breech * cal)
            dome = (cascabel, stub[1] + spec.cascabel_length * cal)
            Line(stub, dome)
            corner = cascabel * math.sqrt(0.5)
            tip = (0, dome[1] + cascabel)
            ThreePointArc(dome, (corner, dome[1] + corner), tip)
            Line(tip, (0, 0))
        make_face()

    return half.sketch


def _bore(spec: GunSpec) -> Part:
    radius = spec.calibre / 2
    with BuildPart() as bore:
        with BuildSketch(Plane.XZ):
            Polygon(
                (0, 0),
                (radius + spec.edge, 0),
                (radius, spec.edge),
                (radius, spec.bore_depth - radius / math.tan(LEAN)),
                (0, spec.bore_depth),
                align=None,
            )
        revolve(axis=Axis.Z)

    assert bore.part is not None
    return bore.part


def gun(spec: GunSpec) -> Part:
    """The cannon, standing on its muzzle as it prints."""
    with BuildPart() as turned:
        with BuildSketch(Plane.XZ):
            insert(profile(spec))
        revolve(axis=Axis.Z)
        insert(_bore(spec), mode=Mode.SUBTRACT)
        with Locations((0, 0, spec.trunnion_at)):
            insert(diamond_hole(spec.trunnion, 2 * spec.breech * spec.calibre), mode=Mode.SUBTRACT)

    assert turned.part is not None
    return turned.part


def model() -> Part:
    return gun(GunSpec())


if __name__ == "__main__":
    show_object(model(), name="gun")
