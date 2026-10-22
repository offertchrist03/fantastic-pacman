"""
Application config data models.

Defines the pydantic models used to represent game configuration,
scoring data, storage path, and level configurations.
"""

from pydantic import BaseModel, Field, model_validator, ConfigDict
from pathlib import Path


class ConfigModel(BaseModel):
    model_config = ConfigDict(
        extra="ignore",
        frozen=True
    )


class GameConfig(ConfigModel):
    lives: int = Field(default=3, ge=1)
    level_max_time: int = Field(default=90, ge=1)
    pacgum_count: int = Field(default=42, ge=1)
    power_duration: int = Field(default=10, ge=1)


class ScoringConfig(ConfigModel):
    pacgum: int = Field(default=10, ge=0)
    super_pacgum: int = Field(default=50, ge=0)
    ghost: int = Field(default=200, ge=0)


class StorageConfig(ConfigModel):
    highscore_filename: Path = Path("./data/leaderboard.json")
    used_config: Path = Path("./log/used_config.json")
    error_path: Path =Path("./log/traceback.log")


class LevelConfig(ConfigModel):
    title: str = Field(default="Untitled Level")
    width: int = Field(default=10, ge=1)
    height: int = Field(default=10, ge=1)
    seed: int | None = None


def default_levels(index: int = 1, to: int = 10) -> tuple[LevelConfig, ...]:
    return tuple(
        LevelConfig(title=f"Level {num}")
        for num in range(index, to + 1)
    )


class Config(ConfigModel):
    game_config: GameConfig = Field(
        default_factory=GameConfig,
        alias="game"
    )
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    levels: tuple[LevelConfig, ...] = Field(
        default_factory=default_levels,
        min_length=10
    )
