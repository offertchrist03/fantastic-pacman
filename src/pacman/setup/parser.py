"""Top-level config file parser producing a validated data configuration."""

import json
from ..utils import ParserError
from .reporter import Reporter
from typing import Any
from pathlib import Path


class Parser:
    """Read and parse the JSON configuration file with '#' comments."""

    def __init__(self, reporter: Reporter) -> None:
        """Initialize the parser.

        Args:
            reporter (Reporter): Reporter used to log parsing progress.
        """
        self.__reporter: Reporter = reporter

    def parse(self, path: Path) -> dict[str, Any]:
        """Parse a configuration file into a dictionary.

        Lines whose first non-whitespace character is '#' are
        ignored before the remaining content is parsed as JSON.

        Args:
            path (Path): Path to the configuration file.

        Returns:
            dict[str, Any]: The parsed configuration object.

        Raises:
            ParserError: If the file cannot be read, contains invalid
                UTF-8, has invalid JSON syntax, or its top-level
                value is not a JSON object.
        """
        self.__reporter.info(f"Parse file {str(path)!r}")

        lines: list[str] = self.__read_file(path)

        if self.__has_comment(lines):
            self.__reporter.warning("Configuration file has comments")
            clean: list[str] = []
            for line in lines:
                if line.strip().startswith("#"):
                    clean.append("\n")
                else:
                    clean.append(line)
            lines = clean

        try:
            data = json.loads("".join(lines))

        except json.JSONDecodeError as e:
            raise ParserError(
                f"Invalid JSON at line {e.lineno}, "
                f"column {e.colno}: {e.msg}"
            ) from e

        if not isinstance(data, dict):
            raise ParserError("The configuration must be a JSON object")

        return (data)

    def __read_file(self, path: Path) -> list[str]:
        try:
            return path.read_text().splitlines(keepends=True)

        except OSError as e:
            raise ParserError(
                f"Cannot read file {str(path)!r}: {e}"
            ) from e

        except UnicodeDecodeError as e:
            raise ParserError(
                f"File is not a valid UTF-8 text: {str(path)!r}"
            ) from e

    def __has_comment(self, contents: list[str]) -> bool:
        for line in contents:
            if line.strip().startswith("#"):
                return True
        return False
