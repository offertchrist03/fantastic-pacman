from .base import Ghost, GhostState
from .pathfinder import Pathfinder
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze
from ...utils import EntityError


class Blinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        pacman: Entity,
        sprite_name: str = "blinky",
        entity_direction: EntityDirection = EntityDirection.UP,
    ) -> None:
        super().__init__(
            start_position,
            maze,
            name,
            pathfinder,
            sprite_name,
            entity_direction
        )
        self._state = GhostState.CHASE
        self.__pacman: Entity = pacman

    def _chase_target(self) -> Position:
        return self.__pacman.position
