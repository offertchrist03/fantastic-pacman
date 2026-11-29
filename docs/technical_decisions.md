# Project Analysis and Technical Decisions

[Back to README](../README.md) · [Team organization](team_organization.md) · [Blocking points](blocking_points.md) · [Timeline](timeline.md)

## 1. pygame-ce as the graphics library

- **Context:** the game needs a window, images, text and keyboard input. The subject only allows functions that have an MLX equivalent.
- **Alternatives:** `pygame` (used first, replaced in `a8dc805`); terminal rendering (tried and dropped).
- **Choice:** `pygame-ce`.
- **Reasons:** a maintained fork of pygame with prebuilt wheels .
- **Consequences:** image transforms are written pixel by pixel to stay close to MLX, which is slow in Python, so results are cached.

## 2. Pydantic models with per-field fallback

- **Context:** configuration files may contain missing or invalid values.
- **Alternatives:** validating the whole model at once, which rejects everything on one error ; manual checks *(inferred)*.
- **Choice:** frozen Pydantic models; the loader validates field by field.
- **Reasons:** one bad value should not discard the rest; constraints are declared in one place.
- **Consequences:** the loader needs its own normalisation logic, and there are two sets of defaults.

## 3. Isolating the maze generator

- **Context:** the assigned package must be used unmodified and may be reinstalled.
- **Alternatives:** calling it directly from the game .
- **Choice:** a single adapter (`MazeFactory`) with a replaceable generator function, followed by the project's own validation and a read-only `Maze`.
- **Reasons:** the rest of the code does not depend on the external interface, and bad output is caught early.
- **Consequences:** an extra layer; the grid format (4-bit walls) is still shared with the viewer.

## 4. Walls on cell edges

- **Context:** the generator returns wall bitmasks, not wall tiles.
- **Alternatives:** expanding to a tile grid (done only for the terminal debug view).
- **Choice:** use the bitmasks directly for movement, search and drawing.
- **Reasons:** no conversion step and one representation .
- **Consequences:** the look differs from the arcade game; closed cells (value 15) need special handling.

## 5. A* as the default pathfinder

- **Context:** ghosts need paths to changing targets.
- **Alternatives:** BFS, which is implemented and interchangeable.
- **Choice:** A* with a Manhattan heuristic (`37f8428`).
- **Reasons:** shortest paths with usually fewer expanded cells than BFS .
- **Consequences:** with V open cells, A* is O(V log V) per search (bounded degree) against O(V) for BFS in the worst case. The implementation also initialises its tables over the whole maze on every call, which removes part of the practical gain.

## 6. Individual ghost targeting on a shared base class

- **Context:** ghosts should behave differently without duplicating movement and state code.
- **Alternatives:** identical chasing for all ghosts, which was reported as too hard at an early stage.
- **Choice:** `Ghost` handles states and movement; each subclass implements `_chase_target`, inspired by the arcade behaviour.
- **Consequences:** easy to extend. The behaviour is an adaptation, not a faithful copy (for example Pinky's retreat and random frightened movement).

## 7. Re-planning only at decision points

- **Context:** recomputing every step costs time and can make ghosts oscillate.
- **Alternatives:** a new search on every move .
- **Choice:** search when no path remains or at an intersection when the target changed; exclude the previous cell first.
- **Consequences:** fewer searches and steadier movement, at the cost of reacting slightly later.

## 8. Per-entity fixed steps with interpolated drawing

- **Context:** logic works on whole cells, display must be smooth and independent of frame rate.
- **Alternatives:** moving a fixed distance per frame; the early version was "too fast" (`29a382e`).
- **Choice:** an accumulator per entity; draw between the previous and current cell; test collisions on drawn positions.
- **Consequences:** speeds can differ per state. Step durations are class constants in `PacmanPlay`, not configurable.

## 9. View model between game and renderer

- **Context:** two people worked on logic and display.
- **Alternatives:** the renderer reading entities directly .
- **Choice:** `PacmanPlay.to_game_view()` produces a `GameView` each frame.
- **Consequences:** drawing code does not depend on entity internals. The snapshot shares item objects and the grid, and the two packages import from each other.

## 10. uv with a local wheel

- **Context:** reproducible installs including a package that is not taken from the index.
- **Alternatives:** pip with a requirements file .
- **Choice:** `uv`, `uv.lock`, a `[tool.uv.sources]` entry, wrapped by a Makefile.
- **Consequences:** reproducible environments with uv; pip users must install the wheel by hand.

## 11. PyInstaller one-folder build

- **Context:** players should not need a Python setup.
- **Alternatives:** one-file build ; distributing the Python package (`make build`).
- **Choice:** `pac-man.spec` collecting the assets into `dist/pac-man/`.
- **Consequences:** the whole folder must be shipped, and a build is needed per target platform.

## 12. JSON leaderboard

See [Highscore](../README.md#highscore) for behaviour.

- **Context:** a small persistent top 10 is required.
- **Alternatives:** a database or online service .
- **Choice:** one local JSON file.
- **Reasons:** no extra dependency, human-readable .
- **Consequences:** local only, easy to edit, and the structure must be validated on load.
