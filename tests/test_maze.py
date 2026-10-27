
import pytest

from pacman.maze import Maze
from pacman.maze.direction import Direction, DirectionUtils


MAZE_STR: list[str] = [
    "BD513B915551393D1539153",
    "C396A86C3D52C6C3AD42C3A",
    "BAABAE956952D396851456A",
    "AC6AC56B943C16A96BC397A",
    "83905392C3C3E96C147AA96",
    "AC68386816BC5693A95406B",
    "A9568692C38513AC6AD5452",
    "EA97C16C3AC7AEC3945553E",
    "96C13A93AC53C55285397C3",
    "A93AC6AA87FAFFFA83AC17A",
    "AAAE956AEFB857FAEAA9292",
    "86C54116FD42FFFA96AAEAA",
    "AD1396EFFFFAFD52ABC296A",
    "C56AC55513FAFFFC443AC3A",
    "B93A93956C7C3955516A96A",
    "86C46EA951396C557852ABA",
    "C11793C692AA915554546AA",
    "96A96C55682AEC3D515512A",
    "856C53B916AC53A914396AA",
    "A9157AC6C3C39686C3AC3EA",
    "86E956953C502D4396C3C56",
    "A95693C3C53EC53EC53C553",
    "EC556C5457C55545556D556",
]


@pytest.fixture
def maze() -> Maze:
    grid = [
        [int(char, 16) for char in row]
        for row in MAZE_STR
    ]
    return Maze(grid)


def test_dimensions(maze: Maze) -> None:
    assert maze.height == 23
    assert maze.width == 23


def test_all_cells_have_valid_masks(maze: Maze) -> None:
    for y, row in enumerate(MAZE_STR):
        for x, char in enumerate(row):
            assert DirectionUtils.is_valid_mask(
                int(char, 16)
            ), f"Invalid mask at ({x}, {y}): {char}"


def test_bounds(maze: Maze) -> None:
    assert maze.in_bounds(0, 0)
    assert maze.in_bounds(19, 14)

    assert not maze.in_bounds(-1, 0)
    assert not maze.in_bounds(0, -1)
    assert not maze.in_bounds(100, 0)
    assert not maze.in_bounds(0, 100)


def test_wall_queries_match_encoded_bits(maze: Maze) -> None:
    for y, row in enumerate(MAZE_STR):
        for x, char in enumerate(row):
            cell = int(char, 16)

            for direction in DirectionUtils.DELTAS:
                expected = bool(cell & direction)
                assert maze.has_wall(x, y, direction) == expected


def test_solid_cells_match_full_mask(maze: Maze) -> None:
    for y, row in enumerate(MAZE_STR):
        for x, char in enumerate(row):
            expected = int(char, 16) == int(DirectionUtils.ALL)
            assert maze.is_solid(x, y) == expected


def test_neighbors_match_wall_encoding(maze: Maze) -> None:
    for y, row in enumerate(MAZE_STR):
        for x, char in enumerate(row):
            cell = int(char, 16)
            expected = set()

            for direction, (dx, dy) in DirectionUtils.DELTAS.items():
                nx, ny = x + dx, y + dy

                if (
                    maze.in_bounds(nx, ny)
                    and not (cell & direction)
                ):
                    expected.add((nx, ny))

            assert set(maze.neighbors(x, y)) == expected, (
                f"Incorrect neighbors at ({x}, {y}), "
                f"cell={char}"
            )


def test_open_cells_match_grid(maze: Maze) -> None:
    expected = {
        (x, y)
        for y, row in enumerate(MAZE_STR)
        for x, char in enumerate(row)
        if int(char, 16) != int(DirectionUtils.ALL)
    }

    assert set(maze.open_cells()) == expected


def test_open_cells_have_no_duplicates(maze: Maze) -> None:
    cells = maze.open_cells()
    assert len(cells) == len(set(cells))


def test_input_grid_is_copied() -> None:
    grid = [[int(char, 16) for char in MAZE_STR[0]]]
    maze = Maze(grid)

    original_value = grid[0][0]
    grid[0][0] = 0

    assert maze.has_wall(0, 0, Direction.NORTH) == bool(
        original_value & Direction.NORTH
    )
