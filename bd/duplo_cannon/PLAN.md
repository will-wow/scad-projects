# Duplo cannon: plan

A toy cannon on a 2x2 Duplo-compatible base (one ordinary square brick), for a five-year-old who builds Duplo
frigates. Three printed parts: a base, a cannon, and a bar that is glued through both.

The work is three sessions, run one after another. Each reads this file and does only
its own section.

| # | Session | Delivers | Starts when |
| - | ------- | -------- | ----------- |
| 1 | Shared viewer | `bd/viewer`, with `philly` using it | the plan is committed |
| 2 | Test fits | `bd/duplo_cannon` set up, test pieces to print | 1 is merged |
| 2b | 2x2 test fits | a 2x2 socket, test pieces to print | 2 is merged and its prints are measured |
| 3 | The cannon | base, cannon, bar, assembly | 2b is merged and Will likes the mock-up |

## Running the sessions

The planning session coordinates and writes no model code. The integration branch is
`wow/duplo-cannon-design-94ba4b`.

For each session, the coordinator:

1. Starts it fresh, in its own worktree cut from the integration branch, with a brief
   that names its section here and says to leave the others alone.
2. When it reports back, reads the diff and reruns its "done when" checks.
3. Shows Will the result, and merges into the integration branch on his OK.
4. Records anything the next session needs under "Results", and commits that.
5. Starts the next one from the updated branch.

Each session commits to its own branch, and does not push, open a PR or merge.
Corrections go back to the session that did the work, not to a new one. A question that
changes this plan comes back to the coordinator.

Session 3 does not wait for the 2x2 prints. It assumes the two-notch piece, and the
opening and tube are changed if another one fits better. If none fit, session 2 makes
another set.

## Session 1: shared viewer

Move `watch.py`, `preview.py` and `export.py` out of `philly` into `bd/viewer`, a small
package that any project here can depend on.

- `bd/viewer/pyproject.toml` and `bd/viewer/viewer/{watch,preview,export}.py`. It owns
  the dependencies the tools need: build123d, ocp-vscode, watchfiles, numpy.
- Projects add it as an editable path dependency (`[tool.uv.sources]`), keep their own
  venv and lockfile, and run `python -m viewer.watch` and so on from their justfile.
- What is specific to the boat stays in `philly`: the parts list, the `philadelphia`
  file prefix and the default model go in a `[tool.viewer]` table in its
  `pyproject.toml`. The preview's camera views get neutral names and captions; their
  angles stay as they are.
- `steepest_overhang` moves from `philly/tests/conftest.py` into the package, since both
  projects test with it. So do the `lib3mf` stub and the export tests that need no boat.
- Update `philly`'s imports, justfile and docs. Its `just` commands stay the same.
- A short `bd/viewer/README.md`: what it does, and how to add it to a new project.

Watch for: `watch.py` drops modules found under the watched project's directory, so the
viewer has to stay outside it and stay loaded.

Done when:

- `philly`'s tests and `just check` pass, and so do the viewer's own.
- `just build` in `philly` gives the same sizes, volumes and vertex and triangle counts
  for every part as it did before the move. Record them first.
- `just preview` works, and `just watch` repaints after a save to a model file and after
  a save to a module it imports.
- No copy of the three scripts is left in `philly`.

## Session 2: test fits

Set up `bd/duplo_cannon` (`pyproject.toml`, justfile, tests, short README) on the shared
viewer, then make two small prints that settle the fits.

- `brick.py`: the 1x1 socket and its dimensions, written so session 3 uses it unchanged.
- `fit_test.py`:
  - **Sockets.** Five separate 1x1 pieces with rib openings of 9.2, 9.3, 9.4, 9.5 and
    9.6mm, marked with one to five notches. Separate, because a joined strip would grip
    several studs at once. Walls, ribs and vault match the real base, so they flex alike.
  - **Bar.** One 3mm bar, and a block with diamond holes of 3.10, 3.15 and 3.20mm.
- README: how to print them, what to try, and what to report back.

Done when: both export as clean 3MFs, print without supports, and the tests check the
rib openings, the bar holes and the overhangs.

**Will then prints them** in the filament and with the settings meant for the real part,
and tries the sockets on several real bricks. A good socket goes on with a child's push,
holds upside down, and comes off without tools. The bar should slide through by hand.

## Session 2b: 2x2 test fits

The session that did 2 does this. The 1x1 pieces settled the bar hole and how closely a
printed rib should sit to a stud. They cannot settle a 2x2, where each stud is held by
two ribs and a centre tube instead of four ribs, and four studs grip at once.

- `brick.py` becomes a 2x2 block: 31.8 square, the same walls, rib width, lead-ins and
  chamfers, two ribs a side in line with the studs, and a centre tube. Studs are 16 apart.
