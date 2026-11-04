from enum import Enum
from abc import ABC, abstractmethod
from ..maze import Maze


type Position = tuple[int, int]

class EntityDirection(Enum):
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
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        self._position: Position = start_position
        self._maze: Maze = maze
        self._sprite_name: str = sprite_name
        self._entity_direction: EntityDirection = entity_direction

    def get_position(self) -> Position:
        return self._position

    def set_position(self, pos: Position) -> None:
        self._position = pos

    def get_entity_direction(self) -> EntityDirection:
        return self._entity_direction

    def set_entity_direction(self, entity_direction: EntityDirection) -> None:
        self._entity_direction = entity_direction

    @abstractmethod
    def update(self) -> None:
        ...
