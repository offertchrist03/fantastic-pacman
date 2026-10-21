from .parser import Parser
from pathlib import Path
from typing import Any
from .argument import validate_argument, application_usage
from .reporter import Reporter
from ..utils import ArgumentError, ParserError


class ConfigLoader:
    def __init__(self) -> None:
        self.__reporter: Reporter = Reporter("ConfigLoader")
        self.__parser: Parser = Parser()

    def get_game_config(self) -> None:
        try:
            path: Path = validate_argument()
            data: dict[str, Any] = self.__parser.parse(path)

        except ArgumentError as e:
            self.__reporter.error(e)
            self.__reporter.info(application_usage())
            return None

        except ParserError as e:
            self.__reporter.error(e)
            return None

        return None
