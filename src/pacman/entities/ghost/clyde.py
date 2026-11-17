from collections import deque
from .base import Ghost, GhostState
from .mode import find_patrol_path
from .scheduler import GhostScheduler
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
        scheduler: GhostScheduler,
        pacman: Entity,
        sprite_name: str = "clyde",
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
        self._fix_path: list[Position] = []
        self.__patrol_path: deque[Position] = deque()
        self.__house_find: bool = False

    def _chase_target(self) -> Position:
        position: Position = self.__pacman.position
        if euclidean_dist(position, self._position) <= 8:
            if self._position != self._house and not self.__house_find:
                return self._house

            self.__house_find = True
            return self._patrol()
        # Clean patrol path on chase mode
        self.__house_find = False
        self.__patrol_path = deque()
        return self.__pacman.position

    def _patrol(self) -> Position:
        if not self.__patrol_path:
            blocked: list[Position] = (
                [self._previous_position] if self._previous_position
                else []
            )
            path: tuple[Position, ...] = find_patrol_path(
                self._position,
                self._maze,
                tuple(blocked)
            )
            self.__patrol_path.extend(path)
        return self.__patrol_path.popleft()

