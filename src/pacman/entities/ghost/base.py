from collections.abc import Sequence, Iterator
from abc import abstractmethod
from enum import Enum, auto
from .pathfinder import Pathfinder
from ..entity import Entity, Position
from ...maze import Maze


class GhostState(Enum):
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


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
        self._movement: Iterator[Position] | None = None

    @abstractmethod
    def _get_target(self) -> Position:
        ...

    @abstractmethod
    def _move(self) -> None:
        ...

    @property
    def state(self) -> GhostState:
        return self._state
