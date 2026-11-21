"""Maze package: generation, validation and wall direction helpers.

Public API:
    Maze: The maze grid and its queries.
    MazeFactory: Builds validated mazes for each level.
    MazeGrid: Type alias for a grid of wall bitmasks.
    Cell: Type alias for one grid cell.
    Direction: Wall bit flags (NORTH, EAST, SOUTH, WEST).
    DirectionUtils: Direction constants and helpers.
"""

from .factory import MazeFactory
from .maze import Maze
from .types import MazeGrid, Cell
from .direction import Direction, DirectionUtils


__all__: list[str] = [
    "Maze",
    "MazeFactory",
    "MazeGrid",
    "Cell",
    "Direction",
    "DirectionUtils"
]
