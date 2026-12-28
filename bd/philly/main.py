"""Render the Philadelphia's hull into the OCP CAD Viewer.

    just viewer     # once, in another terminal
    just watch      # then edit and save; the viewer repaints
    just preview    # or, with no browser around, render to preview/

Adjust HULL below and save to see it change.
"""

from dataclasses import replace

from build123d import Part, Pos
from ocp_vscode import show_object
from viewer.preview import preview_mode

import awning as awnings
import details as joinery
import guns as ordnance
import lines as hull_lines
import rig as rigging
import stand as stands
from cannon.cannon import NINE_POUNDER
from cannon.carriage import CarriageSpec, carriage
from hull import Bench, Bottom, Bulge, Deck, HullSpec, Knee, Seams, Well, build

HULL = HullSpec(
    length=300.0,  # printed length, mm (source data is the real 16.4m boat)
    planking=2.0,  # planking thickness, mm
    # Sections in the loft. Only smoothness depends on this -- the hull's
    # dimensions and its solid bow and stern plugs are solved from the geometry
    # -- so a preview can afford far fewer and still show the real shape.
    stations=12 if preview_mode() else 48,
    # The real boat is decked in three stretches -- forecastle, a middle
    # platform, and the quarterdeck aft -- each at its own height, with the
    # bilge open between them. All measured off the Smithsonian scan (see
    # designs/measure_scan.py): lengths as fractions from the bow, heights as
    # fractions of the hull's depth. The scan puts the decks 850, 612 and 537mm
    # above the keel, stepping down from bow to stern. The last number is each
    # deck's plank width in millimetres, from the seams in the scan: about 430,
    # 440 and 320mm full size. The forecastle's aft corners run on along the
    # sides as notched square tabs; see FORECASTLE_TABS below.
    decks=(
        Deck(0.0, 0.31, 0.48, plank=7.8),
        Deck(0.39, 0.655, 0.34, plank=8.0),
        Deck(0.71, 1.0, 0.30, plank=5.9),
    ),
    seams=Seams(),
    # The seams between the bottom's own strakes, cut on the outside. Read off
    # the scan's underside, which is the one surface it measures badly -- the
    # boat sits in a cradle and the bottom is the most eroded part of her -- so
    # the seams are found as the lines the scan never meshed rather than as
    # grooves in the surface, and only believed because they come out symmetric
    # about the centreline: four pair across it, at 200, 570, 875 and 1430mm
    # out, and a fifth at 1135 shows on one side only, filling a gap of two
    # strakes between the last two. That is a strake of 308mm average, 5.6mm
    # printed, with a wider one down the middle where a keel would be -- 400mm,
    # so the first seam stands 3.7mm out.
    bottom=Bottom(plank=5.6, clear=3.7),
    # How far the sides bow out between chine and rail, as a fraction of the
    # side's slant height. The lines plan gives straight panels; the scan's
    # topsides swell. Dial this by eye against the scan -- 0 is the old shape.
    bulge=Bulge(amount=0.06, peak=0.45),
    # The middle platform's knees, off the scan. A pair stands at each end of
    # the platform on its cross-beam, which come with it; these are the ones
    # between. Each gun's own side has none where it runs out, so the knees
    # there stand alone on the far side.
    knees=(
        Knee(0.430, -1),
        Knee(0.437, 1),
        Knee(0.481, 1),
        Knee(0.544, -1),
        Knee(0.544, 1),
        Knee(0.591, -1),
    ),
    # Along both sides of the quarterdeck, from its forward edge; the scan has
    # them running to 0.868.
    benches=(Bench(0.71, 0.868),),
    keelson=True,
)


RIG = rigging.Rig()


def _forecastle_tabs(spec: HullSpec, rig: rigging.Rig) -> HullSpec:
    """The forecastle's corner tabs, half-way from its edge to the mast's thwart."""
    forecastle = spec.decks[0]
    seat = rigging.step(spec, hull_lines.load(), rig)
    thwart = seat.station - seat.thwart_siding / 2.0
    tab = 0.5 * (thwart - forecastle.end * spec.length)
    return replace(spec, decks=(replace(forecastle, tab=tab), *spec.decks[1:]))


def _well_planking(spec: HullSpec, rig: rigging.Rig) -> HullSpec:
    """Plank the wells' ceilings, the innermost seam clear of what stands on them.

    8.0mm to match the middle platform, which lies between the two wells. The
    keelson runs down every well and the mast's tube stands in the forward one,
    so the first seam is set outboard of whichever is wider.
    """
    assert spec.seams is not None
    seat = rigging.step(spec, hull_lines.load(), rig)
    keep = spec.seams.width / 2.0 + spec.seams.clearance
    clear = max(joinery.KEELSON_WIDTH / 2.0, seat.tube_radius) + keep
    return replace(spec, wells=Well(plank=8.0, clear=clear))


