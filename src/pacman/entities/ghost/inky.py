from collections import deque
from .base import Ghost, GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, euclidean_dist
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils
from ...utils import EntityError


class Inky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        scheduler: GhostScheduler,
        pacman: Entity,
        blinky: Entity,
        sprite_name: str = "blinky",
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        super().__init__(
            start_position,
            maze,
            name,
            pathfinder,
            scheduler,
            sprite_name,
            entity_direction
        )
        self._state = GhostState.CHASE
        self.__pacman: Entity = pacman
        self.__blinky: Entity = blinky

    def _chase_target(self) -> Position:
        return self.__pacman.position
