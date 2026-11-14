from collections.abc import Sequence
from abc import ABC, abstractmethod
from enum import Enum, auto
from collections import deque
from random import choice
from .pathfinder import Pathfinder
from ..entity import (
    Entity, Position, intersection, EntityDirection,
    nearest_open_cell
)
from ...maze import Maze, Direction, DirectionUtils
from ...utils.error import AlgoError, EntityError


class GhostState(Enum):
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


def find_patrol_path(pos: Position, maze: Maze) -> tuple[Position, ...]:
    possible: list[Position] = []
    for direction, delta in DirectionUtils.DELTAS.items():
        if not maze.has_wall(*pos, direction) and not maze.is_solid(*pos):
            nx, ny = pos[0] + delta[0], pos[1] + delta[1]
            possible.append((nx, ny))
    return tuple(possible)


class Ghost(Entity, ABC):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP,
    ) -> None:
        super().__init__(start_position, maze, name, sprite_name, entity_direction)
        self._house: Position = start_position
        self._state: GhostState = GhostState.CHASE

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

    def set_blocked(self, cells: set[Position]) -> None:
        self._blocked = cells

    def frighten(self) -> None:
        self._state = GhostState.FRIGHTENED
        direction: Direction | None = self.direction
        if direction is not None:
            opp: Direction = DirectionUtils.OPPOSITE[direction]
            dx, dy = DirectionUtils.DELTAS[direction]
            nx, ny = self._position[0] + dx, self._position[1] + dy
            if self._maze.in_bounds(nx, ny):
                self._position = nx, ny
        self._planned_target = None
        self._movement = deque()

    def calm(self) -> None:
        if self._state is GhostState.FRIGHTENED:
            self._state = GhostState.SCATTER
            self._movement.clear()

    def eaten(self) -> None:
        self._state = GhostState.EATEN
        path: list[Position] = self._pathfinder.find_path(
            self._maze,
            self._position,
            self._house
        )
        self._movement = deque(path)

    def reset(self) -> None:
        self._position = self._house
        self._previous_position = None
        self._movement.clear()

    def update(self) -> None:
        if self._state == GhostState.FRIGHTENED:
            self._frightened()
            return

        if self._state == GhostState.EATEN and self._position == self._house:
            self._state = GhostState.SCATTER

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
        # Do not turn back unless it is a dead end.
        ahead = [c for c in options if c != self._previous_position]
        choices = ahead or options
        if not choices:
            return          # boxed in by other ghosts: wait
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
            self._reporter.error(e)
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
