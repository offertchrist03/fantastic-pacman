from .base import Ghost, GhostState
from .pathfinder import Pathfinder, euclidean_dist
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils
from ...utils import EntityError


class Clyde(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        pacman: Entity,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        super().__init__(
            start_position,
            maze,
            name,
            pathfinder,
            sprite_name,
            entity_direction
        )
        self.__pacman: Entity = pacman

    def _chase_target(self) -> Position:
        position: Position  = self.__pacman.position
        d: float = euclidean_dist(position, self._position)
        if d <= 8:
            return self._house
        return self.__pacman.position
