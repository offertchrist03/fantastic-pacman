from collections.abc import Sequence
from abc import abstractmethod
from enum import Enum
from .pathfinder import Pathfinder
from ..entity import Entity, Position
from ...maze import Maze


class GhostState(Enum):
    SCATTER = 0
    CHASE = 1
    FRIGHTENED = 2
    EATEN = 3


class Ghost(Entity):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        targets: Sequence[Entity],
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze)
        self._house: Position = start_position
        self._pathfinder: Pathfinder = pathfinder
        self._state: GhostState = GhostState.SCATTER

    @abstractmethod
    def get_target(self) -> Position:
        ...

    @property
    def state(self) -> GhostState:
        return self._state
