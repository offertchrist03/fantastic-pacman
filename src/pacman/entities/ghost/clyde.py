from .base import Ghost, GhostState
from .pathfinder import Pathfinder, clamp_target_to_bounds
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

    def _get_target(self) -> Position:
        # Chase pacman
        # If close than 8 cell, target is self._house
        return 0, 0
