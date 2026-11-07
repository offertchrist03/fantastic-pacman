import random
from abc import ABC, abstractmethod
from enum import Enum, auto
from collections import deque
from .pathfinder import Pathfinder
from ..entity import (
    Entity, Position, intersection, EntityDirection, nearest_open_cell
)
from ...maze import Maze
from ...utils.error import AlgoError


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
        self._state: GhostState = GhostState.SCATTER
        # State to go back to when FRIGHTENED ends (saved in frighten()).
        self._normal_state: GhostState = GhostState.SCATTER

        self._pathfinder: Pathfinder = pathfinder
        self._movement: deque[Position] = deque()
        self._planned_target: Position | None = None
        self._rng: random.Random = random.Random()
        # Cells claimed by the OTHER ghosts (set by the game before each
        # step). A ghost never plans, wanders or moves into one of them,
        # so two ghosts can never share a cell.
        self._blocked: set[Position] = set()

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    @property
    def state(self) -> GhostState:
        return self._state

    @property
    def house(self) -> Position:
        return self._house

    def set_blocked(self, cells: set[Position]) -> None:
        """Tell the ghost which cells other ghosts occupy right now."""
        self._blocked = cells

    def frighten(self) -> None:
        """Power pellet eaten: become edible and wander randomly."""
        if self._state is not GhostState.FRIGHTENED:
            self._normal_state = self._state
            self._state = GhostState.FRIGHTENED
            self._clear_plan()

    def calm(self) -> None:
        """Power ended: resume the behaviour we had before."""
        if self._state is GhostState.FRIGHTENED:
            self._state = self._normal_state
            self._clear_plan()

    def reset(self) -> None:
        """Back to the house (after being eaten / Pac-Man lost a life)."""
        self.calm()
        self._position = self._house
        self._previous_position = None
        self._clear_plan()

    def _clear_plan(self) -> None:
        self._movement.clear()
        self._planned_target = None

    # ------------------------------------------------------------------
    # One step
    # ------------------------------------------------------------------

    def update(self) -> None:
        # Frightened ghosts do not hunt: they pick a random way out of
        # each cell (like the original game).
        if self._state is GhostState.FRIGHTENED:
            self._wander()
            return

        target = self._sanitize(self._get_target())
        if self._is_decision_point(target):
            self._update_path(target)
        self._move()

    @abstractmethod
    def _get_target(self) -> Position:
        ...

    def _sanitize(self, target: Position) -> Position:
        """Make a target usable by the pathfinder.

        Targets like "4 cells ahead of Pac-Man" can leave the maze or
        land in a solid block. Snap them to the nearest open cell
        instead of letting the pathfinder raise on every tick.
        """
        if (
            self._maze.in_bounds(*target)
            and not self._maze.is_solid(*target)
        ):
            return target
        return nearest_open_cell(self._maze, target)

    def _wander(self) -> None:
        options = [
            c for c in self._maze.neighbors(*self.position)
            if c not in self._blocked
        ]
        # Do not turn back unless it is a dead end.
        ahead = [c for c in options if c != self._previous_position]
        choices = ahead or options
        if not choices:
            return          # boxed in by other ghosts: wait
        self._clear_plan()
        self._previous_position = self.position
        self._position = self._rng.choice(choices)

    def _move(self) -> None:
        if not self._movement:
            return
        if self._movement[0] in self._blocked:
            # Another ghost stands (or is gliding) there: do not enter it.
            # Forget the plan so the next step routes around it.
            self._clear_plan()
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

    def _update_path(self, target: Position) -> None:
        # Forbidden cells: where we just came from (no U-turn) + the cells
        # claimed by other ghosts.
        invalid_move: set[Position] = set(self._blocked)
        if self._previous_position is not None:
            invalid_move.add(self._previous_position)
        path: list[Position] = []
        try:
            path = self._pathfinder.find_path(
                self._maze,
                self.position,
                target,
                invalid_move
            )
        except AlgoError:
            # Expected in a dead end: the only way out is the cell we
            # came from. Retry allowing the U-turn (other ghosts stay
            # forbidden).
            try:
                path = self._pathfinder.find_path(
                    self._maze,
                    self.position,
                    target,
                    set(self._blocked),
                )
            except AlgoError as e:
                # No path: stand still this tick instead of crashing the
                # game loop. Being boxed in by ghosts is normal (silent);
                # without ghosts in the way it is a real error (logged).
                if not self._blocked:
                    self._reporter.error(e)
                self._clear_plan()
                return

        self._movement = deque(path[1:])
        self._planned_target = target
