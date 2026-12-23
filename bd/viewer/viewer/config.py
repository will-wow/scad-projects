"""A project's settings: the `[tool.viewer]` table in its pyproject.toml."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    name: str
    """Prefix for exported files. Defaults to the project's own name."""

    model: str | None = None
    """What `preview` renders, as module:callable."""

    parts: tuple[str, ...] = ()
    """What `export` writes, each as module:callable=label."""


def load_config(path: Path = Path("pyproject.toml")) -> Config:
    """Read the settings, by default from the directory the tool is run in."""
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"no {path} here; run this from the project's directory") from None
    table = data.get("tool", {}).get("viewer", {})
    return Config(
        name=table.get("name") or data.get("project", {}).get("name", "model"),
        model=table.get("model"),
        parts=tuple(table.get("parts", ())),
    )
