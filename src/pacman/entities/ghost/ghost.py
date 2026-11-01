from collections.abc import Sequence
from abc import abstractmethod
from .pathfinder import Pathfinder
from ..entity import Entity, Position
from ...maze import Maze


class Ghost(Entity):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        targets: Sequence[Entity],
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze)
        self._pathfinder: Pathfinder = pathfinder
        self._target: Sequence[Entity] = targets

    @abstractmethod
    def get_target(self) -> Position:
        ...
