from .base import Ghost, GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, clamp_target_to_bounds, euclidean_dist
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils
from ...utils import EntityError


RETREAT_STEPS: int = 4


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
        self.__retreat_left: int = 0
        self.__retreat_goal: Position | None = None
        self.__is_retreat: bool = False

    def _is_decision_point(self, target: Position) -> bool:
        if self.__is_retreat:
            self.__is_retreat = False
            return True
        return super()._is_decision_point(target)

    def _chase_target(self) -> Position:
        if self.__retreat_left > 0 and self.__retreat_goal is not None:
            self.__retreat_left -= 1
            return self.__retreat_goal

        if self.__is_facing_pacman():
            self.__retreat_goal = self.__retreat_target()
            self.__retreat_left = RETREAT_STEPS
            self.__is_retreat = True
            self._previous_position = None
            return self.__retreat_goal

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

    def __is_facing_pacman(self) -> bool:
        direction: Direction | None = self.direction
        pdirection: Direction | None = self.__pacman.direction

        if direction is None or pdirection is None:
            return False

        if DirectionUtils.OPPOSITE[direction] != pdirection:
            return False

        dx, dy = DirectionUtils.DELTAS[direction]

        px = self.__pacman.position[0] - self.position[0]
        py = self.__pacman.position[1] - self.position[1]

        return (
            (dx == 0 and px == 0 and py * dy > 0) or
            (dy == 0 and py == 0 and px * dx > 0)
        )

    def __retreat_target(self) -> Position:
        if self.direction is None:
            return self.__pacman.position
        dx, dy = DirectionUtils.DELTAS[self.direction]
        reverse: Position = (
            self.position[0] - dx * RETREAT_STEPS,
            self.position[1] - dy * RETREAT_STEPS
        )

        return clamp_target_to_bounds(self.position, reverse, self._maze)
