from pathlib import Path
from typing import Any, Callable

import pytest

from pacman.config import Config, GameConfig, LevelConfig, ScoringConfig

Load = Callable[[Path | str], Config]
MakeFile = Callable[..., Path]


def loaded(load: Load, path: Path) -> Config:
    return load(path)


def test_valid_config_is_loaded_exactly(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    config = loaded(load, make_file(valid))

    assert config.game == GameConfig(
        lives=5, level_max_time=120, pacgum_count=30, power_duration=7
    )
    assert config.scoring == ScoringConfig(
        pacgum=11, super_pacgum=55, ghost=222
    )
    assert config.storage.highscore_filename == Path("scores.json")
    assert len(config.levels) == 10
    assert config.levels[0] == LevelConfig(
        title="L1", width=21, height=31, seed=1
    )


def test_valid_config_produces_no_warning(
    load: Load,
    make_file: MakeFile,
    valid: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    loaded(load, make_file(valid))
    assert "WARNING" not in capsys.readouterr().out


def test_valid_config_with_comments(load: Load, make_file: MakeFile) -> None:
    text = '# my settings\n{\n  # lives\n  "game": {"lives": 7}\n}\n'
    config = loaded(load, make_file(text))
    assert config.game.lives == 7


def test_storage_values_become_paths(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    config = loaded(load, make_file(valid))
    assert isinstance(config.storage.used_config, Path)
    assert isinstance(config.storage.error_path, Path)


@pytest.mark.parametrize("text", ["", "{", "[]", "garbage", "# only comment"])
def test_unusable_file_falls_back_to_default_config(
    load: Load,
    make_file: MakeFile,
    text: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config = loaded(load, make_file(text))
    assert config == Config()
    assert "default" in capsys.readouterr().out.lower()


def test_binary_file_falls_back_to_default_config(
    load: Load, make_file: MakeFile
) -> None:
    assert loaded(load, make_file(b"\xff\xfe\x00\x01")) == Config()



def test_empty_object_gives_defaults(load: Load, make_file: MakeFile) -> None:
    config = loaded(load, make_file("{}"))
    default = Config()
    assert config.game == default.game
    assert config.scoring == default.scoring
    assert config.storage == default.storage
    assert len(config.levels) == 10


def test_missing_section_uses_defaults_and_warns(
    load: Load,
    make_file: MakeFile,
    valid: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    del valid["scoring"]
    config = loaded(load, make_file(valid))
    assert config.scoring == ScoringConfig()
    assert config.game.lives == 5
    assert "scoring" in capsys.readouterr().out


def test_missing_field_uses_only_that_default(
    load: Load,
    make_file: MakeFile,
    valid: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    del valid["game"]["lives"]
    config = loaded(load, make_file(valid))
    assert config.game.lives == 3  # default
    assert config.game.level_max_time == 120  # kept
    assert "game.lives" in capsys.readouterr().out


@pytest.mark.parametrize("section", ["game", "scoring", "storage"])
@pytest.mark.parametrize("bad", [5, "text", None, [1, 2], True])
def test_section_with_wrong_type_uses_defaults(
    load: Load, make_file: MakeFile, section: str, bad: Any
) -> None:
    config = loaded(load, make_file({section: bad}))
    assert getattr(config, section) == getattr(Config(), section)


@pytest.mark.parametrize(
    "field, bad",
    [
        ("lives", "abc"),
        ("lives", None),
        ("lives", [3]),
        ("lives", {"a": 1}),
        ("lives", 2.5),
        ("lives", 0),
        ("lives", -5),
        ("level_max_time", 0),
        ("level_max_time", -1),
        ("pacgum_count", 0),
        ("power_duration", -3),
    ],
)
def test_invalid_game_field_falls_back_to_its_default(
    load: Load,
    make_file: MakeFile,
    valid: dict[str, Any],
    capsys: pytest.CaptureFixture[str],
    field: str,
    bad: Any,
) -> None:
    valid["game"][field] = bad
    config = loaded(load, make_file(valid))

    assert getattr(config.game, field) == getattr(GameConfig(), field)
    assert f"game.{field}" in capsys.readouterr().out
    # The other valid fields are NOT reset.
    others = {k: v for k, v in valid["game"].items() if k != field}
    for key, value in others.items():
        assert getattr(config.game, key) == value


@pytest.mark.parametrize("field", ["pacgum", "super_pacgum", "ghost"])
def test_negative_score_falls_back(
    load: Load, make_file: MakeFile, valid: dict[str, Any], field: str
) -> None:
    valid["scoring"][field] = -1
    config = loaded(load, make_file(valid))
    assert getattr(config.scoring, field) == getattr(ScoringConfig(), field)


def test_zero_points_is_allowed(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["scoring"]["ghost"] = 0  # ge=0 means zero is valid
    assert loaded(load, make_file(valid)).scoring.ghost == 0


def test_numeric_string_is_converted(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["game"]["lives"] = "5"
    assert loaded(load, make_file(valid)).game.lives == 5


def test_unknown_keys_are_ignored(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["cheat"] = True
    valid["game"]["difficulty"] = "hard"
    config = loaded(load, make_file(valid))
    assert config.game.lives == 5
    assert not hasattr(config.game, "difficulty")

def test_fewer_than_ten_levels_are_padded_to_ten(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["levels"] = valid["levels"][:3]
    config = loaded(load, make_file(valid))

    assert len(config.levels) == 10
    assert [lv.title for lv in config.levels[:3]] == ["L1", "L2", "L3"]
    assert config.levels[3].title == "Level 4 (default)"
    assert config.levels[9].title == "Level 10 (default)"
    assert config.levels[9].width == LevelConfig().width


def test_missing_levels_gives_ten_defaults(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    del valid["levels"]
    assert len(loaded(load, make_file(valid)).levels) == 10


def test_empty_levels_list_gives_ten_levels(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["levels"] = []
    assert len(loaded(load, make_file(valid)).levels) == 10


@pytest.mark.parametrize("bad", [5, "levels", None, {"a": 1}])
def test_levels_with_wrong_type_gives_ten_levels(
    load: Load, make_file: MakeFile, valid: dict[str, Any], bad: Any
) -> None:
    valid["levels"] = bad
    assert len(loaded(load, make_file(valid)).levels) == 10


def test_more_than_ten_levels_are_all_kept(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["levels"] = [{"title": f"L{i}"} for i in range(1, 16)]
    assert len(loaded(load, make_file(valid)).levels) == 15


@pytest.mark.parametrize(
    "field, bad",
    [
        ("width", 0),
        ("width", -4),
        ("width", "wide"),
        ("height", 0),
        ("height", None),
        ("seed", "abc"),
        ("seed", 1.5),
        ("title", 123),
    ],
)
def test_invalid_level_field_falls_back(
    load: Load,
    make_file: MakeFile,
    valid: dict[str, Any],
    field: str,
    bad: Any,
) -> None:
    valid["levels"][0][field] = bad
    config = loaded(load, make_file(valid))
    assert getattr(config.levels[0], field) == getattr(LevelConfig(), field)
    # The second level is not affected.
    assert config.levels[1] == LevelConfig(
        title="L2", width=22, height=32, seed=2
    )


def test_seed_may_be_null(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["levels"][0]["seed"] = None
    assert loaded(load, make_file(valid)).levels[0].seed is None


def test_level_missing_seed_defaults_to_none(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    del valid["levels"][2]["seed"]
    assert loaded(load, make_file(valid)).levels[2].seed is None


def test_level_missing_fields_are_individually_defaulted(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    valid["levels"][0] = {"width": 20}
    level = loaded(load, make_file(valid)).levels[0]
    assert level.width == 20
    assert level.height == LevelConfig().height
    assert level.title == LevelConfig().title


@pytest.mark.parametrize("bad_entry", ["x", [1, 2], 1, None, ["title"], 2.5])
def test_non_object_level_entry_is_replaced_by_defaults(
    load: Load, make_file: MakeFile, valid: dict[str, Any], bad_entry: Any
) -> None:
    valid["levels"][1] = bad_entry
    config = loaded(load, make_file(valid))
    assert config.levels[1] == LevelConfig()


def _minimum(name: str) -> int | None:
    """Read the `ge=` bound of a LevelConfig field from the model itself."""
    for meta in LevelConfig.model_fields[name].metadata:
        if hasattr(meta, "ge"):
            return int(meta.ge)
    return None


@pytest.mark.parametrize("field", ["width", "height"])
def test_level_size_just_below_minimum_falls_back(
    load: Load, make_file: MakeFile, valid: dict[str, Any], field: str
) -> None:
    minimum = _minimum(field)
    if minimum is None or minimum < 2:
        pytest.skip(f"{field} has no useful lower bound")
    valid["levels"][0][field] = minimum - 1
    config = loaded(load, make_file(valid))
    assert getattr(config.levels[0], field) == getattr(LevelConfig(), field)


@pytest.mark.parametrize("field", ["width", "height"])
def test_level_size_at_minimum_is_accepted(
    load: Load, make_file: MakeFile, valid: dict[str, Any], field: str
) -> None:
    minimum = _minimum(field)
    if minimum is None:
        pytest.skip(f"{field} has no lower bound")
    valid["levels"][0][field] = minimum
    config = loaded(load, make_file(valid))
    assert getattr(config.levels[0], field) == minimum


def test_loader_can_be_used_twice(
    load: Load, make_file: MakeFile, valid: dict[str, Any]
) -> None:
    path = make_file(valid)
    assert loaded(load, path) == loaded(load, path)


def test_loader_never_raises_on_random_garbage(
    make_file: MakeFile, load: Load
) -> None:
    import random

    rng = random.Random(1234)
    alphabet = '{}[]":,#\n 0123abcXYZ-.\\'
    for _ in range(200):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 80)))
        assert isinstance(load(make_file(text)), Config)
