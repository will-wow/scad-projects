from __future__ import annotations

import math

import pytest
from build123d import Align, Box, Pos, Rot
from measure import floating_islands, gap
from viewer.export import write_3mf
from viewer.testing import steepest_overhang

import fit_test
from brick import BrickSpec, brick

LIMIT = math.sin(math.radians(45)) + 1e-6
ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)


@pytest.fixture(scope="module")
def pieces():
    """The five sockets, left to right, each moved back to the origin."""
    solids = sorted(fit_test.sockets().solids(), key=lambda s: s.center().X)
    return [Pos(-s.bounding_box().center().X, 0, 0) * s for s in solids]


@pytest.fixture(scope="module")
def block():
    return fit_test.hole_block()


@pytest.fixture(scope="module")
def bar():
    return fit_test.bar()


def slots(solid, y: float, z: float, low: float = -20, high: float = 20) -> int:
    """How many notches a line along x crosses between `low` and `high`."""
    probe = Pos((low + high) / 2, y, z) * Box(high - low, 0.01, 0.01)
    box = solid.bounding_box()
    inside = Pos(box.center().X, y, z) * Box(box.size.X, 0.01, 0.01)
    return len(((probe & inside) - solid).solids())


def test_the_rib_openings_step_from_9_2_to_9_6(pieces):
    assert len(pieces) == 5
    for piece, opening in zip(pieces, (9.2, 9.3, 9.4, 9.5, 9.6), strict=True):
        for z in (0.7, 2.5, 4.5, 5.4):
            assert gap(piece, (0, 0, z), (1, 0, 0)) == pytest.approx(opening)
            assert gap(piece, (0, 0, z), (0, 1, 0)) == pytest.approx(opening)


def test_the_sockets_carry_one_to_five_notches(pieces):
    assert [slots(p, -7.5, 13.5) for p in pieces] == [1, 2, 3, 4, 5]


def test_the_sockets_are_separate(pieces):
    row = fit_test.sockets()
    boxes = sorted((s.bounding_box() for s in row.solids()), key=lambda b: b.min.X)
    for left, right in zip(boxes, boxes[1:], strict=False):
        assert right.min.X - left.max.X >= 5


def test_a_socket_is_the_real_base_up_past_the_vault(pieces):
    """Same walls, ribs and vault, so it flexes the same way."""
    slab = Box(20, 20, 12.5, align=ON_BED)
    for piece, opening in zip(pieces, (9.2, 9.3, 9.4, 9.5, 9.6), strict=True):
        real = brick(BrickSpec(opening=opening)) & slab
        test = piece & slab
        assert test.volume == pytest.approx(real.volume)
        assert (test & real).volume == pytest.approx(real.volume)


HOLES = ((-9, 3.10), (0, 3.15), (9, 3.20))


@pytest.mark.parametrize(("x", "across"), HOLES)
def test_the_holes_are_diamonds_across_their_flats(block, x, across):
    for y in (-5, 0, 5):
        assert gap(block, (x, y, 4), (1, 0, 1)) == pytest.approx(across)
        assert gap(block, (x, y, 4), (1, 0, -1)) == pytest.approx(across)
        assert gap(block, (x, y, 4), (0, 0, 1)) == pytest.approx(across * math.sqrt(2))


def test_each_hole_is_under_its_own_notches(block):
    assert [slots(block, 0, 8.5, x - 4.5, x + 4.5) for x, _ in HOLES] == [1, 2, 3]


def test_the_bar_is_3mm_square_with_relieved_edges(bar):
    size = bar.bounding_box().size
    assert pytest.approx((15.6, 3, 3)) == (size.X, size.Y, size.Z)
    ends = [f for f in bar.faces() if abs(f.normal_at().X) > 0.99]
    assert [f.area for f in ends] == pytest.approx([9 - 2 * 0.25**2] * 2)


@pytest.mark.parametrize(("x", "across"), HOLES)
def test_the_bar_goes_through_and_stands_out_both_ends(block, bar, x, across):
    centred = Rot(0, 0, 90) * Pos(0, 0, -1.5) * bar
    seated = Pos(x, 0, 4) * Rot(0, 45, 0) * centred
    assert (seated & block).volume < 1e-9
    assert seated.distance_to(block) == pytest.approx((across - 3) / 2)
    bars, blocks = seated.bounding_box(), block.bounding_box()
    assert bars.max.Y - blocks.max.Y >= 2
    assert blocks.min.Y - bars.min.Y >= 2


def test_nothing_needs_supports(pieces, block, bar):
    """A flat underside or a bridge would read as a full overhang."""
    for piece in (*pieces, block, bar):
        assert pytest.approx(0) == piece.bounding_box().min.Z
        assert steepest_overhang(piece) <= LIMIT
        assert floating_islands(piece) == []


@pytest.mark.parametrize("name", ["sockets", "bar_fit"])
def test_the_prints_export_as_manifold_3mfs(name, tmp_path):
    lib3mf = pytest.importorskip("lib3mf")
    path = tmp_path / f"{name}.3mf"
    write_3mf(getattr(fit_test, name)(), path)

    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(path))
    meshes = model.GetMeshObjects()
    assert meshes.MoveNext()
    assert meshes.GetCurrentMeshObject().IsManifoldAndOriented()
