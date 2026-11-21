"""Rendering package of the PAC-MAN project."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .render_config import DEFAULT_CONFIG, RenderConfig
from .view_model import (
    Direction,
    GameView,
    GhostView,
    Item,
    ItemKind,
    Page,
    PacmanView,
)

if TYPE_CHECKING:
    from .renderer import Renderer

__all__ = [
    "DEFAULT_CONFIG",
    "Direction",
    "GameView",
    "GhostView",
    "Item",
    "ItemKind",
    "Page",
    "PacmanView",
    "Renderer",
    "RenderConfig",
]


def __getattr__(name: str) -> Any:
    """Lazy-load Renderer to avoid circular import with game."""
    if name == "Renderer":
        from .renderer import Renderer as _Renderer
        return _Renderer
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
