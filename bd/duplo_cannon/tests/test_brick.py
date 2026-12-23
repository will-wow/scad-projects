from __future__ import annotations

import math

import pytest
from build123d import Align, Box, BuildPart, Cylinder, Locations
from measure import floating_islands, gap
from viewer.export import write_3mf
from viewer.testing import steepest_overhang

from brick import BrickSpec, brick

LIMIT = math.sin(math.radians(45)) + 1e-6
ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)
STUD_HEIGHT = 4.5


@pytest.fixture(scope="module")
def block():
    return brick(BrickSpec())


def test_the_block_is_one_valid_solid_of_the_planned_size(block):
    assert block.is_valid
    assert len(block.solids()) == 1
    box = block.bounding_box()
    assert pytest.approx((15.8, 15.8, 19.2)) == (box.size.X, box.size.Y, box.size.Z)
    assert pytest.approx(0) == box.min.Z


def test_the_socket_is_12_6_between_walls(block):
    for z in (0.5, 3.0, 5.4):
        assert gap(block, (3, 0, z), (0, 1, 0)) == pytest.approx(12.6)
        assert gap(block, (0, 3, z), (1, 0, 0)) == pytest.approx(12.6)


def test_the_ribs_are_1_2_wide(block):
    """Between the tip and the wall, the space beside a rib starts 0.6 off centre."""
    for x, y in ((5.5, 3), (-5.5, 3), (5.5, -3), (-5.5, -3)):
        assert gap(block, (x, y, 3), (0, 1, 0)) == pytest.approx(6.3 - 0.6)
        assert gap(block, (y, x, 3), (1, 0, 0)) == pytest.approx(6.3 - 0.6)


def test_the_vault_leans_45_degrees_to_a_point(block):
    for rise in (0.5, 3.0, 6.0):
        room = 12.6 - 2 * rise
        across = gap(block, (0.0, room / 4, 5.5 + rise), (1, 0, 0))
        assert across == pytest.approx(min(room, 9.4) if room / 4 < 0.6 else room)
    assert not block.is_inside((0, 0, 11.7))
    assert block.is_inside((0, 0, 11.9))


def test_the_bottom_edges_are_relieved(block):
    assert gap(block, (3, 0, 0.1), (0, 1, 0)) == pytest.approx(12.6 + 2 * 0.2)
    assert gap(block, (0, 0, 0.1), (1, 0, 0)) == pytest.approx(9.4 + 2 * 0.5)
    outer = (block & Box(20, 20, 0.1, align=ON_BED)).bounding_box().size
    assert pytest.approx(15.8 - 2 * 0.2) == outer.X


def test_a_stud_has_room_and_a_wider_one_is_gripped(block):
    """In CAD only: the nominal 9.4 stud just touches the ribs."""
    assert (block & Cylinder(4.699, STUD_HEIGHT, align=ON_BED)).volume < 1e-9
    gripped = block & Cylinder(4.75, STUD_HEIGHT, align=ON_BED)
    assert len(gripped.solids()) == 4


def test_it_prints_without_supports(block):
    assert steepest_overhang(block) <= LIMIT
    assert floating_islands(block) == []


@pytest.mark.parametrize(("x", "islands"), [(3, []), (6, [5.0])])
def test_floating_islands_finds_what_starts_in_mid_air(x, islands):
    with BuildPart() as thing:
        Box(2, 10, 10, align=ON_BED)
        with Locations((x, 0, 4.9)):
            Box(4, 2, 2, align=ON_BED)
    assert thing.part is not None
    assert floating_islands(thing.part) == pytest.approx(islands)


def test_it_exports_as_a_manifold_3mf(block, tmp_path):
    points, faces = write_3mf(block, tmp_path / "brick.3mf")
    assert points > 8 and faces > 12
