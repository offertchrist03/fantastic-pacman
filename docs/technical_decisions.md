# Project Analysis and Technical Decisions

[Back to README](../README.md) · [Team organization](team_organization.md) · [Blocking points](blocking_points.md) · [Timeline](timeline.md)

## What the subject asks

A complete, playable Pac-Man in Python 3.10+ (we target 3.12+), object-oriented, with a graphics library equivalent to MLX, a JSON configuration with comments, a maze from the assigned A-Maze-ing package (never our own generator), a top 10 leaderboard, a menu, a game view, a game over screen, a cheat mode, and a build published on an itch.io-like platform. On top of that: flake8, mypy, type hints, docstrings, a Makefile with install, run, debug, clean, lint, a README with extra sections, and project management evidence.

## Choices

| Question | Choice | Reason | Alternative we dropped |
|---|---|---|---|
| Graphics library | pygame-ce, restricted to MLX-like operations | Runs everywhere, easy window and events. We only use pixels, rectangles, blits and clipping. Scale, rotate and flip are written by hand. | Real MLX: no Python binding that is simple to install on every machine |
| Package manager | `uv` with `uv.lock` | Reproducible environment, local wheel for the maze generator, one command | pip and requirements.txt (still documented as a fallback) |
| Configuration | pydantic v2 models, one per section, `extra="ignore"`, frozen | Validation and defaults for free, unknown keys ignored as the subject asks | Hand-written validation |
| Config errors | Replace the bad field only, warn, continue | The subject says clamp to safe defaults and continue | Stop with an error message |
| Time model | Fixed step per entity, speed in seconds per cell | Game speed independent of the frame rate | One move per frame |
| Smoothness | Logic on whole cells, renderer interpolates | Simple rules, smooth drawing | Pixel-based movement and collisions |
| Collisions | Distance between drawn positions under 0.6 tile | Two sprites can never cross each other without touching | Cell equality (misses swaps) |
| Ghost pathfinding | A* with Manhattan distance, behind a `Pathfinder` interface | Fast on these grids, swappable | BFS (kept, unused) |
| Ghost behaviour | One class per ghost, only the target changes | Adding a ghost is one small file | One big class with `if name ==` |
| Ghost phases | Shared scheduler with the classic scatter and chase timeline | Gives rhythm to the game, paused with the game | Always chase |
| Ghost state | Derived every frame from power pellet and cheat flag | No state can be left behind by a missed event | Toggle on events |
| Renderer input | Read-only `GameView` dataclasses | Logic and drawing cannot interfere, easy to test | Renderer reading the game objects |
| Maze drawing | Walls drawn once on a cached surface | Stable frame time on 42x21 mazes | Redrawing every wall each frame |
| Highscores | JSON file, path from the configuration | Readable, easy to reset, no dependency | SQLite |
| Time over | The run is lost | Simple and clear for the player | Restart the level |
| Level clear | No normal pacgum left | Supers are bonuses, they may be hard to reach | All items eaten |
| Packaging | PyInstaller one-folder build, assets copied by the spec | Works on Linux without Python installed, simple to regenerate in a review | One-file build (slow start, temp extraction) |
| Distribution | itch.io, unlisted, pushed with butler | Free, matches the subject | Steam (fees, review process) |

## Architecture rules we set for ourselves

1. A layer only imports from the layers below it.
2. The renderer never changes game data.
3. Every value a reviewer may want to change is in a configuration or in a named constant.
4. A function never raises past its caller when a default is possible. Only `PacmanError` subclasses cross module borders.
5. Every public function has a docstring and type hints.
