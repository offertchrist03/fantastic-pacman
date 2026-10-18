"""Validate command-line argument and parse its content."""

import sys
from ..utils import ArgumentError, ParserError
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

    def __init__(self, reporter: Reporter) -> None:
        self.__reporter: Reporter = reporter

    def parse(self, path: Path) -> Any:
        self.__reporter.info(f"Parse file {str(path)!r}")

        try:
            content: str = self.__read_file(path)

        except PermissionError as e:
            raise ParserError("Permission error while reading file")

    def __read_file(self, path: Path) -> str:
        content: str = ""

        with path.open("r") as file:
            content = file.read()

        return content
