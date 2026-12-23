"""The mast, its socket, and the sails.

The socket is cut into a hull that has to stay watertight, and the mast, the
yards and the sails have to fit each other without ever being measured against
each other by hand. So these check the fits numerically rather than trusting
that three separate formulas agree.
"""

from __future__ import annotations

import numpy as np
import pytest
from build123d import Vector
from conftest import DECKS, STATIONS
from viewer.export import write_3mf

import rig as rigging
from hull import Deck, HullSpec, build
from rig import (
    TOLERANCE,
    Rig,
    course_yard,
    fit_mast,
    mast_width,
    sail_sizes,
    stand_off,
    step,
    yards,
)

SPEC = HullSpec(stations=STATIONS, decks=DECKS)
RIG = Rig()


class TestStep:
    def test_the_mast_stands_in_the_forward_well(self, lines):
        """The station comes from the decks, not from a number in the source."""
        seat = step(SPEC, lines)
        well = 0.5 * (DECKS[0].end + DECKS[1].start)
        assert seat.station == pytest.approx(SPEC.length * well, abs=0.5)

    def test_moving_a_deck_moves_the_mast(self, lines):
        """Which is the whole reason the station is derived rather than written."""
        moved = HullSpec(
            stations=STATIONS,
            decks=(Deck(0.0, 0.10, 0.5), DECKS[1], DECKS[2]),
        )
        assert step(moved, lines).station < step(SPEC, lines).station

    def test_the_thwart_sits_one_siding_below_the_rail(self, lines):
        seat = step(SPEC, lines)
        factor = SPEC.length / lines.length
        rail = lines.sheer_height.value(seat.station / factor) * factor
        assert rail - seat.thwart_top == pytest.approx(seat.thwart_siding, abs=1e-6)

    def test_a_hull_with_no_well_is_refused(self, lines):
        """A mast socket in the middle of a platform would be nonsense."""
        decked = HullSpec(stations=STATIONS, decks=(Deck(0.0, 1.0, 0.5),))
        with pytest.raises(ValueError, match="no well"):
            step(decked, lines)


class TestFitting:
    @pytest.fixture(scope="class")
    def fitted(self, lines):
        return fit_mast(build(SPEC, lines), SPEC, lines)

    def test_the_fitted_hull_is_one_watertight_solid(self, fitted):
        assert fitted.is_valid
        assert len(fitted.solids()) == 1

    def test_the_thwart_does_not_break_out_through_the_side(self, fitted, lines):
        """It is deliberately run into the planking, so this is the check that it
        stops there. Measured at the thwart's top, the inside of the hull is at its
        widest over its depth, which leaves the thwart overlapping into the
        planking lower down -- by less than the planking is thick, or it would show."""
        bare = build(SPEC, lines).bounding_box()
        assert pytest.approx(bare.max.Y, abs=1e-6) == fitted.bounding_box().max.Y
        assert pytest.approx(bare.min.Y, abs=1e-6) == fitted.bounding_box().min.Y

    def test_the_thwart_reaches_the_hull_on_both_sides(self, fitted, lines):
        """Probing just inboard of the planking, at the thwart's height, off the tube."""
        seat = step(SPEC, lines)
        z = seat.thwart_top - seat.thwart_siding / 2.0
        for side in (-1.0, 1.0):
            at = Vector(seat.station, side * (seat.thwart_half_length - 0.2), z)
            assert fitted.is_inside(at), "the thwart stops short of the hull"

    def test_the_bore_does_not_pierce_the_bottom(self, fitted, lines):
        """A hole here is a hole in the boat, and the boat is meant to float."""
        seat = step(SPEC, lines)
        below = Vector(seat.station, 0.0, seat.ceiling - seat.wall / 2.0)
        assert fitted.is_inside(below), "the bore went through the hull's bottom"

    def test_the_bore_is_open_from_the_top(self, fitted, lines):
        seat = step(SPEC, lines)
        for height in (seat.top - 1.0, seat.thwart_top, seat.ceiling + 1.0):
            assert not fitted.is_inside(Vector(seat.station, 0.0, height)), (
                f"the bore is blocked at z={height:.1f}"
            )

    def test_the_tube_wall_is_where_it_should_be(self, fitted, lines):
        seat = step(SPEC, lines)
        z = seat.top - 1.0  # above the rail, so only the tube is up here
        inside = Vector(seat.station, seat.bore_radius + seat.wall / 2.0, z)
        outside = Vector(seat.station, seat.tube_radius + 0.5, z)
        assert fitted.is_inside(inside), "the tube has no wall"
        assert not fitted.is_inside(outside), "the tube is fatter than it claims"

    def test_fitting_the_mast_adds_material(self, fitted, lines):
        assert fitted.volume > build(SPEC, lines).volume


