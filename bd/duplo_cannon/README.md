# Duplo cannon

A 3D-printable toy cannon on a 1x1 Duplo-compatible base, built with
[build123d](https://build123d.readthedocs.io/). So far it is only the test pieces
that settle two fits: the base on a stud, and the bar that holds the cannon.

- `brick.py`: the 1x1 block and its socket. The rib opening is a parameter.
- `fit_test.py`: the test pieces.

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

`just build` writes two files:

| File | Holds |
| --- | --- |
| `dist/duplo-cannon-fit-sockets.3mf` | five separate 1x1 sockets |
| `dist/duplo-cannon-fit-bar.3mf` | a block with three holes, and the bar |

- Use the filament, layer height, walls and infill you mean to use for the real
  cannon. The answer only holds for those.
- Print them as they are laid out, at 100% scale, with supports off.
- Leave the brim off if you can. If you need one, make it outside only: a brim
  inside a socket gets in the way of the ribs.
- Clear any strings and first-layer lip, but do not sand the ribs or the holes.

## Which piece is which

Count the notches on top.

| Notches | Socket: gap between ribs | Block: hole across its flats |
| --- | --- | --- |
| 1 | 9.2mm (tightest) | 3.10mm (tightest) |
| 2 | 9.3mm | 3.15mm |
| 3 | 9.4mm | 3.20mm (loosest) |
| 4 | 9.5mm | |
| 5 | 9.6mm (loosest) | |

These are the sizes as drawn. Printed ones usually come out a little tighter, which
is what the test measures.

## What to try

**Sockets.** Start with five notches and work down, so that a tight one does not get
stuck. Try each on several real Duplo bricks, old and new. A good one:

- goes on with a child's push,
- holds when the brick is turned upside down and given a gentle shake,
- comes off by hand, without tools,
- still does all that after twenty or so times on and off.

The finished cannon is heavier than a test piece, so if two pass, prefer the tighter.

**Bar.** Start with three notches and work down. Turn the bar so its edges line up
with the diamond. It should slide right through by hand, without force or much
rattle. It gets glued, so it does not need to grip. If two pass, prefer the tighter.

## What to report back

- Socket: how many notches fits best, and how the ones either side of it felt.
- Hole: how many notches fits best.
- Filament: type and brand.
- Settings: printer, nozzle, layer height, walls and infill.
- Anything that printed badly, such as rough ribs or a sagging hole.

If even one notch is too loose, or five is too tight, say so: that calls for another
set, not a guess. The same goes for the holes.

The tests check sizes, overhangs and meshes in CAD. Only a print can show whether a
piece fits a real brick.
