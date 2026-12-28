from __future__ import annotations

import math
from itertools import combinations

import pytest
from build123d import Axis, Plane, Pos, Vector, extrude, section
from measure import gap

import assembly
import base

AXIS = (8.0, 20.7)  # x and z of the bar
FLATS = ((1, 0, 1), (1, 0, -1))
LIFTS = (0.1, 0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 11, 15)


@pytest.fixture(scope="module")
def whole():
    return assembly.model()


@pytest.fixture(scope="module")
def parts(whole):
    return {part.label: part for part in whole.children}


def overlap(a, b) -> float:
    return sum(solid.volume for solid in (a & b).solids()) if a & b else 0.0


def test_it_is_at_most_28_8_tall(whole):
    box = whole.bounding_box()
    assert pytest.approx(0, abs=1e-6) == box.min.Z
    assert 28 < box.max.Z <= 28.8


def test_the_muzzle_is_16_beyond_the_front_of_the_block(whole, parts):
    front = parts["base"].bounding_box().max.X
    assert front == pytest.approx(15.9)
    assert whole.bounding_box().max.X - front == pytest.approx(16.0)


def test_no_parts_overlap(parts):
    for a, b in combinations(parts.values(), 2):
        assert overlap(a, b) == pytest.approx(0, abs=1e-6)


@pytest.mark.parametrize("name", ["cannon", "bar"])
def test_an_overlap_would_be_found(parts, name):
    assert overlap(parts["base"], Pos(0, 0, -0.5) * parts[name]) > 0.1


@pytest.mark.parametrize("lift", LIFTS)
def test_the_cannon_lowers_in_without_touching(parts, lift):
    assert parts["base"].distance_to(Pos(0, 0, lift) * parts["cannon"]) > 0.2


def test_the_seated_cannon_has_its_clearance(parts):
    assert parts["base"].distance_to(parts["cannon"]) == pytest.approx(0.25, abs=0.01)


def test_a_cannon_that_is_off_centre_would_touch(parts):
    assert parts["base"].distance_to(Pos(0, 0.6, 1) * parts["cannon"]) < 1e-6


def _path(bar, shift: float = 0):
    """All the room the bar takes up as it slides in from the side."""
    middle = section(bar, section_by=Plane.XZ).faces()[0]
    return Pos(0, -11, shift) * extrude(middle, amount=60, dir=(0, 1, 0))


def test_the_bar_slides_in_from_the_side(parts):
    path = _path(parts["bar"])
    assert path.bounding_box().max.Y > parts["base"].bounding_box().max.Y + 22
    assert overlap(path, parts["base"]) == pytest.approx(0, abs=1e-6)
    assert overlap(path, parts["cannon"]) == pytest.approx(0, abs=1e-6)


def test_a_bar_that_is_too_low_would_not_slide_in(parts):
    assert overlap(_path(parts["bar"], shift=-0.3), parts["base"]) > 0.1


def test_the_holes_are_3_2_across_and_the_bar_3(parts):
    x, z = AXIS
    for along in FLATS:
        for y in (-9.2, 9.2):
            assert gap(parts["base"], (x, y, z), along) == pytest.approx(3.2)
        for y in (-5, 0, 5):
            assert gap(parts["cannon"], (x, y, z), along) == pytest.approx(3.2)
    faces = parts["bar"].faces().sort_by(lambda f: f.area)[-4:]
    for face in faces:
        assert (face.center() - Vector(x, 0, z)).length == pytest.approx(1.5)


def test_the_bar_has_a_tenth_on_every_side(parts):
    for name in ("base", "cannon"):
        assert parts[name].distance_to(parts["bar"]) == pytest.approx(0.1, abs=1e-3)


def test_the_bar_ends_flush_with_the_cheeks(parts):
    bar = parts["bar"].bounding_box()
    assert pytest.approx((-11, 11)) == (bar.min.Y, bar.max.Y)
    cheeks = parts["base"].faces().filter_by(Axis.Y)
    outer = [f.center().Y for f in cheeks if base.SOCKET.height < f.center().Z]
    assert max(outer) == pytest.approx(11)
    assert min(outer) == pytest.approx(-11)


def test_the_bar_stands_on_a_corner(parts):
    size = parts["bar"].bounding_box().size
    assert pytest.approx(3 * math.sqrt(2) - 0.25 * math.sqrt(2), abs=0.01) == size.Z
