from collections import deque
from .base import Ghost, GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, euclidean_dist, clamp_target_to_bounds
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
        self.__last_target: Position | None = None

    def _chase_target(self) -> Position:
        pacman: Position = self.__pacman.position
        blinky: Position = self.__blinky.position

        pacman_direction: Direction | None = self.__pacman.direction
        if pacman_direction is None:
            dx, dy = 0, 0
        else:
            dx, dy = DirectionUtils.DELTAS[pacman_direction]
        ahead: Position = pacman[0] + dx * 2, pacman[1] + dy * 2
        vector: Position = ahead[0] - blinky[0], ahead[1] - blinky[1]

        raw_target: Position = (blinky[0] + 2 * vector[0]), (blinky[1] + 2 * vector[1])
        target: Position = clamp_target_to_bounds(
            blinky,
            raw_target,
            self._maze
        )
        if self.__last_target and self.__last_target == target:
            return pacman

        self.__last_target = target

        return target
