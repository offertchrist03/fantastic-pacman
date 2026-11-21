"""Inky, the ghost that aims using Blinky's position."""

from .base import Ghost
from .mode import GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, clamp_target_to_bounds
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils


class Inky(Ghost):
    """Aims at a point computed from Pac-Man's and Blinky's positions."""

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
        """Create Inky, starting in the CHASE state.

        Args:
            start_position: Spawn cell, which is also his house.
            maze: Maze he moves in.
            name: Name of the ghost.
            pathfinder: Algorithm used to compute paths.
            scheduler: Shared scheduler that gives the current mode.
            pacman: Entity he hunts.
            blinky: Blinky, whose position is used to compute the
                target.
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
        self._state = GhostState.CHASE
        self.__pacman: Entity = pacman
        self.__blinky: Entity = blinky
        self.__last_target: Position | None = None

    def _chase_target(self) -> Position:
        """Pick Inky's target.

        Takes the cell two steps ahead of Pac-Man, draws the vector from
        Blinky to it, and doubles that vector from Blinky. The result
        is clamped to the maze. If it equals the previous target, Inky
        aims straight at Pac-Man instead.

        Returns:
            The cell to aim for.
        """
        pacman: Position = self.__pacman.position
        blinky: Position = self.__blinky.position

        pacman_direction: Direction | None = self.__pacman.direction
        if pacman_direction is None:
            dx, dy = 0, 0
        else:
            dx, dy = DirectionUtils.DELTAS[pacman_direction]
        ahead: Position = pacman[0] + dx * 2, pacman[1] + dy * 2
        vector: Position = ahead[0] - blinky[0], ahead[1] - blinky[1]

        raw_target: Position = (
            (blinky[0] + 2 * vector[0]), (blinky[1] + 2 * vector[1])
        )
        target: Position = clamp_target_to_bounds(
            blinky,
            raw_target,
            self._maze
        )
        if self.__last_target and self.__last_target == target:
            return pacman

        self.__last_target = target

        return target
