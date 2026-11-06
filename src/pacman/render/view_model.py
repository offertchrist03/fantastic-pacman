"""Read-only data the renderer consumes.

``core`` will fill these structures; the renderer never mutates them.
Positions are in tile units: integer values sit exactly on a cell.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Page(Enum):
    """Pages of the game."""

    MENU = "menu"
    INSTRUCTIONS = "instructions"
    README = "readme"
    GAME = "game"
    WIN = "win"
    LOSE = "lose"


class Direction(Enum):
    """Facing direction of an entity."""

    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


class ItemKind(Enum):
    """Collectible drawn on a cell."""

    PACGUM = "pacgum"
    SUPER_PACGUM = "super_pacgum"


@dataclass
class Item:
    x: int
    y: int
    type: ItemKind
    point: int
    eaten: bool = False


@dataclass
class PacmanView:
    """PAC-MAN position and animation state."""
    x: int
    y: int
    direction: Direction = Direction.RIGHT
    moving: bool = True
    edigible: bool = True
    respawn_cooldown: int = 0


@dataclass
class GhostView:
    """One ghost; ``name`` is blinky, pinky, inky or clyde."""

    name: str
    x: int
    y: int
    point: int
    respawn_cooldown: int
    edigible: bool = False


@dataclass
class GameView:
    """Everything needed to draw one gameplay frame."""

    grid: list[list[int]]
    pacman: PacmanView
    ghosts: list[GhostView] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    time: int = field(default=90)
    score: int = field(default=0)
    lives: int = field(default=3)
    level: int = field(default=1)
    cheated: bool = False
