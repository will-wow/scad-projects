from __future__ import annotations

import math
from dataclasses import replace

import pytest
from build123d import Align, Box, Pos
from measure import bridges, floating_islands, reach, steepest_besides_bridges
from viewer.export import write_3mf

import fit_test
from brick import brick

LIMIT = math.sin(math.radians(45)) + 1e-6
ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)

# Opening and tube, by number of notches from one.
SIZES = ((9.3, 13.1), (9.3, 12.9), (9.4, 13.1), (9.4, 12.9))


@pytest.fixture(scope="module")
def bed():
    return fit_test.model()


@pytest.fixture(scope="module")
def pieces(bed):
    """The four blocks in order of their notches, each moved back to the origin."""
    centred = []
    for solid in bed.solids():
        middle = solid.bounding_box().center()
        centred.append(Pos(-middle.X, -middle.Y, 0) * solid)
    return sorted(centred, key=notches)


def notches(piece) -> int:
    """How many slots a line along the front top edge crosses."""
    line = Pos(0, -15, 10) * Box(31, 0.01, 0.01)
    return len((line - piece).solids())


def test_the_pieces_carry_one_to_four_notches(pieces):
    assert [notches(p) for p in pieces] == [1, 2, 3, 4]


def test_the_notches_match_the_sizes(pieces):
    for piece, (opening, tube) in zip(pieces, SIZES, strict=True):
        for x in (-8, 8):
            for y in (-8, 8):
                for z in (0.7, 4.5):
                    stud = (x, y, z)
                    assert reach(piece, stud, (x, 0, 0)) == pytest.approx(opening / 2)
                    assert reach(piece, stud, (0, y, 0)) == pytest.approx(opening / 2)
                    to_tube = reach(piece, stud, (-x, -y, 0))
                    assert to_tube == pytest.approx(math.hypot(8, 8) - tube / 2)


def test_a_piece_is_the_real_block_below_its_notches(pieces):
    slab = Box(40, 40, 9.5, align=ON_BED)
    for piece, spec in zip(pieces, fit_test.SPECS, strict=True):
        real = brick(replace(spec, height=19.2)) & slab
        test = piece & slab
        assert test.volume == pytest.approx(real.volume)
        assert (test & real).volume == pytest.approx(real.volume)


def test_the_pieces_are_separate_and_fit_the_bed(bed):
    assert len(bed.solids()) == 4
    size = bed.bounding_box().size
    assert pytest.approx((69.8, 69.8, 10.5)) == (size.X, size.Y, size.Z)


def test_only_the_short_bridges_are_flat(pieces):
    for piece in pieces:
        assert pytest.approx(0) == piece.bounding_box().min.Z
        flat = bridges(piece)
        assert len(flat) == 5
        assert [f.center().Z for f in flat] == pytest.approx([7.5] * 5)
        assert all(max(f.bounding_box().size.X, f.bounding_box().size.Y) < 9.71 for f in flat)
        assert steepest_besides_bridges(piece) <= LIMIT


@pytest.mark.parametrize("index", range(4))
def test_nothing_starts_in_mid_air(pieces, index):
    assert floating_islands(pieces[index]) == []


def test_the_print_exports_as_a_manifold_3mf(bed, tmp_path):
    lib3mf = pytest.importorskip("lib3mf")
    path = tmp_path / "fit.3mf"
    write_3mf(bed, path)

    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(path))
    meshes = model.GetMeshObjects()
    assert meshes.MoveNext()
    assert meshes.GetCurrentMeshObject().IsManifoldAndOriented()
