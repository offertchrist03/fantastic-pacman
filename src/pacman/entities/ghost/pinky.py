from .base import Ghost, GhostState
from .pathfinder import Pathfinder
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils
from ...utils import EntityError


class Pinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        pacman: Entity,
        sprite_name: str = "default",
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
        self.__pacman: Entity = pacman

    def _get_target(self) -> Position:
        position: Position = self.__pacman.position
        pdirection: Direction | None = self.__pacman.direction

        if pdirection is None:
            return position

        dx, dy = DirectionUtils.DELTAS[pdirection]
        target_x: int = position[0] + dx * 4
        target_y: int = position[1] + dy * 4
        # TODO: Adding an effective target position
        # evaluation for the pathfinder, position inside maze only

        return target_x, target_y
