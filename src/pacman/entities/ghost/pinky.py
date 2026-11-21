"""Pinky, the ghost that ambushes Pac-Man by aiming ahead of him."""

from .base import Ghost
from .scheduler import GhostScheduler
from .pathfinder import Pathfinder, clamp_target_to_bounds, euclidean_dist
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze, Direction, DirectionUtils


RETREAT_STEPS: int = 4


class Pinky(Ghost):
    """Aims four tiles ahead of the direction Pac-Man is moving."""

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
        """Create Pinky.

        Args:
            start_position: Spawn cell, which is also her house.
            maze: Maze she moves in.
            name: Name of the ghost.
            pathfinder: Algorithm used to compute paths.
            scheduler: Shared scheduler that gives the current mode.
            pacman: Entity she hunts.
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
        """Pick Pinky's target.

        If she is heading straight at Pac-Man, her previous cell is
        forgotten so the pathfinder may turn her back. The target is
        then the cell four tiles ahead of Pac-Man's direction, clamped
        to the maze. It is Pac-Man's own cell when he has not moved yet
        or when the target would repeat the previous one.

        Returns:
            The cell to aim for.
        """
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
        """Tell whether Pinky and Pac-Man are heading at each other.

        Both must be moving in opposite directions, with Pac-Man on the
        same row or column, in front of Pinky.

        Returns:
            True if they are head-on, otherwise False (also False when
            either of them has not moved yet).
        """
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
        """Pick a cell to back away from Pac-Man.

        Returns:
            The cell behind Pinky if it is reachable, otherwise the
            neighbour farthest from Pac-Man. Pac-Man's cell if Pinky
            has not moved yet.

        Raises:
            ValueError: If her cell has no reachable neighbour.
        """
        if self.direction is None:
            return self.__pacman.position
        dx, dy = DirectionUtils.DELTAS[self.direction]
        reverse: Position = (
            self.position[0] - dx * RETREAT_STEPS,
            self.position[1] - dy * RETREAT_STEPS
        )

        neighbors: tuple[Position, ...] = self._maze.neighbors(*self.position)
        if reverse in neighbors:
            return reverse

        pacman: Position = self.__pacman.position

        return max(
            neighbors,
            key=lambda pos: euclidean_dist(pos, pacman)
        )
        return clamp_target_to_bounds(self.position, reverse, self._maze)
