"""Shared utilities: error types and terminal syntax."""

from .syntax import Syntax
from .error import PacmanError, ArgumentError


__all__: list[str] = [
    "Syntax",
    "PacmanError",
    "ArgumentError"
]
