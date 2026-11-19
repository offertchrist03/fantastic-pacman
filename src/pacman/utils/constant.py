from typing import Any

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
        {"width": 15, "height": 15, "seed": 42, "respawn_cooldown": 5, "pacgum": 75},
        {"width": 15, "height": 15, "seed": 100, "respawn_cooldown": 5, "pacgum": 75},
        {"width": 17, "height": 17, "seed": 23, "respawn_cooldown": 5, "pacgum": 96},
        {"width": 17, "height": 17, "seed": 77, "respawn_cooldown": 4, "pacgum": 96},
        {"width": 19, "height": 19, "seed": 11, "respawn_cooldown": 4, "pacgum": 120},

        {"width": 19, "height": 19, "seed": 256, "respawn_cooldown": 4, "pacgum": 120},
        {"width": 20, "height": 20, "seed": 31, "respawn_cooldown": 3, "pacgum": 133},
        {"width": 20, "height": 20, "seed": 999, "respawn_cooldown": 3, "pacgum": 133},
        {"width": 21, "height": 21, "seed": 15, "respawn_cooldown": 3, "pacgum": 147},
        {"width": 21, "height": 21, "seed": 666, "respawn_cooldown": 3, "pacgum": 147},

        {"width": 21, "height": 21, "seed": 123, "respawn_cooldown": 2, "pacgum": 221},
        {"width": 22, "height": 21, "seed": 321, "respawn_cooldown": 2, "pacgum": 242},
        {"width": 22, "height": 21, "seed": 13, "respawn_cooldown": 2, "pacgum": 242},
        {"width": 23, "height": 21, "seed": 404, "respawn_cooldown": 2, "pacgum": 264},
        {"width": 23, "height": 21, "seed": 6666, "respawn_cooldown": 2, "pacgum": 264},

        {"width": 23, "height": 21, "seed": 888, "respawn_cooldown": 1, "pacgum": 264},
        {"width": 24, "height": 21, "seed": 17, "respawn_cooldown": 1, "pacgum": 264},
        {"width": 24, "height": 21, "seed": 666, "respawn_cooldown": 1, "pacgum": 288},
        {"width": 25, "height": 21, "seed": 9999, "respawn_cooldown": 1, "pacgum": 312},
        {"width": 25, "height": 21, "seed": 2026, "respawn_cooldown": 1, "pacgum": 312},

        {"width": 25, "height": 21, "seed": 66666, "respawn_cooldown": 0, "pacgum": 625},
        {"width": 26, "height": 21, "seed": 222, "respawn_cooldown": 0, "pacgum": 676},
        {"width": 27, "height": 21, "seed": 333, "respawn_cooldown": 0, "pacgum": 729},
        {"width": 28, "height": 21, "seed": 444, "respawn_cooldown": 0, "pacgum": 784},
        {"width": 42, "height": 21, "seed": 666666, "respawn_cooldown": 0, "pacgum": 900},
    ]
}

FIRST_LEVEL_SEED: int = 33
