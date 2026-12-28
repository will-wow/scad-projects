"""Short 2x2 blocks that settle the fit on four studs.

just watch fit_test.py
"""

from __future__ import annotations

from build123d import Box, BuildPart, GridLocations, Locations, Mode, Part, Rot, insert
from ocp_vscode import show_object

from brick import BrickSpec, brick

HEIGHT = 10.5  # leaves 2mm of roof under the notches

# In order of the number of notches, from one.
SPECS = tuple(
    BrickSpec(opening=opening, tube=tube, height=HEIGHT)
    for opening in (9.3, 9.4)
    for tube in (13.1, 12.9)
)

SPACING = 38.0

NOTCH_WIDTH = 1.6
NOTCH_PITCH = 4.0
NOTCH_DEPTH = 1.0
NOTCH_LENGTH = 4.0


def piece(spec: BrickSpec, notches: int) -> Part:
    """One block, notched along its front top edge."""
    with BuildPart() as block:
        insert(brick(spec))
        with Locations((0, -spec.side / 2, spec.height)):
            with GridLocations(NOTCH_PITCH, 0, notches, 1):
                Box(NOTCH_WIDTH, 2 * NOTCH_LENGTH, 2 * NOTCH_DEPTH, mode=Mode.SUBTRACT)

    assert block.part is not None
    return block.part


def model() -> Part:
    """The four pieces in a square: one and two notches in front, three and four behind."""
    with BuildPart() as bed:
        for i, spec in enumerate(SPECS):
            row, column = divmod(i, 2)
            with Locations(((column - 0.5) * SPACING, (row - 0.5) * SPACING, 0)):
                insert(piece(spec, notches=i + 1))

    assert bed.part is not None
    return bed.part


def underside() -> Part:
    """The four pieces turned over, to look into the sockets."""
    return Rot(180, 0, 0) * model()


if __name__ == "__main__":
    show_object(model(), name="fit test")
