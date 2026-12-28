from __future__ import annotations

import math

import pytest
from build123d import Align, Box, BuildPart, Cylinder, GridLocations, Locations, Plane, section
from measure import bridges, floating_islands, gap, reach, steepest_besides_bridges
from viewer.export import write_3mf
from viewer.testing import steepest_overhang

from brick import BrickSpec, brick

LIMIT = math.sin(math.radians(45)) + 1e-6
ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)
STUDS = [(x, y) for x in (-8, 8) for y in (-8, 8)]


@pytest.fixture(scope="module")
def block():
    return brick(BrickSpec())


def studs(diameter: float):
    with BuildPart() as four:
        with GridLocations(16, 16, 2, 2):
            Cylinder(diameter / 2, 4.5, align=ON_BED)
    assert four.part is not None
    return four.part


def test_the_block_is_one_valid_solid_of_the_planned_size(block):
    assert block.is_valid
    assert len(block.solids()) == 1
    box = block.bounding_box()
    assert pytest.approx((31.8, 31.8, 19.2)) == (box.size.X, box.size.Y, box.size.Z)
    assert pytest.approx(0) == box.min.Z


def test_the_walls_are_1_6_thick(block):
    for z in (0.5, 3.0, 5.4):
        for side in (-1, 1):
            assert reach(block, (3 * side, 11, z), (0, 1, 0)) == pytest.approx(14.3 - 11)
            assert reach(block, (3 * side, -11, z), (0, -1, 0)) == pytest.approx(14.3 - 11)
            assert reach(block, (11, 3 * side, z), (1, 0, 0)) == pytest.approx(14.3 - 11)
            assert reach(block, (-11, 3 * side, z), (-1, 0, 0)) == pytest.approx(14.3 - 11)


@pytest.mark.parametrize(("x", "y"), STUDS)
def test_two_ribs_and_the_tube_stand_round_each_stud(block, x, y):
    for z in (0.7, 2.5, 4.5):
        assert reach(block, (x, y, z), (x, 0, 0)) == pytest.approx(9.3 / 2)
        assert reach(block, (x, y, z), (0, y, 0)) == pytest.approx(9.3 / 2)
        to_tube = reach(block, (x, y, z), (-x, -y, 0))
        assert to_tube == pytest.approx(math.hypot(8, 8) - 13.1 / 2)


def test_the_ribs_are_1_2_wide(block):
    for x in (-13.5, 13.5):
        between = gap(block, (x, 0, 2), (0, 1, 0))
        assert between == pytest.approx(16 - 1.2)
        corner = reach(block, (x, 11, 2), (0, -1, 0))
        assert corner == pytest.approx(11 - 8.6)


def test_the_tube_wall_is_1_6_thick(block):
    for z in (0.7, 2.5, 5.4):
        for along in ((1, 0, 0), (0, 1, 0), (1, 1, 0)):
            assert gap(block, (0, 0, z), along) == pytest.approx(13.1 - 2 * 1.6)


def test_every_foot_is_relieved(block):
    z = 0.1
    assert gap(block, (0, 12, z), (1, 0, 0)) == pytest.approx(28.6 + 2 * 0.2)
    assert reach(block, (8, 8, z), (1, 0, 0)) == pytest.approx(9.3 / 2 + 0.5)
    to_tube = reach(block, (8, 8, z), (-1, -1, 0))
    assert to_tube == pytest.approx(math.hypot(8, 8) - 13.1 / 2 + 0.5)
    outer = (block & Box(40, 40, 0.1, align=ON_BED)).bounding_box().size
    assert pytest.approx(31.8 - 2 * 0.2) == outer.X


def test_only_the_eight_ribs_grip_a_nominal_stud(block):
    assert (block & studs(9.299)).volume < 1e-9
    assert len((block & studs(9.4)).solids()) == 8


def test_the_studs_have_headroom(block):
    for x, y in STUDS:
        assert reach(block, (x, y, 1), (0, 0, 1)) == pytest.approx(7.5 - 1)


def test_the_webs_leave_the_foot_of_the_socket_open(block):
    """The tube and the middle of each wall are free up to 3mm."""
    middle = (14.3 + 13.1 / 2) / 2
    for x, y in ((middle, 0), (-middle, 0), (0, middle), (0, -middle)):
        assert gap(block, (x, y, 2.9), (x, y, 0)) == pytest.approx(14.3 - 13.1 / 2)
        assert reach(block, (x, y, 1), (0, 0, 1)) == pytest.approx(6.9 - 1)


def test_it_is_solid_from_7_5_up(block):
    above = section(block, section_by=Plane.XY.offset(7.51))
    assert above.area == pytest.approx(31.8**2)


def test_the_roof_is_five_short_bridges(block):
    """A square over each stud and a disc over the tube, all at one height."""
    flat = bridges(block)
    spans = sorted(max(f.bounding_box().size.X, f.bounding_box().size.Y) for f in flat)
    assert spans == pytest.approx([5.9, 9.7, 9.7, 9.7, 9.7])
    assert [f.center().Z for f in flat] == pytest.approx([7.5] * 5)


def test_each_bridge_is_held_on_every_side(block):
    (layer,) = section(block, section_by=Plane.XY.offset(7.4)).faces()
    spans = sorted(w.bounding_box().size.X for w in layer.inner_wires())
    assert spans == pytest.approx([6.1, 9.9, 9.9, 9.9, 9.9])


def test_nothing_else_needs_supports(block):
    assert steepest_overhang(block) == pytest.approx(1), "the bridges"
    assert steepest_besides_bridges(block) <= LIMIT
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
