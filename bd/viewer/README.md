# viewer

The tools shared by the build123d projects in this repo:

| Command | What it does |
| --- | --- |
| `python -m viewer.watch [model.py ...]` | re-runs a model on every save and repaints the OCP CAD Viewer |
| `python -m viewer.preview` | renders a model to SVG, and PNG where there is a Chromium; needs no display |
| `python -m viewer.export` | writes the parts to `dist/` as 3MF; `--stl` and `--step` too |

Each takes `--help`. Run them from the project's directory, which is where they
look for its modules and its `pyproject.toml`.

## Adding it to a project

Give the project a directory beside this one. In its `pyproject.toml`:

```toml
[project]
name = "crate"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = [
    "build123d",
    "ocp-vscode",
    "viewer",
]

[tool.uv.sources]
viewer = { path = "../viewer", editable = true }

[tool.viewer]
# Prefix for exported files; the project's name if left out.
name = "crate"
# What `preview` renders.
model = "main:model"
# What `export` writes, as module:callable=label. Each is a file of its own.
parts = [
    "main:model=box",
    "main:lid=lid",
]
```

Each callable takes no arguments and returns a `Part`. For `watch`, the file also
needs to draw itself:

```python
from ocp_vscode import show_object

if __name__ == "__main__":
    show_object(model(), name="box")
```

Then the recipes in its justfile:

```just
viewer port="3939":
    uv run python -m ocp_viewer --port {{ port }}

watch +files="main.py":
    PREVIEW=1 uv run python -m viewer.watch {{ files }}

preview *args:
    uv run python -m viewer.preview {{ args }}

build *args:
    uv run python -m viewer.export {{ args }}
```

The project keeps its own venv and `uv.lock`, but this package's `pyproject.toml`
decides which releases of build123d and ocp-vscode it can use.

The install is editable, so a change here reaches every project at once, though a
`watch` that is already running has to be restarted to pick it up.

## For models and tests

- `viewer.preview.preview_mode()` is true under `preview` and wherever `PREVIEW` is
  set, so a model can trade smoothness for speed while it is being edited.
- `viewer.export.write_3mf(part, path)` refuses a mesh that is not manifold, which
  makes it a test of whether a part will slice.
- `viewer.testing.steepest_overhang(part)` is the sine of the worst overhang, to
  compare with the sine of the steepest one that prints without supports.

## Working on it

```sh
just sync
just test
just check
```

`watch` forgets every module under the watched project's directory on each reload.
This package has to stay outside those directories, so that it stays loaded.
