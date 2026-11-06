from enum import Enum
from abc import ABC, abstractmethod
from functools import lru_cache
from ..cli import Reporter
from ..maze import Maze, Direction, DirectionUtils
from ..utils import EntityError


type Position = tuple[int, int]


class EntityDirection(Enum):
    UP = "up"
    LEFT = "left"
    DOWN = "down"
    RIGHT = "right"


@lru_cache(maxsize=None)
def intersection(pos: Position, maze: Maze) -> bool:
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
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        self._reporter: Reporter = Reporter(name)
        self._name: str = name
        self._position: Position = start_position
        self._previous_position: Position | None = None
        self._maze: Maze = maze
        self._sprite_name: str = sprite_name
        self._entity_direction: EntityDirection = entity_direction

    @property
    def name(self) -> str:
        return self._name

    @property
    def position(self) -> Position:
        return self._position

    @property
    def direction(self) -> Direction | None:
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
        if not self._maze.in_bounds(*position):
            raise EntityError(f"Cannot set position to {position!r}")
        self._position = position

    def get_entity_direction(self) -> EntityDirection:
        return self._entity_direction

    def set_entity_direction(self, entity_direction: EntityDirection) -> None:
        self._entity_direction = entity_direction

    @abstractmethod
    def update(self) -> None:
        ...
