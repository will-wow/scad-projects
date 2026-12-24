"""The three real parts, each as it prints."""

from __future__ import annotations

import math

import pytest
from build123d import Align, Box, Part
from measure import bridges, floating_islands, gap, reach, steepest_besides_bridges
from viewer.export import write_3mf
from viewer.testing import steepest_overhang

import base
import gun
import trunnion
from brick import brick

LIMIT = math.sin(math.radians(45)) + 1e-6
ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)
PARTS = {"base": base.model, "gun": gun.model, "bar": trunnion.model}


@pytest.fixture(scope="module")
def parts() -> dict[str, Part]:
    return {name: model() for name, model in PARTS.items()}


@pytest.mark.parametrize(
    ("name", "size"),
    [("base", (31.8, 31.8, 26.2)), ("gun", (15.83, 15.83, 40.77)), ("bar", (22, 3, 3))],
)
def test_each_is_one_valid_solid_of_its_size_on_the_bed(parts, name, size):
    part = parts[name]
    assert part.is_valid
    assert len(part.solids()) == 1
    box = part.bounding_box()
    assert pytest.approx(size, abs=0.01) == (box.size.X, box.size.Y, box.size.Z)
    assert pytest.approx(0, abs=1e-6) == box.min.Z


@pytest.mark.parametrize("name", PARTS)
def test_each_exports_as_a_manifold_3mf(parts, name, tmp_path):
    lib3mf = pytest.importorskip("lib3mf")
    path = tmp_path / f"{name}.3mf"
    write_3mf(parts[name], path)

    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(path))
    meshes = model.GetMeshObjects()
    assert meshes.MoveNext()
    assert meshes.GetCurrentMeshObject().IsManifoldAndOriented()


def test_the_socket_is_the_one_from_brick(parts):
    slab = Box(40, 40, 11, align=ON_BED)
    ours, tested = parts["base"] & slab, brick(base.SOCKET) & slab
    assert ours.volume == pytest.approx(tested.volume)
    assert (ours & tested).volume == pytest.approx(tested.volume)


def test_the_socket_has_the_chosen_opening_and_tube(parts):
    for x in (-8, 8):
        for y in (-8, 8):
            stud = (x, y, 2.5)
            assert reach(parts["base"], stud, (x, 0, 0)) == pytest.approx(base.SOCKET.opening / 2)
            assert reach(parts["base"], stud, (0, y, 0)) == pytest.approx(base.SOCKET.opening / 2)
            to_tube = reach(parts["base"], stud, (-x, -y, 0))
            assert to_tube == pytest.approx(math.hypot(8, 8) - base.SOCKET.tube / 2)


def test_only_the_sockets_five_bridges_lean_past_45_degrees(parts):
    flat = bridges(parts["base"])
    assert [f.center().Z for f in flat] == pytest.approx([7.5] * 5)
    assert all(max(f.bounding_box().size.X, f.bounding_box().size.Y) < 9.71 for f in flat)
    assert steepest_besides_bridges(parts["base"]) <= LIMIT
    assert steepest_overhang(parts["gun"]) <= LIMIT
    assert steepest_overhang(parts["bar"]) <= LIMIT


@pytest.mark.parametrize("name", PARTS)
def test_nothing_starts_in_mid_air(parts, name):
    assert floating_islands(parts[name]) == []


def test_the_cradle_leaves_5_of_solid_block_under_it(parts):
    floor = [20 - reach(parts["base"], (x / 2, 0, 20), (0, 0, -1)) for x in range(-16, 31)]
    assert min(floor) - base.SOCKET.roof == pytest.approx(5.0, abs=0.1)
    assert max(floor) < 19


def test_the_cheeks_are_3_6_thick_and_14_8_apart(parts):
    for x in (5, 11):
        assert gap(parts["base"], (x, 0, 22), (0, 1, 0)) == pytest.approx(14.8)
        for side in (-1, 1):
            assert reach(parts["base"], (x, 15 * side, 22), (0, -side, 0)) == pytest.approx(4)


def test_the_bore_is_6_2_wide_and_13_6_deep(parts):
    assert gap(parts["gun"], (0, 0, 5), (1, 0, 0)) == pytest.approx(6.2)
    assert reach(parts["gun"], (0, 0, 1), (0, 0, 1)) == pytest.approx(12.6)


def test_the_muzzle_is_12_7_across(parts):
    muzzle = parts["gun"] & Box(20, 20, 1, align=ON_BED)
    assert pytest.approx(12.71) == muzzle.bounding_box().size.X
