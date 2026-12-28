# Duplo cannon

A 3D-printable toy cannon on a 2x2 Duplo-compatible base, built with
[build123d](https://build123d.readthedocs.io/). Three parts, superglued together:

| | Module | Size as printed |
| --- | --- | --- |
| Base | `base.py` | 31.8 x 31.8 x 26.2mm |
| Cannon | `gun.py` | 15.8 x 15.8 x 40.8mm |
| Bar | `trunnion.py` | 22 x 3 x 3mm |

- `assembly.py`: the three in place, 47.8 x 31.8 x 28.6mm.
- `brick.py`: the 2x2 block and its socket.
- `fit_test.py`: four short blocks that settle how the socket fits on four studs.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

```sh
just sync
just build              # the three parts, to dist/*.3mf
just build-fit-test     # the socket test pieces, to dist/
just preview            # renders to preview/
just preview-underside  # the same, turned over
just test
just check
```

For live editing, run `just viewer` in one terminal and `just watch` in another.

## Printing

`just build` writes `duplo-cannon-base.3mf`, `duplo-cannon-cannon.3mf` and
`duplo-cannon-bar.3mf` to `dist/`. Print one of each, at 100% scale.

- Bambu A1 defaults in PLA: 0.4 nozzle, 0.2mm layers, 2 walls, no supports.
- Give the cannon a 10mm brim and a freshly cleaned plate. It stands tall on a small
  ring, and needs the grip. Trim the brim off the muzzle afterwards.
- Give the base an outer brim too, above all when printing several at once. Only its thin
  walls touch the plate, and without a brim a batch of six failed about halfway up. Keep
  the brim out of the socket, and trim it flush.
- They are already the right way up: the base on its underside, the cannon standing on
  its muzzle, the bar flat.
- The socket's roof bridges at most 9.7mm. A little sag there does no harm.
- Clear any strings and first-layer lip, but do not sand the ribs or the tube inside
  the socket.

## Assembly

1. Try it dry first. Lower the cannon straight down between the cheeks, with the
   muzzle over the front of the block, where the cradle runs out through the edge.
2. Slide the bar in from the side, a corner downwards. The groove in the top of the
   block leads it to the hole. It should go through both cheeks and the cannon by hand,
   and end flush with the cheeks. If it is tight, clear the holes; do not force it.
3. Take it apart, put a little superglue in the holes and in the cradle, and put it
   back together. Work quickly, and keep glue out of the socket.
4. Let the glue cure fully, then check that nothing moves before a child has it. The
   bar is small enough to swallow if it comes out.

## If the socket is too tight

The socket is set at the top of `base.py`:

```python
SOCKET = BrickSpec(opening=9.3, tube=12.9)  # two notches on the test pieces
# SOCKET = BrickSpec(opening=9.4, tube=12.9)  # four notches
```

Comment out the first line, uncomment the second, and run `just build` again. Only the
base changes. Two notches was the best fit of the test pieces below.

## Printing the test pieces

`just build-fit-test` writes `dist/duplo-cannon-fit-2x2.3mf`: four separate 2x2 blocks, 10.5mm
tall. Together they cover 70 x 70mm of the bed.

- Use the filament and settings you mean to use for the real cannon. The answer only
  holds for those.
- Print them as they are laid out, at 100% scale, with supports and brim off.
- The socket's roof is flat, 7.5mm up, and bridges at most 9.7mm between walls. A
  little sag there does no harm: it is 3mm above the studs.
- Clear any strings and first-layer lip, but do not sand the ribs or the tube.

## Which piece is which

Count the notches along one top edge.

| Notches | Rib opening | Centre tube | |
| --- | --- | --- | --- |
| 1 | 9.3mm | 13.1mm | tightest |
| 2 | 9.3mm | 12.9mm | same ribs as one notch, looser tube |
| 3 | 9.4mm | 13.1mm | looser ribs, same tube as one notch |
| 4 | 9.4mm | 12.9mm | loosest |

## What to try

Start with four notches and work down, so that a tight one does not get stuck. Try
each on several real Duplo bricks, old and new, pressed onto all four studs of one
brick and across two bricks side by side. A good one:

- goes on with a child's push,
- holds when the brick is turned upside down and given a gentle shake,
- comes off by hand, without tools,
- still does all that after twenty or so times on and off.

The finished cannon is heavier than a test piece, so if two pass, prefer the tighter.

## What to report back

- **The number of notches on the one that fits best.** Just the number, counted off
  the piece in your hand; no need to look up its size.
- The number of notches on any others that would do, and on any that are too tight or
  too loose.
- Anything that printed badly, such as a sagging roof, rough ribs or a lifted corner.
- The filament and settings, if they were not the Bambu A1 defaults in PLA.

If one notch is too loose, or four is too tight, say so: that calls for another set,
not a guess.

The tests check sizes, overhangs, bridges and meshes in CAD. Only a print can show
whether a piece fits a real brick, how the bar slides, and how well the glue holds.

## Where the sizes come from

- Duplo studs are 9.38 to 9.40mm across, about 4.5mm tall and 16mm apart:
  [DobloFactory](https://github.com/dmtaub/DobloFactory) (measured) and
  [LEGO.scad](https://github.com/cfinke/LEGO.scad). Doubling Lego gives 9.6 and 3.6mm,
  which is wrong on both.
- The centre tube of a 2x2 is 13.1mm across in LEGO.scad. Between four studs there is
  room for 13.2mm.
- The bar is 3.0mm square and its holes 3.20mm. In a test print it slid easily without
  wobbling.
