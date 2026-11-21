"""Blinky, the ghost that chases Pac-Man directly."""

from .base import Ghost
from .mode import GhostState
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze


class Blinky(Ghost):
    """Chases Pac-Man: his target is Pac-Man's current cell."""

    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        scheduler: GhostScheduler,
        pacman: Entity,
        sprite_name: str = "blinky",
        entity_direction: EntityDirection = EntityDirection.UP
    ) -> None:
        """Create Blinky, starting in the CHASE state.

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
        self._state = GhostState.CHASE
        self.__pacman: Entity = pacman

    def _chase_target(self) -> Position:
        """Aim straight at Pac-Man.

        Returns:
            Pac-Man's current cell.
        """
        return self.__pacman.position
