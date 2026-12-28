"""What goes to the slicer.

A mesh that a slicer offers to "repair" is a mesh nobody should have shipped,
so the export asserts its own output is manifold; these check that the boat's
parts pass it.
"""

from __future__ import annotations

from importlib import import_module

import pytest
from viewer.export import write_3mf


@pytest.mark.parametrize("part", ["cannon", "carriage", "trunnion", "slide"])
def test_every_printed_part_of_a_gun_exports_as_a_manifold_3mf(part, tmp_path):
    """The trunnion hole, cut before the gun was scaled down, used to tessellate
    into a mesh no slicer would take: the sliver where its apex pierces the barrel
    came out below the size OCCT meshes cleanly."""
    pytest.importorskip("lib3mf")
    gun = import_module(f"cannon.{part}")
    # write_3mf refuses a mesh that is not manifold, so reaching here is the
    # test; the trunnion pin is the smallest of them, a chamfered cylinder.
    points, faces = write_3mf(gun.model(), tmp_path / f"{part}.3mf")
    assert points >= 8 and faces >= 12


def test_the_hull_exports_as_a_manifold_3mf(decked_hull, tmp_path):
    lib3mf = pytest.importorskip("lib3mf")
    path = tmp_path / "hull.3mf"
    points, faces = write_3mf(decked_hull, path)
    assert points > 100 and faces > 100

    model = lib3mf.get_wrapper().CreateModel()
    model.QueryReader("3mf").ReadFromFile(str(path))
    meshes = model.GetMeshObjects()
    assert meshes.MoveNext()
    assert meshes.GetCurrentMeshObject().IsManifoldAndOriented()
