import json
from pathlib import Path
from typing import Any, Callable

import pytest

from pacman.config import Config
from pacman.setup import ConfigLoader


@pytest.fixture
def make_file(tmp_path: Path) -> Callable[..., Path]:
    def _make(
        content: str | dict[str, Any] | bytes, name: str = "config.json"
    ) -> Path:
        path = tmp_path / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        elif isinstance(content, dict):
            path.write_text(json.dumps(content), encoding="utf-8")
        else:
            path.write_text(content, encoding="utf-8")
        return path

    return _make


@pytest.fixture
def load() -> Callable[[Path | str], Config]:
    def _load(path: Path | str) -> Config:
        return ConfigLoader().load(Path(path))

    return _load


def valid_config() -> dict[str, Any]:
    return {
        "game": {
            "lives": 5,
            "level_max_time": 120,
            "pacgum_count": 30,
            "power_duration": 7,
        },
        "scoring": {"pacgum": 11, "super_pacgum": 55, "ghost": 222},
        "storage": {
            "highscore_filename": "scores.json",
            "used_config": "out/used.json",
            "error_path": "out/trace.log",
        },
        "levels": [
            {"title": f"L{i}", "width": 20 + i, "height": 30 + i, "seed": i}
            for i in range(1, 11)
        ],
    }


@pytest.fixture
def valid() -> dict[str, Any]:
    """Fresh copy of the valid configuration (tests may modify it)."""
    return valid_config()
