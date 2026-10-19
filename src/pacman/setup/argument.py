"""Validate command-line argument and parse its content."""

import sys
from ..utils import ArgumentError, Syntax
from pathlib import Path


def _print_usage() -> None:
    res: str = f"\n{Syntax.BOLD}{Syntax.YELLOW}[Usage]: {Syntax.RESET}"
    res += "<main file>.py config.json\n"
    print(res)


def validate_argument() -> Path:
    """Validate the command-line argument.

    Ensures that exactly one argument is provided and that it
    points to and existing files.

    Returns:
        Path: The validated path to the configuration files.

    Raised:
        ArgumentError: If the argument count is incorrect or
        the provided path does not identify an existing file.
    """
    if len(sys.argv) != 2:
        _print_usage()
        raise ArgumentError("Invalid number of argument")

    path: Path = Path(sys.argv[1])
    if not path.is_file():
        _print_usage()
        raise ArgumentError("The given argument is not a valid file or path")

    return path
