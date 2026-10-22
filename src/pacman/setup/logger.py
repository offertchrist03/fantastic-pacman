from pathlib import Path
from ..models import Config
from .reporter import Reporter
from typing import Any
import json


class Logger:
    def __init__(self) -> None:
        self.__reporter: Reporter = Reporter("Logger")

    def config_log(self, config: Config, path: Path) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w") as file:
                json.dump(self.__cast_config(config), file, indent=4)
        except Exception as e:
            self.__reporter.error(e)

    def exception(self, err: Exception, path: Path) -> None:
        ...

    def __cast_config(self, config: Config) -> dict[str, Any]:
        return config.model_dump(mode="json")
