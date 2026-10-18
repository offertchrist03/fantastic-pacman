"""Validate command-line argument and parse its content."""

import sys
from ..utils import ArgumentError
from pathlib import Path
from .reporter import Reporter
from typing import Any


def validate_argument() -> Path:
    """Check the number of argument and validate it as a file."""
    if (len(sys.argv) != 2):
        raise ArgumentError("Invalid number of argument")

    path: Path = Path(sys.argv[1])
    if not path.is_file():
        raise ArgumentError("The give argument is not a valid file or path")

    return (path)


class Parser:

    def __init__(self, path: Path) -> None:
        self.__reporter: Reporter = Reporter("Parser")
        self.__path: Path = path

    def parse(self) -> Any:
        self.__reporter.info(f"Parse file {str(self.__path)!r}")
