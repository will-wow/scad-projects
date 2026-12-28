"""The `[tool.viewer]` table, and what the tools do without one."""

from __future__ import annotations

import sys

import pytest

from viewer import export, preview
from viewer.config import Config, load_config

MODEL = """\
from build123d import Box


def model():
    return Box(10, 20, 30)
"""


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project with one model in it, as the working directory."""
    (tmp_path / "boxy.py").write_text(MODEL)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "crate"\n')
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(tmp_path)
    monkeypatch.setenv("PREVIEW", "")
    monkeypatch.setattr(preview, "find_chromium", lambda: None)
    yield tmp_path
    sys.modules.pop("boxy", None)


def configure(project, table):
    with (project / "pyproject.toml").open("a") as file:
        file.write(f"[tool.viewer]\n{table}\n")


def test_the_table_is_read(project):
    configure(project, 'name = "toy"\nmodel = "a:b"\nparts = ["a:b=c", "d:e"]')
    assert load_config() == Config(name="toy", model="a:b", parts=("a:b=c", "d:e"))


def test_the_name_defaults_to_the_projects(project):
    assert load_config() == Config(name="crate")


def test_a_directory_with_no_project_is_reported(project):
    (project / "pyproject.toml").unlink()
    with pytest.raises(SystemExit, match="no pyproject.toml"):
        load_config()


def test_export_writes_the_configured_parts(project, monkeypatch):
    configure(project, 'parts = ["boxy:model=box", "boxy:model"]')
    monkeypatch.setattr(sys, "argv", ["export"])
    assert export.main() == 0
    written = {path.name for path in (project / "dist").iterdir()}
    assert written == {"crate-box.3mf", "crate-model.3mf"}


def test_preview_draws_every_view_of_the_configured_model(project, monkeypatch):
    configure(project, 'model = "boxy:model"')
    monkeypatch.setattr(sys, "argv", ["preview"])
    assert preview.main() == 0
    written = {path.stem for path in (project / "preview").glob("*.svg")}
    assert written == {view.name for view in preview.VIEWS}


@pytest.mark.parametrize("tool", [export, preview])
def test_nothing_to_do_is_an_error(tool, project, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["tool"])
    with pytest.raises(SystemExit) as stopped:
        tool.main()
    assert stopped.value.code == 2
