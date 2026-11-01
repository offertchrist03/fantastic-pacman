from collections.abc import Sequence
from .ghost import Ghost
from .pathfinder import Pathfinder
from ..entity import Entity, Position, intersection
from ...maze import Maze


class Blinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        targets: Sequence[Entity],
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze, targets, pathfinder)

    def update(self) -> None:
        ...

    def __decision(self) -> None:
        ...
