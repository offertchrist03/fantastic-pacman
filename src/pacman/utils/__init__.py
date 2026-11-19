"""Shared utilities: error types and terminal syntax."""

from .syntax import Syntax
from .error import (
    PacmanError,
    ArgumentError,
    ParserError,
    MazeError,
    EntityError,
    AlgoError
)
from .constant import (
    PACMAN_ASCII_RAW, GHOST_ASCII_RAW,
    DEFAULT_CONFIG, FIRST_LEVEL_SEED)


__all__: list[str] = [
    "Syntax",
    "PacmanError",
    "ArgumentError",
    "ParserError",
    "MazeError",
    "EntityError",
    "AlgoError",
    "PACMAN_ASCII_RAW",
    "GHOST_ASCII_RAW",
    "DEFAULT_CONFIG",
    "FIRST_LEVEL_SEED"
]