class TestMast:
    @pytest.fixture(scope="class")
    def part(self, lines):
        return rigging.mast(SPEC, lines, RIG)

    def test_the_mast_is_one_solid_of_the_right_length(self, part):
        assert part.is_valid
        assert len(part.solids()) == 1
        assert pytest.approx(RIG.mast_length, abs=0.01) == part.bounding_box().size.X

    def test_the_mast_lies_on_a_flat_not_an_edge(self, part, lines):
        """Six flats, so it can print lying down -- but only if one faces the bed.

        A hexagon is narrower across its flats than across its corners, so this
        also catches the shaft being rotated the wrong way: on its corners the
        part would measure the wider figure.
        """
        width = mast_width(SPEC, lines)
        box = part.bounding_box()
        assert pytest.approx(width, abs=0.01) == box.size.Z
        assert pytest.approx(0.0, abs=1e-6) == box.min.Z, "not sitting on the bed"
        assert width < 2.0 * width / np.sqrt(3.0)  # flats really are the narrow way

    def test_the_round_base_fits_the_bore_with_clearance(self, lines):
        seat = step(SPEC, lines)
        assert seat.bore_radius - mast_width(SPEC, lines) / 2.0 == pytest.approx(
            TOLERANCE, abs=1e-6
        )

    def test_the_round_base_outlasts_the_tube(self, lines):
        """So the hexagon never reaches the bore and jams part way down."""
        seat = step(SPEC, lines)
        base = seat.socket + TOLERANCE
        assert base > seat.socket

    def test_the_hexagon_cannot_enter_the_bore(self, lines):
        """It is wider across the corners than the hole, which is what seats it."""
        seat = step(SPEC, lines)
        across_corners = 2.0 * mast_width(SPEC, lines) / np.sqrt(3.0)
        assert across_corners / 2.0 > seat.bore_radius

    def test_the_yards_lie_on_the_bed(self, part, lines):
        """The reason they are square, and the thing that made them so.

        Round yards were 2.5mm cylinders on the mast's centreline, which left
        them hanging 1.25mm clear of the bed for the whole 72mm of their length
        with nothing underneath. Square and mast-width, they rest on it.
        """
        for height, half in yards(SPEC, lines, RIG):
            for fraction in (0.2, 0.5, 0.8):
                at = Vector(height, half * fraction, 0.15)
                assert part.is_inside(at), f"the yard at {height:.0f}mm is off the bed"

    def test_a_clip_neck_is_a_short_bridge_rather_than_an_overhang(self, part, lines):
        """Turned down to a neck, so it does leave the bed -- but only over the
        clip's length, and with a square shoulder holding each end."""
        for height, half in yards(SPEC, lines, RIG):
            neck = half * (1.0 - RIG.clip_inset)
            assert not part.is_inside(Vector(height, neck, 0.15)), "the neck was not turned down"
            assert part.is_inside(Vector(height, neck, 2.5)), "there is no neck to clip onto"
        assert RIG.clip_length < 5.0, "a bridge this long wants supporting"

    def test_the_course_yard_reaches_past_the_rail(self, part, lines, solid_hull):
        """Wider than the boat by `yard_beam`, as the models of her show it."""
        beam = solid_hull.bounding_box().size.Y
        assert pytest.approx(RIG.yard_beam * beam, rel=0.01) == part.bounding_box().size.Y
        assert course_yard(SPEC, lines, RIG) > beam

    def test_the_topsail_narrows_toward_its_head(self, lines):
        """Its foot yard is the course's length; its head yard is shorter."""
        course_foot, course_head, topsail_foot, topsail_head = yards(SPEC, lines, RIG)
        assert course_foot[1] == course_head[1] == topsail_foot[1]
        assert topsail_head[1] == pytest.approx(RIG.topsail_taper * topsail_foot[1], abs=1e-9)
        assert topsail_head[1] < topsail_foot[1]

    def test_the_mast_writes_a_manifold_mesh(self, part, tmp_path):
        write_3mf(part, tmp_path / "mast.3mf")


