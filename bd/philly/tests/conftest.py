"""Shared fixtures.

Building a hull costs about a second, so the expensive ones are session-scoped
and shared: these tests assert about geometry, not about rebuilding it.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import lines as hull_lines  # noqa: E402
from hull import Deck, HullSpec, build  # noqa: E402

# Few sections: these tests are about whether the geometry is right, and the
# cavity ends are solved rather than sampled, so a coarse hull is the same hull.
STATIONS = 12

# The model's own layout: a forecastle, a middle platform and a quarterdeck,
# stepping down from bow to stern, with the bilge open between them.
DECKS = (
    Deck(0.0, 0.31, 0.48),
    Deck(0.39, 0.655, 0.34),
    Deck(0.71, 1.0, 0.30),
)


@pytest.fixture(scope="session")
def lines():
    return hull_lines.load()


@pytest.fixture(scope="session")
def open_hull(lines):
    """Hollow for its whole length, no deck."""
    return build(HullSpec(stations=STATIONS), lines)


@pytest.fixture(scope="session")
def solid_hull(lines):
    """No cavity at all -- the outer loft on its own."""
    return build(HullSpec(stations=STATIONS, planking=0.0), lines)


@pytest.fixture(scope="session")
def decked_hull(lines):
    """Three platforms at three heights, bilge open between them."""
    return build(HullSpec(stations=STATIONS, decks=DECKS), lines)


def _main():
    """main.py, at preview detail.

    Every module that imports main sets PREVIEW first, since main's HULL reads it
    on import; this does too, so the shared hulls below are the same whichever
    test asks for them first.
    """
    os.environ.setdefault("PREVIEW", "1")
    import main

    return main


@pytest.fixture(scope="session")
def built_hull(lines):
    """The model's own hull, built but with nothing fitted to it."""
    main = _main()
    return build(main.HULL, lines)


@pytest.fixture(scope="session")
def fitted_hull(lines):
    """The hull as it prints: joinery, mast step, awning sockets and gun slides.

    The slowest thing the tests build -- about half a minute -- so it is built
    once and shared. Nothing may change it: every module sees this one.
    """
    return _main().fitted(lines)