- Rib position follows the 1x1 opening: the tip is half the opening from the stud's axis.
- The top of the socket prints without supports, and the tube is tied into it.
- `fit_test.py`: four short 2x2 pieces, openings 9.3 and 9.4 with tubes 13.1 and 12.9
  across, told apart by notches. The bar and its block are finished with.
- README: the same questions as before, asked of these.

Done when: the same checks as session 2 pass, with the tube and the rib-to-stud
distances measured from the solids.

## Session 3: the cannon

Build the real parts with the numbers from "Results", taking the socket from `brick.py`.
The opening and tube are set in one place, with the next looser pair commented out beside
them in case the first proves too tight.

- `base.py`, `gun.py`, `trunnion.py`, `assembly.py`. The gun gets its own copy of the
  `philly` profile, so changing one never alters the other.
- README: printing, and assembly: seat the cannon, slide the bar in, glue.
- Delete this file once the README covers what matters in it.

Done when: all three parts export as clean 3MFs and the tests check that the assembly is
at most 28.8mm tall, no parts overlap, the cannon lowers in from above, nothing needs
supports, and the stud has room.

## Dimensions

From a mock-up that came to 47.8 x 31.8 x 28.6mm with no overlaps, and nothing past 45
degrees but the socket's own bridges. Millimetres. The origin is the centre of the
block's underside, with the muzzle towards +x.

| Block | |
| --- | --- |
| Outside | 31.8 square, 19.2 tall, no pips |
| Socket | `brick.py`, solid from 7.5 up |
| Opening and tube | 9.3 and 12.9, to be confirmed by session 2b's prints |

| Base, above the block | |
| --- | --- |
| Cheeks | 3.6 thick, 14.8 apart, x from 3 to 13, tops at 26.2, upper corners cut back 2.6 |
| Bar axis | x = 8.0, height 20.7 |
| Bar holes | 3.20 diamond; its lower corner runs on as a 0.8 groove to the block's sides |
| Cradle | follows the gun with 0.25 clearance, breech and cascabel included; about 5 of solid block is left under it |

| Cannon | |
| --- | --- |
| Overall | 40.8 long, 16.0 across the base ring, 12.7 across the muzzle, muzzle face at x = 31.9 |
| Muzzle face to end of barrel | 36.0 |
| Bore | 6.2 diameter, 13.6 deep, ending in a point |
| In calibres | swell 2.05, neck 1.8, breech 2.4, base ring 0.09 proud |
| Muzzle | lip 0.2, neck at 0.9, in calibres; a shorter one overhangs past 45 degrees |
| Rings | at 0.24, 0.47 and 0.84 of the length, 0.09, 0.08 and 0.08 calibres proud |
| Behind the base ring | base of the breech 0.25, cascabel 0.8 wide and 0.12 long plus its dome, in calibres |
| Prints | muzzle down |

| Bar | |
| --- | --- |
| Size | 3.0 square, 22.0 long, long edges relieved 0.25 |
| Prints | flat |

## Duplo sources

- Studs are 9.38 to 9.40 across and about 4.5 tall:
  [DobloFactory](https://github.com/dmtaub/DobloFactory) (9.38, measured) and
  [LEGO.scad](https://github.com/cfinke/LEGO.scad) (9.40). Doubling Lego gives 9.6 and
  3.6, which is wrong on both.
- A 1x1 has no centre tube, so the ribs do all the gripping. LEGO.scad's users have had
  to rescale its ribs for their own printers, hence session 2.
- The centre tube of a 2x2 is 13.1 across in LEGO.scad. Between four 9.4 studs there is
  room for 13.2.
- Starting point for the brick:
  [build123d's Lego example](https://github.com/build123d/build123d/blob/72cecc0f/examples/lego.py).

## Results

Session 1 is merged. For the sessions after it:

- Set the project up from "Adding it to a project" in `bd/viewer/README.md`, and run
  `uv sync` first, since a new worktree has no venv.
- Everything is on build123d 0.15 and ocp-vscode 4.4, and the viewer caps build123d
  below 0.16. Use `insert()` and `joint.attach()`; `add()` and `connect_to()` are
  deprecated and fail `just check`.
- `steepest_overhang` is in `viewer.testing`, `write_3mf` in `viewer.export`, and
  `preview_mode` in `viewer.preview`.
- Do not name a module after the package that holds it: `just watch` cannot load it.

Fits:

- 1x1 socket: 9.3mm (two notches), "nice and solid". Next looser: 9.4mm.
- Bar hole: 3.20mm. Slides easily without wobbling.
- Printer: Bambu A1 defaults, PLA, 0.4 nozzle, 0.2 layers, 2 wall loops, no brim or supports.
- 2x2 socket: two notches, opening 9.3 and tube 12.9. Tried, and the best fit.
- Cannon: prints with a 10mm brim on a cleaned plate. A first try with a brim failed.
