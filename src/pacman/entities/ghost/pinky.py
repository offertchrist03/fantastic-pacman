from .base import Ghost, GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, clamp_target_to_bounds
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
        scheduler: GhostScheduler,
        pacman: Entity,
        sprite_name: str = "pinky",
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
        self.__pacman: Entity = pacman
        self.__last_target: Position | None = None

    def _chase_target(self) -> Position:
        pacman: Position = self.__pacman.position
        pdirection: Direction | None = self.__pacman.direction

        if pdirection is None:
            return pacman

        dx, dy = DirectionUtils.DELTAS[pdirection]
        target_x: int = pacman[0] + dx * 4
        target_y: int = pacman[1] + dy * 4
        target = clamp_target_to_bounds(
            pacman, (target_x, target_y),
            self._maze
        )
        if self.__last_target and self.__last_target == target:
            return pacman

        self.__last_target = target
        return target