HULL = _well_planking(_forecastle_tabs(HULL, RIG), RIG)

AWNING = awnings.Awning()

# The 12-pounder in the bow: the scan puts its axis 13.9mm above the forecastle
# at 4.1 degrees, which is CarriageSpec's default. Its station is where the
# trunnions fall when the muzzle is where the scan has it, just past the stem --
# so it moved aft when the barrel was measured and came out longer.
BOW_STATION = 0.0895
# Its slide runs aft to this far short of the forecastle's aft edge.
BOW_SLIDE_SHORT = 1.5
_carriage = CarriageSpec()
BOW_CHASER = replace(
    _carriage,
    slide=replace(
        _carriage.slide,
        travel=(HULL.decks[0].end - BOW_STATION) * HULL.length
        - BOW_SLIDE_SHORT
        - _carriage.aft
        - _carriage.slide.chock,
    ),
)

# The 9-pounders. The scan measured the starboard gun's axis 15.6mm above the
# platform where it crosses the rail, at 4.0 degrees; run out, that is 14.64 at
# the trunnions. The port gun was scanned run in, so it takes the same carriage.
BROADSIDE = CarriageSpec(gun=NINE_POUNDER, axis_height=14.64, elevation=4.0)

GUNS = (
    ordnance.Gun(station=BOW_STATION, side=0, carriage=BOW_CHASER),
    ordnance.Gun(station=0.483, side=-1, carriage=BROADSIDE),
    ordnance.Gun(station=0.606, side=1, carriage=BROADSIDE),
)

# Centred under the whole rigged boat's centre of mass, measured from the
# assembly's solids: 0.456 of her length from the bow, a little aft of her
# greatest breadth.
STAND = stands.Stand(station=0.456)


def fitted(lines: hull_lines.HullLines) -> Part:
    """The hull with its joinery, the mast's step, the awning's sockets and the guns' slides.

    Every fitting runs after `build`, which is not optional: the cavity
    subtraction would carve away anything added before it. The joinery goes
    first, since the awning's aft sockets are bored into the benches.
    """
    hull = joinery.fit_details(build(HULL, lines), HULL, lines)
    hull = rigging.fit_mast(hull, HULL, lines, RIG)
    hull = awnings.fit_awning(hull, HULL, lines, AWNING, RIG)
    return ordnance.fit_guns(hull, HULL, lines, GUNS)


def model() -> Part:
    return fitted(hull_lines.load())


def mast() -> Part:
    """The mast, lying down ready to print."""
    return rigging.mast(HULL, hull_lines.load(), RIG)


def sails() -> Part:
    """Both sails, flat on the bed."""
    return rigging.sails(HULL, hull_lines.load(), RIG)


def awning() -> Part:
    """The awning frame, roof down ready to print."""
    return awnings.awning_part(HULL, hull_lines.load(), AWNING, RIG)


def canvas() -> Part:
    """The awning's canvas, flat on the bed like the sails."""
    return awnings.canvas(HULL, hull_lines.load(), AWNING, RIG)


def stand() -> Part:
    """The stand, on end ready to print."""
    return stands.printed(HULL, hull_lines.load(), STAND)


def broadside_carriage() -> Part:
    """The 9-pounders' carriage; print two. The bow gun's is `cannon.carriage:model`."""
    return carriage(BROADSIDE)


def main() -> None:
    hull = model()
    box = hull.bounding_box().size
    print(
        f"hull {box.X:.0f} x {box.Y:.1f} x {box.Z:.1f} mm, "
        f"{hull.volume / 1000:.1f} cm^3 of material"
    )
    show_object(hull, name="hull")
    # Alongside, not in place: these print as separate parts, and the mast is
    # two thirds as long as the boat, so it would swamp the view standing up.
    beside = hull.bounding_box().max.Y + 20.0
    show_object(Pos(0.0, beside, 0.0) * mast(), name="mast")
    show_object(Pos(0.0, beside + 60.0, 0.0) * sails(), name="sails")
    show_object(Pos(0.0, beside + 140.0, 0.0) * awning(), name="awning")
    show_object(Pos(0.0, beside + 230.0, 0.0) * canvas(), name="canvas")


if __name__ == "__main__":
    main()
