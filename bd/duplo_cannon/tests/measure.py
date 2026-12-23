"""Measurements taken from a finished solid."""

from __future__ import annotations

from build123d import Edge, Part, Plane, Vector, section

REACH = 100.0


def gap(part: Part, centre: tuple[float, float, float], along: tuple[float, float, float]) -> float:
    """The width of the empty space around `centre`, measured `along` a direction."""
    middle, way = Vector(*centre), Vector(*along).normalized()
    assert not part.is_inside(middle)
    line = Edge.make_line(middle - way * REACH, middle + way * REACH)
    hits = [(Vector(*v) - middle).dot(way) for v in (line & part).vertices()]
    return min(h for h in hits if h > 0) - max(h for h in hits if h < 0)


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
