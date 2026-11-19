from .base import Ghost, GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, clamp_target_to_bounds, euclidean_dist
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
        if self.__is_facing_pacman():
            self._previous_position = None
            self.__retreat_target()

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
            self.position[0] - dx,
            self.position[1] - dy
        )

        neighbors: tuple[Position, ...] = self._maze.neighbors(*self.position) 
        if reverse in neighbors:
            return reverse

        pacman: Position = self.__pacman.position

        return max(
            neighbors,
            key=lambda pos: euclidean_dist(pos, pacman)
        )