class TestSails:
    @pytest.fixture(scope="class")
    def part(self, lines):
        return rigging.sails(SPEC, lines, RIG)

    def test_there_are_two_sails_lying_flat(self, part):
        assert part.is_valid
        assert len(part.solids()) == 2
        assert pytest.approx(0.0, abs=1e-6) == part.bounding_box().min.Z

    def test_each_sail_spans_its_pair_of_yards(self, lines):
        """The sail's depth is the gap between the yards it hangs from.

        Computed twice from different ends -- the yards from the rig's
        fractions, the sail from `sail_sizes` -- so this is what catches the
        two drifting apart.
        """
        for (_, _, depth), pair in zip(
            sail_sizes(SPEC, lines, RIG), (RIG.course, RIG.topsail), strict=True
        ):
            assert depth == pytest.approx((pair[1] - pair[0]) * RIG.mast_length, abs=1e-6)

    def test_each_edge_is_as_wide_as_its_yards_clip_necks_are_apart(self, lines):
        halves = [half for _, half in yards(SPEC, lines, RIG)]
        for (foot, head, _), (low, high) in zip(
            sail_sizes(SPEC, lines, RIG), (halves[0:2], halves[2:4]), strict=True
        ):
            assert foot == pytest.approx(2.0 * low * (1.0 - RIG.clip_inset), abs=1e-6)
            assert head == pytest.approx(2.0 * high * (1.0 - RIG.clip_inset), abs=1e-6)

    def test_the_topsail_meets_the_course_edge_to_edge(self, lines):
        (_, course_head, _), (topsail_foot, topsail_head, _) = sail_sizes(SPEC, lines, RIG)
        assert topsail_foot == pytest.approx(course_head, abs=1e-9)
        assert topsail_head < topsail_foot

    def test_a_corner_clips_over_its_neck_and_holds(self, lines):
        """The bore clears the neck; the mouth does not, so it snaps on.

        This is what the necked yard bought beyond printability. When the yard
        was a plain cylinder with a shallow groove turned in it, the groove's
        floor was narrower than the mouth, so nothing held a sail on at all.
        """
        neck = rigging.neck_radius(SPEC, lines, RIG)
        assert neck + TOLERANCE > neck, "the bore does not clear the neck"
        assert RIG.mouth * 2.0 * neck < 2.0 * neck, "the mouth would slip off the neck"

    def test_the_bolt_rope_clears_the_mast(self, lines):
        """The rope crosses the mast at the head and the foot, and the mast can
        be turned in its socket, so it is measured across the mast's corners."""
        corners = mast_width(SPEC, lines) / np.sqrt(3.0)
        assert RIG.rope_thickness + TOLERANCE <= stand_off(SPEC, lines, RIG) - corners

    def test_the_corner_patches_clear_the_yards(self, lines):
        """A patch lies under its yard, right beside the neck."""
        underside = stand_off(SPEC, lines, RIG) - mast_width(SPEC, lines) / 2.0
        assert RIG.patch_thickness + TOLERANCE <= underside

    @pytest.fixture(scope="class")
    def topsail(self, lines):
        """One tapered sail on its own, centred, so its corners are where the
        sizes say rather than shifted sideways for printing."""
        foot, head, depth = sail_sizes(SPEC, lines, RIG)[1]
        radius = rigging.neck_radius(SPEC, lines, RIG)
        return rigging.sail(RIG, foot, head, depth, radius, stand_off(SPEC, lines, RIG))

    def _corners(self, lines):
        """Each cringle, and which way is out from the sail along x and along y."""
        foot, head, depth = sail_sizes(SPEC, lines, RIG)[1]
        for along, width in ((-depth / 2.0, head), (depth / 2.0, foot)):
            for across in (-width / 2.0, width / 2.0):
                yield along, across, np.sign(along), np.sign(across)

    def test_each_post_stands_flush_with_both_edges(self, topsail, lines):
        """The plate reaches the posts' outer faces, so a post stands wholly on
        the sail rather than centred on its corner with most of it hanging off.
        Probed on the plate just beside each post, at the line of its outer
        face, which is air if the edge still runs through the cringle."""
        outer = RIG.neck_width * mast_width(SPEC, lines) / 2.0 + TOLERANCE + RIG.cringle_wall
        half = (RIG.clip_length - 2.0 * TOLERANCE) / 2.0
        low = RIG.sail_thickness / 2.0
        for along, across, out_x, out_y in self._corners(lines):
            beside = Vector(along - out_x * (outer + 0.5), across + out_y * (half - 0.3), low)
            below = Vector(along + out_x * (outer - 0.3), across - out_y * (half + 0.5), low)
            assert topsail.is_inside(beside), f"the side edge misses the post at {along, across}"
            assert topsail.is_inside(below), f"the head or foot misses the post at {along, across}"

    def test_the_corners_are_patched_and_the_edges_roped(self, topsail, lines):
        """Thick at the corners, thinner round the edges, canvas in between."""
        outer = RIG.neck_width * mast_width(SPEC, lines) / 2.0 + TOLERANCE + RIG.cringle_wall
        patch = (RIG.rope_thickness + RIG.patch_thickness) / 2.0
        rope = (RIG.sail_thickness + RIG.rope_thickness) / 2.0
        for along, across, out_x, out_y in self._corners(lines):
            into = Vector(along - out_x * 4.0, across - out_y * 4.0, patch)
            assert topsail.is_inside(into), f"no patch at corner {(along, across)}"
            edge = Vector(along + out_x * (outer - RIG.rope_width / 2.0), across / 2.0, rope)
            assert topsail.is_inside(edge), "no bolt rope along the edge"
            assert not topsail.is_inside(edge + Vector(0.0, 0.0, patch - rope)), "rope too thick"
        assert not topsail.is_inside(Vector(0.0, 0.0, rope)), "the middle is not thin canvas"

    def test_a_corner_eye_is_open_at_the_top(self, lines):
        """Open upward: away from the bed when printing, and square to the sail
        once it is rigged, so it presses onto both yards at once.

        Probes one sail on its own rather than the printed pair, because the
        pair is shifted sideways to lay it out and an earlier version of this
        aimed at the middle of an edge instead of a corner -- where there is
        nothing either way, so it passed without checking anything.
        """
        foot, head, depth = sail_sizes(SPEC, lines, RIG)[1]
        radius = rigging.neck_radius(SPEC, lines, RIG)
        outer = radius + TOLERANCE + RIG.cringle_wall
        offset = stand_off(SPEC, lines, RIG)
        one = rigging.sail(RIG, foot, head, depth, radius, offset)

        # All four corners, on the tapered topsail: head at -x, foot at +x.
        for along, width in ((-depth / 2.0, head), (depth / 2.0, foot)):
            for across in (-width / 2.0, width / 2.0):
                corner = (along, across)
                assert one.is_inside(Vector(*corner, offset / 2.0)), "no neck holds the cringle"
                assert not one.is_inside(Vector(*corner, offset)), "the bore is filled"
                assert not one.is_inside(Vector(*corner, offset + outer - 0.1)), "mouth closed"

    def test_the_neck_holds_the_plate_clear_of_the_mast(self, lines):
        """A sail spans the whole yard and the mast stands in the middle of it.

        Without the neck the plate sits a loop-radius from the yard's axis,
        which is inside the mast -- the first assembled render had 130 cubic
        millimetres of sail in the same place as the mast. Measured across the
        mast's corners, because it turns.
        """
        corners = mast_width(SPEC, lines) / np.sqrt(3.0)
        clear = stand_off(SPEC, lines, RIG) - RIG.sail_thickness
        assert clear > corners, f"the plate reaches to {clear:.2f}mm, the mast to {corners:.2f}mm"

    def test_the_sails_write_a_manifold_mesh(self, part, tmp_path):
        """Two separate solids in one file still has to be a sound mesh."""
        write_3mf(part, tmp_path / "sails.3mf")
