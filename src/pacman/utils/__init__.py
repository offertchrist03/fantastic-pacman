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


__all__: list[str] = [
    "Syntax",
    "PacmanError",
    "ArgumentError",
    "ParserError",
    "MazeError",
    "EntityError",
    "AlgoError"
]
