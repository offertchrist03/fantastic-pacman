from abc import ABC, abstractmethod
from ..cli import Reporter
from ..maze import Maze
from ..utils import EntityError
from functools import lru_cache


type Position = tuple[int, int]


@lru_cache(maxsize=None)
def intersection(pos: Position, maze: Maze) -> bool:
    if not maze.in_bounds(*pos):
        return False
    neighbors: tuple[Position, ...] = maze.neighbors(*pos)
    if len(neighbors) > 2:
        return True
    return False


class Entity(ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str
    ) -> None:
        self._reporter: Reporter = Reporter(name)
        self._position: Position = start_position
        self._previous_position = start_position
        self._maze: Maze = maze

    @property
    def position(self) -> Position:
        return self._position

    def set_position(self, position: Position) -> None:
        if not self._maze.in_bounds(*position):
            raise EntityError(f"Cannot set position to {position!r}")
        self._position = position

    @abstractmethod
    def update(self) -> None:
        ...
