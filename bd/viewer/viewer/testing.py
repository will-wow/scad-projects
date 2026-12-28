"""Measurements for a project's own tests."""

from __future__ import annotations

import numpy as np
from build123d import Compound, Part


def steepest_overhang(part: Part | Compound) -> float:
    """How far the worst downward-facing surface leans, as a sine.

    Compare against sin(max_overhang). Measured on the exact surfaces rather
    than a mesh, because a tessellated cone's flat facets lean a little steeper
    than the cone does and would fail a chamfer drawn at exactly the limit. The
    samples stay off the edges of each face's parameter range, where a sphere's
    pole has no well-defined normal, and faces on the bed are skipped: the bed
    cannot overhang.
    """
    samples = np.linspace(0.02, 0.98, 25)
    return max(
        -face.normal_at(u, v).Z
        for face in part.faces()
        for u in samples
        for v in samples
        if face.position_at(u, v).Z > 1e-6
    )
