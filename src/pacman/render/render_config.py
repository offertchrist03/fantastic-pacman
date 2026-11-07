"""Render configuration with temporary defaults.

Every value here will later be provided by ``core``. The layout numbers
are tuned for a 1480x832 window (measured on the design mockups).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

Color = tuple[int, int, int]
Box = tuple[int, int, int, int]
Size = tuple[int, int]

# The layout was measured on a 1480-wide mockup; the real window is the
# native size of cover_1/cover_2 (1280x720), so lengths are scaled.
UI_SCALE: float = 1280 / 1480


def px(value: float) -> int:
    """Scale a design length (mockup pixels) to window pixels.

    Args:
        value: Length measured on the mockup.

    Returns:
        The length in window pixels.
    """
    return round(value * UI_SCALE)


ROOT_DIR: Path = Path(__file__).resolve().parent.parent
ASSETS_DIR: Path = ROOT_DIR / "assets"
# Project-level data folder (artifacts/data) lives two levels above the package
DATA_DIR: Path = ROOT_DIR.parent.parent / "data"

DEFAULT_INSTRUCTIONS: str = (
    "#INSTRUCTION\n"
    "Arrow keys or WASD: move PAC-MAN.\n"
    "Eat every pacgum to clear the level.\n"
    "Super-pacgums make ghosts edible for a short time.\n"
    "P: pause. ESC: back to the main menu."
)


@dataclass(frozen=True)
class FontSpec:
    """A TTF file, a pixel size and an antialiasing flag."""

    file: Path
    size: int
    antialias: bool = True


def _default_fonts() -> dict[str, FontSpec]:
    primary = ASSETS_DIR / "font" / "silkscreen"
    second = ASSETS_DIR / "font" / "VT323" / "VT323-Regular.ttf"

    return {
        "title": FontSpec(primary / "slkscreb.ttf", px(64), False),
        "score": FontSpec(primary / "slkscreb.ttf", px(58), False),
        "cheated": FontSpec(primary / "slkscreb.ttf", px(40), False),
        "hud_big": FontSpec(primary / "slkscreb.ttf", px(34), False),
        "hud": FontSpec(primary / "slkscreb.ttf", px(24), False),
        "list": FontSpec(primary / "slkscre.ttf", px(24), False),
        "button": FontSpec(primary / "slkscrb.ttf", px(22), False),
        "body": FontSpec(second, px(38)),
        "label": FontSpec(second, px(34)),
    }


def _default_sprites() -> dict[str, str]:
    """Sprite key -> folder name inside assets/sprites.

    Each folder holds eight 100×100 frames named ``Slice-1.png`` …
    ``Slice-8.png`` (plus an optional legacy strip JPG).
    """
    return {
        "pacman": "pacman",
        "blinky": "blynky_ghost",
        "pinky": "pinky_ghost",
        "inky": "inky_ghost",
        "clyde": "clyde_ghost",
        "ghost_edible": "white_ghost",
        "ghost_eaten": "eyeball_ghost",
        "cherry": "cerise",
        "grape": "grape",
        "heart": "heart",
        "hourglass": "hourglass",
        "trophy": "trophy",
    }


def _default_images() -> dict[str, str]:
    """Image key -> file name inside assets/game."""
    return {
        "title": "pacman_title.png",
        "face_sad": "face_sad.png",
        "face_smile": "face_smile.png",
        "rainbow": "rainbow.jpg",
        "cover_scroll": "cover_1.jpg",
        "cover_static": "cover_2.jpg",
    }


@dataclass(frozen=True)
class RenderDefault:
    """All values the renderer needs."""

    # window
    window_size: Size = (1280, 720)
    caption: str = "PAC-MAN"
    fps: int = 60

    # palette
    color_bg: Color = (23, 23, 33)
    color_panel: Color = (30, 30, 40)
    color_text: Color = (255, 255, 255)
    color_black: Color = (0, 0, 0)
    color_cyan: Color = (40, 225, 235)
    color_yellow: Color = (255, 200, 30)
    color_pink: Color = (240, 80, 170)
    color_win: Color = (170, 255, 0)
    color_lose: Color = (255, 80, 50)
    color_placeholder: Color = (110, 110, 110)
    color_wall_outer: Color = (70, 60, 215)
    color_wall_inner: Color = (18, 14, 70)
    color_pacgum: Color = (255, 150, 50)
    color_super: Color = (90, 80, 210)
    # cheat mode: the maze "catches fire"
    color_wall_cheat: Color = (255, 110, 0)
    color_super_cheat: Color = (255, 200, 60)

    # assets
    instructions_file: Path = (
        ASSETS_DIR / "text" / "PLAYER_INSTRUCTION.md"
    )
    readme_file: Path = ROOT_DIR.parent.parent / "README.md"
    fonts: dict[str, FontSpec] = field(default_factory=_default_fonts)
    sprites: dict[str, str] = field(default_factory=_default_sprites)
    images: dict[str, str] = field(default_factory=_default_images)
    frame_size: int = 100
    black_threshold: int = 40
    pacman_fps: float = 14.0
    ghost_fps: float = 40.0
    hud_fps: float = 50.0
    pacman_idle_frame: int = 2

    # background
    bg_scroll_speed: float = 10.0
    bg_scroll_dim: int = 120
    game_bg_dim: int = 40

    # maze: bit set => wall on that side
    wall_north: int = 1
    wall_east: int = 2
    wall_south: int = 4
    wall_west: int = 8
    maze_padding: int = 5

    # layout (mockup pixels scaled by px())
    hud_box: Box = (px(115), px(43), px(1250), px(93))
    play_box: Box = (px(115), px(152), px(1250), px(636))
    help_box: Box = (px(1307), px(40), px(124), px(52))
    name_box: Box = (px(478), px(645), px(525), px(82))
    hud_icon_size: int = px(30)
    heart_size: int = px(44)
    menu_title_width: int = px(530)
    menu_title_y: int = px(152)
    menu_list_y: int = px(303)
    menu_list_step: int = px(35)
    menu_prompt_y: int = px(750)
    instr_title_width: int = px(330)
    instr_title_y: int = px(127)
    instr_text_x: int = px(250)
    instr_text_y: int = px(190)
    instr_line_step: int = px(37)
    instr_max_width: int = px(960)
    instr_prompt_y: int = px(764)
    end_title_width: int = px(200)
    end_title_y: int = px(100)
    end_headline_y: int = px(155)
    end_face_y: int = px(320)
    end_face_size: int = px(230)
    end_label_y: int = px(515)
    end_score_y: int = px(562)
    pause_y: int = px(418)

    # text
    score_dots: str = "........."
    final_score_digits: int = 8
    max_highscores: int = 10
    name_max_length: int = 10


@dataclass(frozen=True)
class RenderConfig(RenderDefault):
    # placeholder game values (core will provide them)
    seed: int = field(default=42)
    max_lives: int = field(default=5)
    max_level_time: int = field(default=360)

    levels: list[dict[str, str | int]] = field(default_factory=list)

    pacgum_count: int = field(default=10)
    pacgum_score: int = field(default=10)
    super_pacgum_count: int = field(default=20)
    super_pacgum_score: int = field(default=20)
    ghost_score: int = field(default=20)

    highscore_file: Path = field(default=DATA_DIR / "leaderboard.json")


# Default instance used by the renderer when no custom config is supplied.
DEFAULT_CONFIG = RenderConfig()
