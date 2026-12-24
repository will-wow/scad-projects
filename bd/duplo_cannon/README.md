# Duplo cannon

A 3D-printable toy cannon on a 2x2 Duplo-compatible base, built with
[build123d](https://build123d.readthedocs.io/). So far it is only the test pieces
that settle how the base fits on four studs.

- `brick.py`: the 2x2 block and its socket. The rib opening and the tube's diameter
  are parameters.
- `fit_test.py`: four short blocks to print and try.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

```sh
just sync
just build              # dist/*.3mf
just preview            # renders to preview/
just preview-underside  # the same, turned over
just test
just check
```

For live editing, run `just viewer` in one terminal and `just watch` in another.

## Printing the test pieces

`just build` writes `dist/duplo-cannon-fit-2x2.3mf`: four separate 2x2 blocks, 10.5mm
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
whether a piece fits a real brick.
