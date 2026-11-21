"""Building blocks shared by every entity (Pac-Man and the ghosts).

Holds the ``Position`` alias, the sprite facing enum, two grid helpers
(``intersection`` and ``nearest_open_cell``) and the abstract ``Entity``
class.
"""

from enum import Enum
from abc import ABC, abstractmethod
from functools import lru_cache
from ..cli import Reporter
from ..maze import Maze, Direction, DirectionUtils
from ..utils import EntityError


type Position = tuple[int, int]


class EntityDirection(Enum):
    """Direction an entity's sprite is facing."""

    UP = "up"
    LEFT = "left"
    DOWN = "down"
    RIGHT = "right"


@lru_cache(maxsize=None)
def intersection(pos: Position, maze: Maze) -> bool:
    """Tell whether a cell is an intersection of the maze.

    An intersection is an in-bounds cell with more than two reachable
    neighbours. Results are cached per ``(pos, maze)``.

    Args:
        pos: ``(x, y)`` cell to test.
        maze: Maze containing the cell.

    Returns:
        True if the cell has three or more reachable neighbours,
        otherwise False (always False when ``pos`` is out of bounds).
    """
    if not maze.in_bounds(*pos):
        return False
    neighbors: tuple[Position, ...] = maze.neighbors(*pos)
    if len(neighbors) > 2:
        return True
    return False


def nearest_open_cell(maze: Maze, target: Position) -> Position:
    """Return the open (non-solid) cell closest to ``target``.

    ``target`` may be anything: out of bounds (Pinky aims 4 tiles ahead
    of Pac-Man), or inside a solid block (the "42" logo in the middle of
    the maze). Pathfinders only accept open cells, so every spawn point
    and every ghost target goes through this function first.

    Distance is Manhattan; ties are broken by (y, x) so the result is
    deterministic.

    Args:
        maze: Maze to search.
        target: ``(x, y)`` position to get close to.

    Returns:
        The closest open cell.

    Raises:
        EntityError: If the maze has no open cell at all.
    """
    cells: list[Position] = maze.open_cells()
    if not cells:
        raise EntityError("Maze has no open cell")
    tx, ty = target
    return min(
        cells,
        key=lambda c: (abs(c[0] - tx) + abs(c[1] - ty), c[1], c[0])
    )


class Entity(ABC):
    """Abstract base of everything that moves on the maze grid.

    Subclasses implement ``update()``, which advances the entity by one
    step. When it gets called (the speed) is up to the game loop.
    """

    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        """Place the entity on the maze.

        Args:
            start_position: Cell the entity starts on.
            maze: Maze the entity moves in.
            name: Name of the entity, also used for its log messages.
            sprite_name: Name of the sprite to draw.
            entity_direction: Initial facing of the sprite.
        """
        self._reporter: Reporter = Reporter(name)
        self._name: str = name
        self._position: Position = start_position
        self._previous_position: Position | None = None
        self._maze: Maze = maze
        self._sprite_name: str = sprite_name
        self._entity_direction: EntityDirection = entity_direction

    @property
    def name(self) -> str:
        """Name of the entity."""
        return self._name

    @property
    def position(self) -> Position:
        """Cell the entity is currently on, as ``(x, y)``."""
        return self._position

    @property
    def direction(self) -> Direction | None:
        """Direction of the last move, as a maze ``Direction``.

        Returns:
            The direction matching the step between the previous and
            the current cell, or None if the entity has not moved or
            the step is not a single cell in one direction.
        """
        if self._previous_position is None:
            return None
        d: Position = (
            self._position[0] - self._previous_position[0],
            self._position[1] - self._previous_position[1],
        )
        for direction, delta in DirectionUtils.DELTAS.items():
            if d == delta:
                return direction
        return None

    def set_position(self, position: Position) -> None:
        """Move the entity straight to a cell.

        Args:
            position: Target ``(x, y)`` cell.

        Raises:
            EntityError: If the cell is outside the maze.
        """
        if not self._maze.in_bounds(*position):
            raise EntityError(f"Cannot set position to {position!r}")
        self._position = position

    def get_entity_direction(self) -> EntityDirection:
        """Return the current facing of the sprite.

        Returns:
            The sprite's ``EntityDirection``.
        """
        return self._entity_direction

    def set_entity_direction(self, entity_direction: EntityDirection) -> None:
        """Change the facing of the sprite.

        Args:
            entity_direction: New facing.
        """
        self._entity_direction = entity_direction

    @abstractmethod
    def update(self) -> None:
        """Advance the entity by at most one step."""
        ...
