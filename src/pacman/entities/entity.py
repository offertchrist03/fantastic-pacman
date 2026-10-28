from abc import ABC, abstractmethod
from ..maze import Maze


type Position = tuple[int, int]


class Entity(ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze
    ) -> None:
        self._position: Position = start_position
        self._maze: Maze = maze

    def get_position(self) -> Position:
        return self._position

    def set_position(self, pos: Position) -> None:
        self._position = pos

    @abstractmethod
    def update(self) -> None:
        ...
