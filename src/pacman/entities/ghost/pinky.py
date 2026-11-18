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

    def _chase_target(self) -> Position:
        position: Position = self.__pacman.position
        pdirection: Direction | None = self.__pacman.direction

        if pdirection is None:
            return position

        dx, dy = DirectionUtils.DELTAS[pdirection]
        target_x: int = position[0] + dx * 4
        target_y: int = position[1] + dy * 4
        target = clamp_target_to_bounds(
            position, (target_x, target_y),
            self._maze
        )

        return target
