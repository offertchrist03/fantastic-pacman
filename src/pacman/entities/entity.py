from abc import ABC, abstractmethod
from ..maze import Maze
from ..utils import EntityError


type Position = tuple[int, int]


class Entity(ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze
    ) -> None:
        self._position: Position = start_position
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
