# Acceptance test plan

Two kinds of checks: automated tests (`make test`) and a manual checklist played with the real window. The manual list is what we run before the defense, and the reviewer can follow it too.

The Result column was filled from reading the code and the automated runs; "To run" means the step still has to be played once in the window and ticked. Fail entries were confirmed (A08 by a failing test, A31 in the code).

Start every manual test with `make run` (it uses `data/config.json`) unless another file is named. Cheat mode (C) and level skip (N) make most checks fast.

## Manual acceptance tests

| ID | Feature | Steps | Expected result | Result |
|---|---|---|---|---|
| A01 | Launch | `python3 pac-man.py data/config.json` | Banner, then the menu with the logo and the HELP button | To run |
| A02 | No argument | `python3 pac-man.py` | Error message and warning about the default configuration, game starts, no traceback | To run |
| A03 | Missing file | `python3 pac-man.py nope.json` | Same as A02 | To run |
| A04 | Broken JSON | `python3 pac-man.py data/invalid.json` | Warnings listing the invalid fields, defaults used, game starts | To run |
| A05 | Comments | Add a line starting with `#` in a copy of the config | Line ignored, no warning about it other than "has comments" | To run |
| A06 | Unknown key | Add `"banana": 1` | Ignored | To run |
| A07 | Few levels | Config with 1 level | Warning, padded to 10 levels | To run |
| A08 | Empty levels list | `"levels": []` | Padded to 10 default levels | **Fail**, crash (see blocking points B1) |
| A09 | Menu keys | ENTER, H, R, ESC on the menu | Game, instructions, README, quit | To run |
| A10 | Text pages | Scroll with wheel, arrows, Page keys, ESC | Text moves, ESC returns to the menu | To run |
| A11 | Maze | Start a level | Maze with walls, loops, no open border | To run |
| A12 | Seed | Start twice, level 1 | Same maze both times (seed 33) | To run |
| A13 | Start positions | Look at the first frame | Pac-Man near the centre, 4 ghosts in 4 corners, 4 super pacgums near the corners | To run |
| A14 | Movement | Arrows and WASD, press a turn before a corner | Pac-Man never enters a wall, turn is taken at the first opening | To run |
| A15 | Pacgum | Eat one | Disappears when reached, score + `scoring.pacgum` | To run |
| A16 | Super pacgum | Eat one | Score + `scoring.super_pacgum`, ghosts turn white and slower for `power_duration` | To run |
| A17 | Eat a ghost | Touch an edible ghost | Score + `scoring.ghost`, eyes return home, ghost waits `respawn_cooldown`, comes back normal | To run |
| A18 | Lose a life | Touch a normal ghost | One heart less, everyone back to their start, 1.5 s freeze | To run |
| A19 | Ghost behaviour | Watch each ghost for a minute | Blinky follows, Pinky cuts ahead, Inky mirrors, Clyde backs off when close | To run |
| A20 | Level clear | Eat every normal pacgum | Next level, score and lives kept, timer reset | To run |
| A21 | Timer | Wait for 0 with a small `level_max_time` | Game over page | To run |
| A22 | Pause | P or SPACE twice | Screen darkens with PAUSED, nothing moves, resumes | To run |
| A23 | HUD | Play | Hearts, level, score, timer always visible | To run |
| A24 | Cheat | Press C | Pac-Man survives contact, ghosts always edible, maze orange, label CHEATED | To run |
| A25 | Level skip | Press N | Next level at once | To run |
| A26 | Win | Press N ten times (or more, up to the number of levels) | Win page with final score | To run |
| A27 | Lose | Lose all lives | Game over page with final score | To run |
| A28 | Save a score | On the end page type a name, ENTER | Back on the menu, the score is listed | To run |
| A29 | Skip saving | ESC on the end page | Back on the menu, nothing saved | To run |
| A30 | Top 10 | Save 11 scores | Only the best 10 shown, sorted | To run |
| A31 | Name with spaces | Type a space in the name | Accepted (subject allows spaces) | **Fail**, ignored (B2) |
| A32 | Leaderboard missing | Delete the file, start | Empty list, no error | To run |
| A33 | Leaderboard corrupt | Write `{{{` in the file, start | Warning on stderr, empty list, replaced on next save | To run |
| A34 | Leave a game | ESC during a game, then ENTER | A brand new run (new score, lives, timer) | To run |
| A35 | Window close | Close the window anywhere | Clean exit, no traceback | To run |
| A36 | Standalone build | `make build-app`, `make run-app` | Same game, assets found | To run on a clean machine |
| A37 | Public build | Download the itch.io build | Same game | To run |

## Automated tests

- `tests/test_config.py`: valid files, comments, missing sections and fields, wrong types, negative values, numeric strings, unknown keys, padding of levels, random garbage.
- `tests/test_maze.py`, `tests/test_maze_two.py`: dimensions, masks, bounds, walls, solid cells, neighbours, open cells, independence from the input grid.
- `tests/test_mazegen.py`: creation of a maze with the assigned generator.

State on 23 November 2026: 55 tests pass, 54 fail. The failures come from tests written before three changes (the first-level seed forced to 33, the stricter size limits of `LevelConfig`, and `Maze.neighbors` returning a tuple). They are listed in B3 and have to be updated before `make test` can be used as a safety net again.

## Bugs found and fixed

| ID | Bug | Fix |
|---|---|---|
| F1 | Sprites jumped when a ghost became frightened in the middle of a step | The speed changes only when a new step starts |
| F2 | Pacgums disappeared before Pac-Man reached them | Eating happens at the end of the glide |
| F3 | Pinky and the others were chasing cells inside walls or in the solid centre | Targets go through `nearest_open_cell` and are clamped to the maze |
| F4 | Two ghosts drawn on top of each other | Each ghost claims its cell and the cell it left |
| F5 | The wall layer was rebuilt every frame, frame rate dropped | The grid is one list object per level and the viewer caches by identity |
| F6 | Keys still pressed at the end of a game ended up in the name | Queue cleared and keyboard ignored for 0.7 s on the end page |
| F7 | A ghost eaten during a power pellet came back edible | Eaten ghosts stay normal until the next pellet |
| F8 | Import cycle `game` -> `render` -> `renderer` -> `game` | `Renderer` is loaded lazily in `render/__init__.py` |

[`Prev - (5) Team organization`](05_team_organization.md)
[`Next - (7) Blocking points`](07_blocking_points.md)
