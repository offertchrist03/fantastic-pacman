from collections.abc import Sequence
from abc import ABC, abstractmethod
from enum import Enum, auto
from collections import deque
from .pathfinder import Pathfinder
from ..entity import (
    Entity, Position, intersection, EntityDirection,
    nearest_open_cell
)
from ...maze import Maze
from ...utils.error import AlgoError, EntityError


class GhostState(Enum):
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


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
        self._planned_target: Position | None = None

        self._blocked_position: set[Position] = set()

    @abstractmethod
    def _chase_target(self) -> Position:
        ...

    @property
    def state(self) -> GhostState:
        return self._state

    def frighten(self) -> None:
        self._state = GhostState.FRIGHTENED

    def calm(self) -> None:
        self._state = GhostState.CHASE

    def eaten(self) -> None:
        self._state = GhostState.EATEN

    def reset(self) -> None:
        self._position = self._house
        self._previous_position = None
        self._movement = deque()

    def update(self) -> None:
        target = self._sanitize_target(self._get_target())
        if self._is_decision_point(target):
            self._update_path(target)
        self._move()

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

    def _sanitize_target(self, target: Position) -> Position:
        if self._maze.in_bounds(*target) and not self._maze.is_solid(*target):
            return target

        target = nearest_open_cell(self._maze, target)
        return target

    def _update_path(self, target: Position) -> None:
        invalid_move: set[Position] = (
            {self._previous_position}
            if self._previous_position is not None
            else set()
        )
        invalid_move.update(self._blocked_position)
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

    def _get_target(self) -> Position:
        if self._state == GhostState.SCATTER:
            # TODO: Adding a position calculation on scatter mode
            return self._house
        if self._state == GhostState.EATEN:
            return self._house
        return self._chase_target()
