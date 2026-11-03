"""Shared utilities: error types and terminal syntax."""

from .syntax import Syntax
from .error import (
    PacmanError,
    ArgumentError,
    ParserError,
    MazeError
)
from .constant import PACMAN_ASCII_RAW, GHOST_ASCII_RAW


__all__: list[str] = [
    "Syntax",
    "PacmanError",
    "ArgumentError",
    "ParserError",
    "MazeError",
    "PACMAN_ASCII_RAW",
    "GHOST_ASCII_RAW"
]
