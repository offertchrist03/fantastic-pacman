"""Clyde, the ghost that chases from afar but loses nerve up close."""

from collections import deque
from .base import Ghost
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, euclidean_dist, find_patrol_path
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze


class Clyde(Ghost):
    """Chases Pac-Man when far away, backs off to patrol when close."""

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
        """Create Clyde.

        Args:
            start_position: Spawn cell, which is also his house.
            maze: Maze he moves in.
            name: Name of the ghost.
            pathfinder: Algorithm used to compute paths.
            scheduler: Shared scheduler that gives the current mode.
            pacman: Entity he hunts.
            sprite_name: Name of the sprite to draw.
            entity_direction: Initial facing of the sprite.
        """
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
        """Pick Clyde's target.

        Farther than 8 tiles (Euclidean) from Pac-Man, he aims at
        Pac-Man. Closer than that, he first goes back to his house,
        then patrols around.

        Returns:
            The cell to aim for.
        """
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
        """Give the next cell of Clyde's patrol.

        When the stored patrol path is empty, a new one is computed from
        his current cell, avoiding the cell he just left.

        Returns:
            The next patrol cell.
        """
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
