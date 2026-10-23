from typing import Protocol

type MazeGrid = list[list[int]]


class MazeGeneratorFunc(Protocol):
    def __call__(
        self,
        *,
        size: tuple[int, int],
        seed: int | None
    ) -> MazeGrid:
        ...
