"""Describe the logging utilities.

Used to save application configuration snapshots
and exception tracebacks to files.
"""

from pathlib import Path
from typing import Any
import json
import traceback
from ..models import Config
from .reporter import Reporter


class Logger:
    """Handles file-based diagnostic logging.

    Including serialized configuration data and exception tracebacks.
    """

    def __init__(self) -> None:
        """Initialize the logger's reporter."""
        self.__reporter: Reporter = Reporter("Logger")

    def config_log(self, config: Config, path: Path) -> None:
        """Serialize and write a configuration object to JSON."""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as file:
                json.dump(self.__cast_config(config), file, indent=4)
        except OSError as e:
            self.__reporter.error(e)
        except (TypeError, ValueError) as e:
            self.__reporter.error(e)

    def exception(self, err: Exception, path: Path) -> None:
        """Append an exception's traceback to the specified file."""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as file:
                traceback.print_exception(
                    type(err),
                    err,
                    err.__traceback__,
                    file=file
                )
                file.write("\n" + "=" * 100 + "\n\n")
        except OSError as e:
            self.__reporter.error(e)

    def __cast_config(self, config: Config) -> dict[str, Any]:
        return config.model_dump(mode="json")
