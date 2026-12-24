"""The base, the cannon and the bar, put together. Nothing here is printed.

just watch assembly.py
"""

from __future__ import annotations

from build123d import Color, Compound, Pos, Rot
from ocp_vscode import show_object

from base import BaseSpec, base, seat
from gun import gun
from trunnion import trunnion

WOOD = Color(0.52, 0.37, 0.24)
IRON = Color(0.35, 0.36, 0.38)
BRASS = Color(0.72, 0.58, 0.28)


def assembly(spec: BaseSpec) -> Compound:
    stand = base(spec)
    stand.label, stand.color = "base", WOOD

    cannon = seat(spec) * gun(spec.gun)
    cannon.label, cannon.color = "cannon", IRON

    bar = spec.gun.trunnion
    on_its_corner = Rot(0, 45, 0) * Rot(0, 0, 90) * Pos(0, 0, -bar.side / 2)
    pin = Pos(spec.bar_x, 0, spec.bar_z) * on_its_corner * trunnion(bar)
    pin.label, pin.color = "bar", BRASS

    return Compound(children=[stand, cannon, pin])


def model() -> Compound:
    return assembly(BaseSpec())


def underside() -> Compound:
    return Rot(180, 0, 0) * model()


if __name__ == "__main__":
    for part in model().children:
        show_object(part, name=part.label)
