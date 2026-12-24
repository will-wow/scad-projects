"""Measurements taken from a finished solid."""

from __future__ import annotations

from build123d import Compound, Edge, Face, Part, Plane, Vector, section
from viewer.testing import steepest_overhang

FAR = 100.0

Triple = tuple[float, float, float]


def reach(part: Part, start: Triple, along: Triple) -> float:
    """How far `start` is from the solid, looking `along` a direction."""
    origin, way = Vector(*start), Vector(*along).normalized()
    assert not part.is_inside(origin)
    hits = (Edge.make_line(origin, origin + way * FAR) & part).vertices()
    return min((Vector(*hit) - origin).dot(way) for hit in hits)


def gap(part: Part, centre: Triple, along: Triple) -> float:
    """The width of the empty space around `centre`, measured `along` a direction."""
    x, y, z = along
    return reach(part, centre, along) + reach(part, centre, (-x, -y, -z))


def bridges(part: Part) -> list[Face]:
    """The flat undersides that are off the bed."""
    return [f for f in part.faces() if f.normal_at().Z < -0.999 and f.center().Z > 1e-6]


def steepest_besides_bridges(part: Part) -> float:
    """`steepest_overhang` of every face that is not a bridge."""
    flat = bridges(part)
    return steepest_overhang(Compound([f for f in part.faces() if f not in flat]))


def floating_islands(part: Part, layer: float = 0.4) -> list[float]:
    """Heights at which a layer has a region with nothing under it."""
    found = []
    z = layer / 2
    below = section(part, section_by=Plane.XY.offset(z)).faces()
    while (z := z + layer) < part.bounding_box().max.Z:
        here = section(part, section_by=Plane.XY.offset(z)).faces()
        for region in here:
            dropped = region.translate((0, 0, -layer))
            if not any(dropped.distance_to(face) < 1e-6 for face in below):
                found.append(z)
        below = here
    return found
