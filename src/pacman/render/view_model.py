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
    """A collectible placed on one cell of the maze.

    Attributes:
        x: Column of the cell.
        y: Row of the cell.
        type: Kind of collectible (regular or super pacgum).
        point: Score value awarded when the item is eaten.
        eaten: True once the item has been collected.
    """

    x: int
    y: int
    type: ItemKind
    point: int
    eaten: bool = False


@dataclass
class PacmanView:
    """PAC-MAN position and animation state.

    ``x`` / ``y`` are in tile units and may be fractional while he glides
    between two cells. ``vulnerable`` is True when a ghost can hurt him
    (False during a power-up or in cheat mode). ``respawn_cooldown`` is
    the "get ready" time left, in seconds.

    Attributes:
        x: Horizontal position in tile units.
        y: Vertical position in tile units.
        direction: Current facing direction.
        moving: True while PAC-MAN is moving (drives the animation).
        vulnerable: True when a ghost can hurt him.
        respawn_cooldown: "Get ready" time left, in seconds.
    """

    x: float
    y: float
    direction: Direction = Direction.RIGHT
    moving: bool = True
    vulnerable: bool = True
    respawn_cooldown: float = 0.0


@dataclass
class GhostView:
    """One ghost; ``name`` is blinky, pinky, inky or clyde.

    When ``eaten`` is True the renderer draws the eyeball sprite and
    uses ``direction`` to pick the looking frame (up/right/down/left).

    Attributes:
        name: Ghost identifier (blinky, pinky, inky or clyde).
        x: Horizontal position in tile units.
        y: Vertical position in tile units.
        point: Score value awarded when the ghost is eaten.
        respawn_cooldown: Time left before the ghost respawns, in seconds.
        edible: True while the ghost can be eaten.
        eaten: True while the ghost is in its eyeball form.
        direction: Current facing direction.
    """

    name: str
    x: float
    y: float
    point: int
    respawn_cooldown: float
    edible: bool = False
    eaten: bool = False
    direction: Direction = Direction.RIGHT


@dataclass
class GameView:
    """Everything needed to draw one gameplay frame.

    Attributes:
        grid: 2-D list of wall bitmasks, one entry per maze cell.
        pacman: PAC-MAN position and animation state.
        ghosts: Ghost states to draw.
        items: Collectibles on the board.
        time: Remaining level time, in seconds.
        score: Current score.
        lives: Remaining lives.
        level: Current level number.
        cheated: True when cheat mode is active.
    """

    grid: list[list[int]]
    pacman: PacmanView
    ghosts: list[GhostView] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    time: int = field(default=90)
    score: int = field(default=0)
    lives: int = field(default=3)
    level: int = field(default=1)
    cheated: bool = False
