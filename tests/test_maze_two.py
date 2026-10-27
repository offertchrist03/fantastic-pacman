import pytest

from pacman.maze import Maze
from pacman.maze.direction import Direction
from pacman.maze.validation import validate_grid
from pacman.utils import MazeError


@pytest.fixture
def maze() -> Maze:
    return Maze([
        [0b1001, 0b1111],
        [0b0000, 0b0010],
    ])


@pytest.mark.parametrize("grid", [
    [],
    [[]],
    [[], []],
    [[0], [0, 1]],
])
def test_rejects_invalid_grid_shape(
    grid: list[list[int]],
) -> None:
    with pytest.raises(MazeError):
        validate_grid(grid)


@pytest.mark.parametrize("cell", [-1, 0x10, 0x11, 0xFF])
def test_rejects_invalid_cell_mask(cell: int) -> None:
    with pytest.raises(MazeError):
        validate_grid([[cell]])


def test_accepts_valid_masks() -> None:
    maze = Maze([[0x0, 0x5, 0xA, 0xF]])

    assert maze.width == 4
    assert maze.height == 1


def test_dimensions(maze: Maze) -> None:
    assert maze.width == 2
    assert maze.height == 2


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        (0, 0, True),
        (1, 0, True),
        (0, 1, True),
        (1, 1, True),
        (-1, 0, False),
        (0, -1, False),
        (2, 0, False),
        (0, 2, False),
    ],
)
def test_in_bounds(
    maze: Maze,
    x: int,
    y: int,
    expected: bool,
) -> None:
    assert maze.in_bounds(x, y) is expected


def test_has_wall(maze: Maze) -> None:
    assert maze.has_wall(0, 0, Direction.NORTH)
    assert maze.has_wall(0, 0, Direction.WEST)
    assert not maze.has_wall(0, 0, Direction.EAST)
    assert not maze.has_wall(0, 0, Direction.SOUTH)


def test_is_solid(maze: Maze) -> None:
    assert maze.is_solid(1, 0)
    assert not maze.is_solid(0, 0)
    assert not maze.is_solid(0, 1)
    assert not maze.is_solid(1, 1)


def test_neighbors(maze: Maze) -> None:
    assert maze.neighbors(0, 0) == [(1, 0), (0, 1)]
    assert maze.neighbors(1, 0) == []
    assert set(maze.neighbors(0, 1)) == {(1, 1), (0, 0)}


def test_open_cells(maze: Maze) -> None:
    assert maze.open_cells() == [
        (0, 0),
        (0, 1),
        (1, 1),
    ]


def test_maze_is_independent_of_input_grid() -> None:
    grid = [[0b0001]]
    maze = Maze(grid)

    grid[0][0] = 0

    assert maze.has_wall(0, 0, Direction.NORTH)
