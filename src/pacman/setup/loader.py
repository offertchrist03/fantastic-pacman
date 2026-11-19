"""Describe the configuration-loading module and its responsibilities.

Parsing, validating, normalizing configuration data, and applying defaults.
"""

from pydantic import TypeAdapter, ValidationError
from .parser import Parser
from pathlib import Path
from typing import Any, TypeVar
from ..cli import Reporter
from ..utils import ParserError
from ..config import (
    GameConfig, ScoringConfig,
    StorageConfig, LevelConfig,
    Config, ConfigModel
)
from ..utils import FIRST_LEVEL_SEED

T = TypeVar(
    "T",
    dict[str, Any],
    list[Any]
)


class ConfigLoader:
    """Loads and validates the Pacman configuration.

    Replaces missing or invalid field values with defaults,
    and ensures the required number of levels.
    """

    def __init__(self) -> None:
        """Initialize the configuration loader and its dependencies."""
        self.__reporter: Reporter = Reporter("ConfigLoader")
        self.__parser: Parser = Parser()

    def load(self, path: Path) -> Config:
        """Load, validate, normalize, and return the game configuration."""
        try:
            raw: dict[str, Any] = self.__parser.parse(path)

            game_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "game", dict),
                GameConfig,
                prefix="game"
            )
            scoring_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "scoring", dict),
                ScoringConfig,
                prefix="scoring"
            )
            storage_data: dict[str, Any] = self.__normalize_model(
                self.__get_section(raw, "storage", dict),
                StorageConfig,
                prefix="storage"
            )
            level_data: list[dict[str, Any]] = [
                self.__normalize_model(level, LevelConfig, prefix="levels")
                for level in self.__get_section(raw, "levels", list)
            ]
            level_data[0]["seed"] = FIRST_LEVEL_SEED
            self.__extend_levels(level_data)

            full_data: dict[str, Any] = {
                "game": game_data,
                "scoring": scoring_data,
                "storage": storage_data,
                "levels": level_data
            }
            config: Config = Config(**full_data)
            first_seed: int | None = config.levels[0].seed
            self.__reporter.info(f"First level seed fix to: {first_seed}")
            return config

        except ParserError as e:
            self.__reporter.error(e)
            self.__reporter.warning("Backup to default game coniguration")
            return Config()

    def load_raw(self, raw: dict[str, Any]) -> Config:
        """Load, validate, normalize, and return the game configuration."""
        game_data: dict[str, Any] = self.__normalize_model(
            self.__get_section(raw, "game", dict),
            GameConfig,
            prefix="game"
        )
        scoring_data: dict[str, Any] = self.__normalize_model(
            self.__get_section(raw, "scoring", dict),
            ScoringConfig,
            prefix="scoring"
        )
        storage_data: dict[str, Any] = self.__normalize_model(
            self.__get_section(raw, "storage", dict),
            StorageConfig,
            prefix="storage"
        )
        level_data: list[dict[str, Any]] = [
            self.__normalize_model(level, LevelConfig, prefix="levels")
            for level in self.__get_section(raw, "levels", list)
        ]
        level_data[0]["seed"] = FIRST_LEVEL_SEED
        self.__extend_levels(level_data)

        full_data: dict[str, Any] = {
            "game": game_data,
            "scoring": scoring_data,
            "storage": storage_data,
            "levels": level_data
        }
        config: Config = Config(**full_data)
        first_seed: int | None = config.levels[0].seed
        self.__reporter.info(f"First level seed fix to: {first_seed}")
        return config

    def __normalize_model(
        self,
        raw: dict[str, Any],
        model: type[ConfigModel],
        prefix: str = ""
    ) -> dict[str, Any]:
        data: dict[str, Any] = {}

        if not isinstance(raw, dict):
            self.__reporter.warning(
                f"The field given is not a valid object. {prefix!r} - "
                "Back to default"
            )
            return {}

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
                    field.rebuild_annotation()
                ).validate_python(raw[name])

            except ValidationError as e:
                error_list = e.errors()
                self.__reporter.warning(
                    f"Invalid field '{path}' - "
                    f"using default {default!r}"
                )
                for error in error_list:
                    error_field = ".".join(map(str, error["loc"])) or name
                    msg = error["msg"]

                    self.__reporter.warning(
                        f"Field '{path}.{error_field}' : {msg}"
                    )
                data[name] = default

        return data

    def __get_section(
        self, raw: dict[str, Any],
        name: str, expected_type: type[T]
    ) -> T:
        section: dict[str, Any] = raw.get(name, {})

        if not isinstance(section, expected_type):
            self.__reporter.warning(
                f"Missing or invalid section '{name}' - "
                "using default"
            )
            return expected_type()

        return section

    def __extend_levels(
        self,
        level_data: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        if len(level_data) >= 10:
            return level_data

        self.__reporter.warning(
            f"Only '{len(level_data)}' levels given - "
            "Extend to 10"
        )
        extended: list[dict[str, Any]] = level_data

        for i in range(len(level_data) + 1, 11):
            val: dict[str, Any] = {
                "title": f"Level {i} (default)"
            }
            extended.append(val)

        return extended
