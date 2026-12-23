"""Test pieces that settle the fit on a stud and the fit of the trunnion bar.

just watch fit_test.py
"""

from __future__ import annotations

from dataclasses import replace

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    GridLocations,
    Locations,
    Mode,
    Part,
    Pos,
    Rot,
    chamfer,
    insert,
)
from ocp_vscode import show_object

from brick import BrickSpec, brick

# In order of the number of notches, from one.
OPENINGS = (9.2, 9.3, 9.4, 9.5, 9.6)
HOLES = (3.10, 3.15, 3.20)

SOCKET_HEIGHT = 14.0  # clears the vault and leaves room for the notches
SOCKET_PITCH = 21.0

BAR = 3.0
BAR_LENGTH = 15.6
BAR_RELIEF = 0.25

HOLE_PITCH = 9.0
HOLE_AXIS = 4.0
BLOCK_WIDTH = 27.0
BLOCK_DEPTH = 10.6  # the gap between the cannon's cheeks
BLOCK_HEIGHT = 9.0

NOTCH_WIDTH = 1.2
NOTCH_PITCH = 2.4
NOTCH_DEPTH = 1.0


def _notches(count: int, length: float) -> Part:
    """`count` slots along y, to cut down from z = 0."""
    with BuildPart() as slots:
        with GridLocations(NOTCH_PITCH, 0, count, 1):
            Box(NOTCH_WIDTH, length, 2 * NOTCH_DEPTH)

    assert slots.part is not None
    return slots.part


def socket(opening: float, notches: int) -> Part:
    """One 1x1 piece, notched along its front top edge."""
    spec = replace(BrickSpec(), opening=opening, height=SOCKET_HEIGHT)
    with BuildPart() as piece:
        insert(brick(spec))
        with Locations((0, -spec.side / 2, spec.height)):
            insert(_notches(notches, length=6.0), mode=Mode.SUBTRACT)

    assert piece.part is not None
    return piece.part


def sockets() -> Part:
    """The five sockets in a row, tightest at -x."""
    middle = (len(OPENINGS) - 1) / 2
    with BuildPart() as row:
        for i, opening in enumerate(OPENINGS):
            with Locations(((i - middle) * SOCKET_PITCH, 0, 0)):
                insert(socket(opening, notches=i + 1))

    assert row.part is not None
    return row.part


def bar() -> Part:
    """The trunnion bar, lying on a face along x."""
    with BuildPart() as piece:
        Box(BAR_LENGTH, BAR, BAR, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(piece.edges().filter_by(Axis.X), BAR_RELIEF)

    assert piece.part is not None
    return piece.part


def hole_block() -> Part:
    """The block of diamond holes, each under its own notches, tightest at -x."""
    middle = (len(HOLES) - 1) / 2
    with BuildPart() as block:
        Box(
            BLOCK_WIDTH,
            BLOCK_DEPTH,
            BLOCK_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        for i, across in enumerate(HOLES):
            x = (i - middle) * HOLE_PITCH
            with Locations(Pos(x, 0, HOLE_AXIS) * Rot(0, 45, 0)):
                Box(across, 2 * BLOCK_DEPTH, across, mode=Mode.SUBTRACT)
            with Locations((x, 0, BLOCK_HEIGHT)):
                insert(_notches(i + 1, length=2 * BLOCK_DEPTH), mode=Mode.SUBTRACT)

    assert block.part is not None
    return block.part


def bar_fit() -> Part:
    """The block and the bar, laid out to print together."""
    with BuildPart() as pair:
        insert(hole_block())
        with Locations((0, -(BLOCK_DEPTH / 2 + 6), 0)):
            insert(bar())

    assert pair.part is not None
    return pair.part


def model() -> Part:
    """Everything on one bed."""
    with BuildPart() as bed:
        insert(sockets())
        with Locations((0, -20, 0)):
            insert(bar_fit())

    assert bed.part is not None
    return bed.part


def underside() -> Part:
    """Everything turned over, to look into the sockets."""
    return Rot(180, 0, 0) * model()


if __name__ == "__main__":
    show_object(model(), name="fit test")
