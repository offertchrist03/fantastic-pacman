from typing import Protocol

type MazeGrid = tuple[tuple[int, ...], ...]
type Cell = tuple[int, int]


class MazeGeneratorFunc(Protocol):
    def __call__(
        self,
        *,
        size: tuple[int, int],
        seed: int | None
    ) -> list[list[int]]:
        ...
