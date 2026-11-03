from collections.abc import Sequence
from .base import Ghost, GhostState
from .pathfinder import Pathfinder
from ..entity import Entity, Position, intersection
from ...maze import Maze
from ...utils import EntityError


class Blinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pacman: Entity,
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze, name, pathfinder)
        self._state = GhostState.CHASE
        self.__pacman: Entity = pacman

    def _get_target(self) -> Position:
        return self.__pacman.position
