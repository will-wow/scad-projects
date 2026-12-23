from __future__ import annotations

import math

import pytest
from build123d import Align, Box, Cone, Pos

from viewer.testing import steepest_overhang

ON_BED = (Align.CENTER, Align.CENTER, Align.MIN)


def test_a_face_on_the_bed_does_not_overhang():
    assert steepest_overhang(Box(10, 10, 10, align=ON_BED)) == pytest.approx(0)


def test_a_flat_face_off_the_bed_overhangs_fully():
    assert steepest_overhang(Pos(0, 0, 5) * Box(10, 10, 10, align=ON_BED)) == pytest.approx(1)


def test_a_flare_reads_as_the_sine_of_its_lean():
    flare = Cone(5, 15, 10, align=ON_BED)
    assert steepest_overhang(flare) == pytest.approx(math.sin(math.radians(45)))
