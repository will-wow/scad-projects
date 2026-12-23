"""What a reload forgets, and what it keeps."""

from __future__ import annotations

import os
import sys

import pytest

import viewer.preview
from viewer.watch import run_once

MODEL = """\
from pathlib import Path

from viewer.preview import preview_mode
from watched_part import SIZE

Path(__file__).with_name("out").write_text(str(SIZE))
"""


@pytest.fixture
def model(tmp_path, monkeypatch):
    """A model that takes its size from a module beside it."""
    monkeypatch.syspath_prepend(tmp_path)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    (tmp_path / "watched_part.py").write_text("SIZE = 13\n")
    path = tmp_path / "watched_model.py"
    path.write_text(MODEL)
    yield path
    sys.modules.pop("watched_part", None)


def test_a_reload_picks_up_an_imported_module_and_keeps_the_viewer(model):
    prefixes = (f"{model.parent}{os.sep}",)
    out = model.with_name("out")
    loaded = viewer.preview

    assert run_once(model, prefixes)
    assert out.read_text() == "13"

    model.with_name("watched_part.py").write_text("SIZE = 15\n")
    assert run_once(model, prefixes)
    assert out.read_text() == "15"
    assert sys.modules["viewer.preview"] is loaded


@pytest.mark.parametrize("source", ["SIZE =\n", "1 / 0\n"])
def test_a_broken_model_is_reported_not_raised(source, model):
    model.write_text(source)
    assert not run_once(model, (f"{model.parent}{os.sep}",))
