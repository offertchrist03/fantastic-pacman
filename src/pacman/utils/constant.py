"""Shared constants: ASCII banners and the built-in default configuration.

``DEFAULT_CONFIG`` holds the values used when the user's config file is
missing a section or a key. Its layout is:

- ``game``: lives, level time limit and power-up duration.
- ``scoring``: points for a pacgum, a super pacgum and a ghost.
- ``storage``: paths of the leaderboard, the used-config dump and the
  traceback log.
- ``levels``: one entry per level with the maze size, seed, ghost
  respawn cooldown and pacgum count.
"""

from typing import Any

# Terminal banner shown for the "Ghosts" half of the title.
GHOST_ASCII_RAW: list[str] = [
    r"  /$$$$$$  /$$                             /$$",
    r" /$$__  $$| $$                            | $$",
    r"| $$  \__/| $$$$$$$   /$$$$$$   /$$$$$$$ /$$$$$$   /$$$$$$$",
    r"| $$ /$$$$| $$__  $$ /$$__  $$ /$$_____/|_  $$_/  /$$_____/",
    r"| $$|_  $$| $$  \ $$| $$  \ $$|  $$$$$$   | $$   |  $$$$$$ ",
    r"| $$  \ $$| $$  | $$| $$  | $$ \____  $$  | $$ /$$\____  $$",
    r"|  $$$$$$/| $$  | $$|  $$$$$$/ /$$$$$$$/  |  $$$$//$$$$$$$/",
    r" \______/ |__/  |__/ \______/ |_______/    \___/ |_______/ "
]

# Terminal banner shown for the "PACMAN" half of the title.
PACMAN_ASCII_RAW: list[str] = [
    r" /$$$$$$$   /$$$$$$   /$$$$$$  /$$      /$$  /$$$$$$  /$$   /$$",
    r"| $$__  $$ /$$__  $$ /$$__  $$| $$$    /$$$ /$$__  $$| $$$ | $$",
    r"| $$  \ $$| $$  \ $$| $$  \__/| $$$$  /$$$$| $$  \ $$| $$$$| $$",
    r"| $$$$$$$/| $$$$$$$$| $$      | $$ $$/$$ $$| $$$$$$$$| $$ $$ $$",
    r"| $$____/ | $$__  $$| $$      | $$  $$$| $$| $$__  $$| $$  $$$$",
    r"| $$      | $$  | $$| $$    $$| $$_/   | $$| $$  | $$| $$\  $$$",
    r"| $$      | $$  | $$|  $$$$$$/| $$     | $$| $$  | $$| $$ \  $$",
    r"|__/      |__/  |__/ \______/ |__/     |__/|__/  |__/|__/  \__/",
    ""
]

# Fallback settings, used for anything the config file leaves out.
DEFAULT_CONFIG: dict[str, Any] = {
    "game": {
        "lives": 8,
        "level_max_time": 240,
        "power_duration": 10
    },
    "scoring": {
        "pacgum": 10,
        "super_pacgum": 50,
        "ghost": 200
    },
    "storage": {
        "highscore_filename": "log/leaderboard.json",
        "used_config": "log/used_config.json",
        "error_path": "log/traceback.log"
    },
    "levels": [
        {
            "width": 15, "height": 15, "seed": 42,
            "respawn_cooldown": 8, "pacgum": 110,
        },
        {
            "width": 15, "height": 15, "seed": 100,
            "respawn_cooldown": 8, "pacgum": 120,
        },
        {
            "width": 16, "height": 15, "seed": 23,
            "respawn_cooldown": 7, "pacgum": 130,
        },
        {
            "width": 17, "height": 16, "seed": 77,
            "respawn_cooldown": 7, "pacgum": 150,
        },
        {
            "width": 18, "height": 16, "seed": 11,
            "respawn_cooldown": 6, "pacgum": 165,
        },
        {
            "width": 19, "height": 17, "seed": 256,
            "respawn_cooldown": 6, "pacgum": 185,
        },
        {
            "width": 20, "height": 17, "seed": 31,
            "respawn_cooldown": 6, "pacgum": 200,
        },
        {
            "width": 21, "height": 18, "seed": 999,
            "respawn_cooldown": 5, "pacgum": 225,
        },
        {
            "width": 22, "height": 18, "seed": 15,
            "respawn_cooldown": 5, "pacgum": 240,
        },
        {
            "width": 23, "height": 19, "seed": 666,
            "respawn_cooldown": 5, "pacgum": 265,
        },
        {
            "width": 24, "height": 19, "seed": 123,
            "respawn_cooldown": 4, "pacgum": 280,
        },
        {
            "width": 25, "height": 20, "seed": 321,
            "respawn_cooldown": 4, "pacgum": 310,
        },
        {
            "width": 26, "height": 20, "seed": 13,
            "respawn_cooldown": 4, "pacgum": 330,
        },
        {
            "width": 27, "height": 20, "seed": 404,
            "respawn_cooldown": 3, "pacgum": 350,
        },
        {
            "width": 28, "height": 21, "seed": 6666,
            "respawn_cooldown": 3, "pacgum": 380,
        },
        {
            "width": 29, "height": 21, "seed": 888,
            "respawn_cooldown": 3, "pacgum": 400,
        },
        {
            "width": 30, "height": 21, "seed": 17,
            "respawn_cooldown": 2, "pacgum": 420,
        },
        {
            "width": 32, "height": 21, "seed": 666,
            "respawn_cooldown": 2, "pacgum": 450,
        },
        {
            "width": 34, "height": 21, "seed": 9999,
            "respawn_cooldown": 2, "pacgum": 485,
        },
        {
            "width": 36, "height": 21, "seed": 2026,
            "respawn_cooldown": 1, "pacgum": 520,
        },
        {
            "width": 38, "height": 21, "seed": 66666,
            "respawn_cooldown": 1, "pacgum": 555,
        },
        {
            "width": 39, "height": 21, "seed": 222,
            "respawn_cooldown": 1, "pacgum": 580,
        },
        {
            "width": 40, "height": 21, "seed": 333,
            "respawn_cooldown": 1, "pacgum": 605,
        },
        {
            "width": 41, "height": 21, "seed": 444,
            "respawn_cooldown": 0, "pacgum": 630,
        },
        {
            "width": 42, "height": 21, "seed": 666666,
            "respawn_cooldown": 0, "pacgum": 660,
        }
    ]
}

# Seed used for the first generated maze.
FIRST_LEVEL_SEED: int = 33
