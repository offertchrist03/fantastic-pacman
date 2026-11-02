from collections.abc import Sequence
from .ghost import Ghost, GhostState
from .pathfinder import Pathfinder
from ..entity import Entity, Position, intersection
from ...maze import Maze
from ...utils import EntityError


class Blinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        targets: Sequence[Entity],
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze, targets, pathfinder)
        if len(targets) != 1:
            raise EntityError(f"Blinky must only target Pacman")
        self._targets: Entity = targets[0]

    def get_target(self) -> Position:
        return self._targets.position

    def update(self) -> None:
        ...

    def __next_position(self) -> None:
        ...
