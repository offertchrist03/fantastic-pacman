from collections.abc import Sequence
from abc import ABC, abstractmethod
from enum import Enum, auto
from collections import deque
from random import choice
from .mode import GhostState
from .pathfinder import Pathfinder, find_patrol_path
from .scheduler import GhostScheduler
from ..entity import (
    Entity, Position, intersection, EntityDirection,
    nearest_open_cell
)
from ...maze import Maze, Direction, DirectionUtils
from ...utils.error import AlgoError, EntityError


class Ghost(Entity, ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        scheduler: GhostScheduler,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP,
    ) -> None:
        super().__init__(start_position, maze, name, sprite_name, entity_direction)
        self._house: Position = start_position
        self._scheduler: GhostScheduler = scheduler
        self._state: GhostState = self._scheduler.mode

        self._pathfinder: Pathfinder = pathfinder
        self._movement: deque[Position] = deque()

        self._blocked: set[Position] = set()

        self._patrol_path: tuple[Position, ...] = find_patrol_path(
            self._house, self._maze
        )
        self._patrol_index: int = 0

    @abstractmethod
    def _chase_target(self) -> Position:
        ...

    @property
    def state(self) -> GhostState:
        return self._state

    @property
    def house(self) -> Position:
        """Spawn / return cell for this ghost."""
        return self._house

    def _sync_mode(self) -> None:
        if self._state in (GhostState.EATEN, GhostState.FRIGHTENED):
            return
        mode: GhostState = self._scheduler.mode
        if mode is self._state:
            return

        self._state = mode
        self._movement.clear()
        self._planned_target = None

    def set_blocked(self, cells: set[Position]) -> None:
        self._blocked = cells

    def frighten(self) -> None:
        """Make the ghost edible (ignored while it is an EATEN eye)."""
        if self._state is GhostState.EATEN:
            return
        self._state = GhostState.FRIGHTENED
        self._planned_target = None
        self._movement.clear()

    def calm(self) -> None:
        if self._state is GhostState.FRIGHTENED:
            self._state = self._scheduler.mode
            self._planned_target = None
            self._movement.clear()

    def eaten(self) -> None:
        """Enter EATEN state and path straight back to the house (eyes)."""
        self._state = GhostState.EATEN
        self._plan_home()

    def _plan_home(self) -> None:
        """(Re)compute the way back to the house for an EATEN ghost.

        If no usable path exists (pathfinder error or empty path while
        the ghost is not home), snap to the house: an eaten ghost must
        always end up home, otherwise it is stranded forever.
        """
        self._planned_target = self._house
        if self._position == self._house:
            self._movement.clear()
            return
        try:
            path: list[Position] = self._pathfinder.find_path(
                self._maze, self._position, self._house
            )
        except AlgoError as e:
            self._reporter.warning(str(e))
            path = []
        self._movement = deque(path[1:])
        if not self._movement:
            self._previous_position = None
            self._position = self._house

    def release(self) -> None:
        """Leave the house after the respawn cooldown ends."""
        if self._state is GhostState.EATEN:
            self._state = self._scheduler.mode
            self._movement.clear()
            self._planned_target = None

    def reset(self) -> None:
        self._state = self._scheduler.mode
        self._position = self._house
        self._previous_position = None
        self._movement.clear()

    def update(self) -> None:
        self._sync_mode()

        if self._state == GhostState.FRIGHTENED:
            self._frightened()
            return

        if self._state == GhostState.EATEN:
            # Keep moving toward the house. Stay in EATEN once there so the
            # game layer can apply the respawn cooldown and only then call
            # release(). Classic behaviour: eyes go home, then wait.
            if self._position != self._house:
                if not self._movement:
                    self._plan_home()   # path lost or exhausted early
                self._move()
            return

        target = self._sanitize_target(self._get_target())
        if self._is_decision_point(target):
            self._update_path(target)
        self._move()

    def _sanitize_target(self, target: Position) -> Position:
        if self._maze.in_bounds(*target) and not self._maze.is_solid(*target):
            return target

        target = nearest_open_cell(self._maze, target)
        return target

    def _frightened(self) -> None:
        options = [
            c for c in self._maze.neighbors(*self.position)
            if c not in self._blocked
        ]
        ahead = [c for c in options if c != self._previous_position]
        choices = ahead or options
        if not choices:
            return
        self._movement.clear()
        self._previous_position = self.position
        self._position = choice(choices)

    def _update_path(self, target: Position) -> None:
        invalid_move: set[Position] = (
            {self._previous_position}
            if self._previous_position is not None
            else set()
        )
        invalid_move.update(self._blocked)
        path: list[Position] = []
        try:
            path = self._pathfinder.find_path(
                self._maze,
                self.position,
                target,
                invalid_move
            )
        except AlgoError as e:
            self._reporter.warning(str(e))
            path = self._pathfinder.find_path(
                self._maze,
                self.position,
                target,
            )

        self._movement = deque(path[1:])
        self._planned_target = target

    def _move(self) -> None:
        if not self._movement:
            return

        self._previous_position = self.position
        self._position = self._movement.popleft()
        # Keep facing in sync with the step (used by eyeball sprites).
        dx = self._position[0] - self._previous_position[0]
        dy = self._position[1] - self._previous_position[1]
        if dx == 1:
            self._entity_direction = EntityDirection.RIGHT
        elif dx == -1:
            self._entity_direction = EntityDirection.LEFT
        elif dy == 1:
            self._entity_direction = EntityDirection.DOWN
        elif dy == -1:
            self._entity_direction = EntityDirection.UP

    def _is_decision_point(self, target: Position) -> bool:
        if not self._movement:
            return True
        if self._planned_target is None:
            return True
        if intersection(self.position, self._maze):
            return target != self._planned_target
        return False

    def _get_target(self) -> Position:
        if self._state == GhostState.SCATTER:
            return self._patrol_target()
        if self._state == GhostState.EATEN:
            return self._house
        return self._chase_target()

    def _patrol_target(self) -> Position:
        if self._position == self._patrol_path[self._patrol_index]:
            self._patrol_index = (self._patrol_index + 1) % len(self._patrol_path)
        return self._patrol_path[self._patrol_index]

    def _random_target(self) -> Position:
        return choice(self._maze.open_cells())
