# Ghost animation & file map

## Smoother ghost animation (ghosts only)

Ghost motion is a **glide** between cells: the logic jumps cell-by-cell, the draw position is interpolated with `_lerp`. Sprite frames are cycled separately.

| What feels “smooth” | Where to change | Knob |
|---|---|---|
| **Movement** (less teleports / softer glide) | `src/pacman/game.py` — class `PacmanPlay` | `GHOST_STEP_S` (default `0.26`) and `FRIGHTENED_STEP_S` (`0.36`). **Lower** = faster cells/sec, more updates per second → often feels smoother. Only ghosts use these (Pac-Man uses `PACMAN_STEP_S`). |
| **Sprite cycle** (legs / body frames) | `src/pacman/render/render_config.py` | `ghost_fps` (default `40.0`). Used in `game_screen._draw_entities`. Raise for faster animation; Pac-Man stays on `pacman_fps`. |
| **Draw position** | `src/pacman/game.py` — `to_game_view()` / `_lerp` | Already linear between cells; no extra smoothing unless you change the lerp curve. |

Most useful first step for “smoother ghosts only”: tune **`GHOST_STEP_S`** (and optionally **`ghost_fps`**). Do not touch `PACMAN_STEP_S` / `pacman_fps`.

---

## Every file that acts on ghosts

### Core behaviour / AI

| File | Role |
|---|---|
| **`src/pacman/entities/ghost/base.py`** | Abstract `Ghost`: states (`SCATTER` / `CHASE` / `FRIGHTENED` / `EATEN`), `update()`, path follow, `_wander()` when frightened, `frighten()` / `calm()` / `reset()`, house, blocked cells. |
| **`src/pacman/entities/ghost/blinky.py`** | Blinky target = Pac-Man’s cell (direct chase). |
| **`src/pacman/entities/ghost/pinky.py`** | Pinky target = 4 tiles ahead of Pac-Man. (Clyde / Inky are currently also `Pinky` instances in the factory.) |
| **`src/pacman/entities/ghost/__init__.py`** | Package exports. |
| **`src/pacman/entities/ghost/pathfinder/pathfinder.py`** | Pathfinder ABC. |
| **`src/pacman/entities/ghost/pathfinder/astar.py`** | A* used by ghosts. |
| **`src/pacman/entities/ghost/pathfinder/bfs.py`** | BFS alternative. |
| **`src/pacman/entities/factory.py`** | `create_entities()`: spawn positions (corners), builds Blinky + 3 Pinky-like ghosts. |
| **`src/pacman/entities/entity.py`** | Shared entity base + `nearest_open_cell` (spawn / targets). |

### Game loop (movement, collisions, respawn)

| File | Role |
|---|---|
| **`src/pacman/game.py`** | Owns ghosts for the run: `_ghost_steps`, `GHOST_STEP_S` / `FRIGHTENED_STEP_S`, `_interval()`, `_tick_entity()` (glide + `ghost.update()`), `_check_collisions()` (eat / die / `respawn_cooldown`), `_sync_fright()`, `_spawn_entities()`, `to_game_view()` → `GhostView` with `_lerp`. **Main place for smoother movement.** |

### Rendering / view

| File | Role |
|---|---|
| **`src/pacman/render/view_model.py`** | `GhostView` dataclass (`name`, `x`, `y`, `respawn_cooldown`, `edible`, …). |
| **`src/pacman/render/game_screen.py`** | `_draw_entities()`: picks sprite (`ghost.name` or `ghost_edible`), cycles frames with `ghost_fps`, blinks while `respawn_cooldown > 0`. **Main place for smoother sprite animation.** |
| **`src/pacman/render/render_config.py`** | `ghost_fps`, sprite folder keys (`blinky`, `pinky`, `inky`, `clyde`, `ghost_edible`, `ghost_eaten`). |
| **`src/pacman/render/assets.py`** | Loads / scales ghost sprite frames. |
| **`src/pacman/render/maze_viewer.py`** | Terminal / debug overlay (`GG` for ghosts). |
| **`src/pacman/render/__init__.py`** | Re-exports `GhostView`. |

### Config / scoring (ghosts as rules, not AI)

| File | Role |
|---|---|
| **`src/pacman/config/model.py`** | `ScoringConfig.ghost`, `LevelConfig.respawn_cooldown` (house wait after being eaten). |

### Peripheral / tests / terminal

| File | Role |
|---|---|
| **`term/main.py`**, **`term/render.py`** | Terminal experiment; may mention ghosts. |
| **`tests/conftest.py`**, **`tests/test_config.py`** | Config fixtures / scoring field `ghost`. |
| **`src/pacman/utils/constant.py`** | Any shared constants (check if ghost-related). |

---

## Practical map for “smoother ghosts only”

1. **Motion:** `game.py` → `GHOST_STEP_S` / `FRIGHTENED_STEP_S` (+ optionally how `_lerp` interpolates).
2. **Sprite flap:** `render_config.py` → `ghost_fps` (+ draw loop in `game_screen.py`).
