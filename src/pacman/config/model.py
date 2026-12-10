"""
Application configuration data models.

Defines the Pydantic models used to validate and represent game settings,
scoring rules, storage paths, and level configurations.
"""

from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path


class ConfigModel(BaseModel):
    """Base model for application configuration data.

    Ignores unknown fields and prevents attribute reassignment after
    model initialization.
    """

    model_config = ConfigDict(
        extra="ignore",
        frozen=True
    )


class GameConfig(ConfigModel):
    """Store gameplay settings and enforce their valid ranges."""

    lives: int = Field(default=3, ge=1, le=15)
    level_max_time: int = Field(default=90, ge=1, le=10000)
    power_duration: int = Field(default=10, ge=1, le=10000)


class ScoringConfig(ConfigModel):
    """Define the points awarded for collecting items and catching ghosts."""

    pacgum: int = Field(default=10, ge=0, le=10000)
    super_pacgum: int = Field(default=20, ge=0, le=10000)
    ghost: int = Field(default=50, ge=0, le=10000)


class StorageConfig(ConfigModel):
    """Define filesystem paths used to store game data and logs."""

    highscore_filename: Path = Path("./log/leaderboard.json")
    used_config: Path = Path("./log/used_config.json")
    error_path: Path = Path("./log/traceback.log")


class LevelConfig(ConfigModel):
    """Represent a level's metadata and generation parameters."""

    width: int = Field(default=15, ge=15, le=42)
    height: int = Field(default=15, ge=15, le=21)
    respawn_cooldown: int = Field(default=1, ge=0, le=10000)
    pacgum: int = Field(default=10, ge=1, le=100000)
    seed: int | None = None


def default_levels(index: int = 1, to: int = 10) -> tuple[LevelConfig, ...]:
    """Generate default level configurations for an inclusive index range.

    Args:
        index: Index of the first level to generate.
        to: Index of the last level to generate.

    Returns:
        A tuple of level configurations numbered from ``index`` to ``to``.
    """
    return tuple(
        LevelConfig()
        for num in range(index, to + 1)
    )


class Config(ConfigModel):
    """Represent the complete application configuration.

    Supplies default settings for each section and requires at least
    ten level configurations.
    """

    game: GameConfig = Field(default_factory=GameConfig)
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    levels: tuple[LevelConfig, ...] = Field(
        default_factory=default_levels,
        min_length=10
    )

    def display(self) -> None:
        """Print each configuration section to standard output."""
        print(f"---Game:\n{self.game}")
        print(f"---Scoring:\n{self.scoring}")
        print(f"---Storage:\n{self.storage}")
        print(f"---Levels:\n{self.levels}")
