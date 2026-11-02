from collections.abc import Sequence
from .ghost import Ghost, GhostState
from .pathfinder import Pathfinder
from ..entity import Entity, Position, intersection
from ...maze import Maze
from ...utils import EntityError


class Blinky(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        targets: Sequence[Entity],
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze, targets, pathfinder)
        if len(targets) != 1:
            raise EntityError(f"Blinky must only target Pacman")
        self._targets: Entity = targets[0]
        self._state = GhostState.CHASE
        self.__update_path()

    def _get_target(self) -> Position:
        if self._state is GhostState.SCATTER:
            return self._house
        if self._state is GhostState.CHASE:
            return self._targets.position
        return self._targets.position

    def _move(self) -> None:
        try:
            next_position = next(self._movement)

        except StopIteration:
            self._movement = iter([])
            return
        self._previous_position = self.position
        self._position = next_position

    def update(self) -> None:
        if self._movement or intersection(self.position, self._maze):
            self.__update_path()
        self._move()

    def __update_path(self) -> None:
        path = self._pathfinder.find_path(
            self._maze,
            self.position,
            self._get_target()
        )
        self._movement = iter(path[1:])
