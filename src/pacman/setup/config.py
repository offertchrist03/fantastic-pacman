from .parser import Parser
from pathlib import Path
from typing import Any
from .argument import validate_argument, application_usage
from .reporter import Reporter
from ..utils import ArgumentError, ParserError
from .model import GameConfig, Scoring, Storage, Level, Config, ConfigModel
from pydantic import TypeAdapter, ValidationError


class ConfigLoader:
    def __init__(self) -> None:
        self.__reporter: Reporter = Reporter("ConfigLoader")
        self.__parser: Parser = Parser()

    def get_game_config(self) -> Config | None:
        try:
            path: Path = validate_argument()
            raw: dict[str, Any] = self.__parser.parse(path)

            game_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "game"),
                GameConfig,
                prefix="game"
            )
            scoring_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "scoring"),
                Scoring,
                prefix="scoring"
            )
            storage_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "storage"),
                Storage,
                prefix="storage"
            )

            full_data: dict[str, Any] = {
                "game": game_data,
                "scoring": scoring_data,
                "storage": storage_data
            }
            return Config(**full_data)

        except ArgumentError as e:
            self.__reporter.error(e)
            self.__reporter.info(application_usage())
            return None

        except ParserError as e:
            self.__reporter.error(e)
            self.__reporter.warning("Backup to default game coniguration")
            return Config()

    def __normalize_model(
        self,
        raw: dict[str, Any],
        model: type[ConfigModel],
        prefix: str = ""
    ) -> dict[str, Any]:
        data: dict[str, Any] = {}

        for name, field in model.model_fields.items():
            path: str = f"{prefix}.{name}" if prefix else name
            default: Any = field.get_default(
                call_default_factory=True
            )

            if name not in raw:
                self.__reporter.warning(
                    f"Missing field '{path}' - "
                    f"using default {default!r}"
                )
                data[name] = default
                continue

            try:
                data[name] = TypeAdapter(
                    field.annotation
                ).validate_python(raw[name])

            except ValidationError as e:
                self.__reporter.warning(
                    f"Invalid field '{path}' - "
                    f"using default {default!r}"
                )
                data[name] = default

        return data

    def __get_section(self, raw: dict[str, Any], name: str) -> dict[str, Any]:
        section: dict[str, Any] = raw.get(name, {})

        if not isinstance(section, dict):
            self.__reporter.warning(
                f"Missing or invalid section '{name}' - "
                "using default"
            )
            return {}

        return section
