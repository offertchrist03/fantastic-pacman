from enum import Enum
from abc import ABC, abstractmethod
from ..maze import Maze


type Position = tuple[int, int]

class Direction(Enum):
    UP = "up"
    LEFT = "left"
    DOWN = "down"
    RIGHT = "right"


class Entity(ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        sprite_name: str = "default",
        direction: Direction = Direction.UP
    ) -> None:
        self._position: Position = start_position
        self._maze: Maze = maze
        self._sprite_name: str = sprite_name
        self._direction: Direction = direction

    def get_position(self) -> Position:
        return self._position

    def set_position(self, pos: Position) -> None:
        self._position = pos

    def get_direction(self) -> Direction:
        return self._direction

    def set_direction(self, direction: Direction) -> None:
        self._direction = direction

    @abstractmethod
    def update(self) -> None:
        ...
