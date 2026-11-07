_This project has been created as part of the 42 curriculum by mahendri._

# PAC-MAN

## Description

Developer guide of the PAC-MAN game: how the code is organised, which rules
must not be broken, and where to change each behaviour. The player-facing
documentation is `README.md` and `assets/text/PLAYER_INSTRUCTION.md`.

The game is a Python 3.12 application (pygame window, pydantic configuration,
generated mazes, ghosts driven by A*). It is split in layers; a layer only
imports from the layers listed on its right.

```
core.py        orchestration: banner, config loading, window loop
  |
  +-- setup/   parser.py (JSON with '#' comments) -> loader.py (defaults) -> logger.py
  +-- cli/     argument.py (one config path), reporter.py (timestamped logs)
  +-- game.py  PacmanPlay: rules, game loop, score, lives, items, collisions
  |     +-- maze/      Maze (immutable grid), MazeFactory, validation
  |     +-- entities/  Entity -> Pacman, Ghost -> Blinky, Pinky; pathfinders
  |     +-- render/view_model.py   read-only data sent to the renderer
  +-- render/  Renderer (window, pages), GameScreen (HUD, sprites),
               MazeViewer (walls, pacgums), AssetBank, TextRenderer
  +-- config/  pydantic models: Config, GameConfig, ScoringConfig, ...
  +-- utils/   errors, ANSI syntax, ASCII banners
```

**Data flow of one run**

1. `python -m pacman <config.json>` calls `pac_run()` in `__main__.py`, which
   calls `Pacman().run()` in `core.py`.
2. `core.py` validates the argument, loads the configuration (`ConfigLoader`),
   builds `PacmanPlay(config)` (level 1 is generated immediately) and gives it
   to `Renderer(pacman_play=...)`.
3. `Renderer.run_menu_loop()` shows the menu, instructions and README pages.
   ENTER returns `Page.GAME`; `Renderer.run_game_loop()` then runs the game.
4. Each game frame is: events, `PacmanPlay.update(dt)`, `PacmanPlay.to_game_view()`,
   drawing. The logic never draws and the drawing never changes the logic.
5. When the run ends (WIN or LOSE) the end page asks for a name and writes the
   leaderboard; a fresh run is created and the menu is shown again.

**Responsibility of each module**

| Module | Responsibility |
|---|---|
| `game.py` | Single owner of the game state. Fixed-step clocks, eating, power pellets, collisions, lives, levels, cheat mode, `GameView` snapshot. |
| `entities/entity.py` | `Entity` base class, `EntityDirection`, `nearest_open_cell()`, `intersection()`. |
| `entities/pacman.py` | Pac-Man movement rules: buffered turning, one cell per `update()`. |
| `entities/ghost/base.py` | `Ghost`: states, targeting, path planning, frightened wandering, blocked cells. |
| `entities/ghost/blinky.py`, `pinky.py` | Only `_get_target()`: where the ghost wants to go. |
| `entities/ghost/pathfinder/` | `Pathfinder` interface, `AStar` (used), `BFS` (unused). |
| `entities/factory.py` | `create_entities(maze)`: spawn points and wiring. |
| `maze/` | Grid type, wall bitmask, generation through `mazegenerator`, validation. |
| `render/view_model.py` | Dataclasses the renderer reads: `GameView`, `PacmanView`, `GhostView`, `Item`, enums. |
| `render/renderer.py` | Window, pages, keyboard, loops, leaderboard persistence. |
| `render/game_screen.py` | HUD and in-game drawing, sprite placement. |
| `render/maze_viewer.py` | Neon walls (cached surface), pacgums, terminal dump. |
| `render/assets.py` | Image loading, pixel helpers, sprite and image cache. |
| `render/config.py` | Every colour, font, layout box and animation speed of the renderer. |
| `config/model.py` | Gameplay configuration schema and defaults. |

**Main design decisions**

- Speed is expressed in seconds per cell, not in cells per frame. The game
  speed does not depend on the frame rate.
- The logic works on whole cells; the renderer receives fractional positions
  (interpolation) so that movement is smooth.
- What is drawn and what the rules do agree: Pac-Man eats a pacgum when he
  visually reaches it; ghost contact is measured on drawn positions.
- Ghost state (frightened or not) is derived every frame from two facts
  (power pellet active, cheat mode) instead of being toggled by events.
- Two ghosts never share a cell: each ghost forbids the cells claimed by the
  others.

## NB

**Invariants. Do not break them without reading the reason.**

1. `Entity.update()` moves an entity by at most one cell and never decides
   *when* it is called. Timing belongs to `PacmanPlay` (`_Stepper`).
2. `GameView.grid` must be the same list object for the whole level
   (`PacmanPlay._grid`, built once in `play_maze()`). `GameScreen` keeps one
   `MazeViewer` per grid identity; a new list every frame rebuilds the cached
   walls every frame.
3. `GameView.items` are the same `Item` objects as `PacmanPlay.items`. The
   viewer reads `Item.eaten` live; do not copy items per frame.
4. The renderer never mutates a `GameView`.
5. `_Stepper.interval` is the duration of the glide in progress. Change an
   entity speed only when a new glide starts (done in `_run_stepper`), never
   in the middle of one, otherwise the sprite jumps.
6. A pathfinder only accepts open (non-solid) cells. Every spawn point and
   every ghost target goes through `nearest_open_cell()` / `Ghost._sanitize()`.
   The centre of the maze is usually a solid block.
7. Each ghost claims its logic cell and the cell its current glide started
   from (`PacmanPlay._claimed_by_others`). Claiming both keeps drawn sprites
   at least one tile apart.
8. `view_model` is imported by `game.py` at module level. This is safe only
   because `render/__init__.py` loads `Renderer` lazily (`__getattr__`).
   Importing `renderer` from `render/__init__.py` would create an import cycle
   (`game` -> `render` -> `renderer` -> `game`).
9. `GhostView.name` is the lower-cased entity name and must match a key of
   `RenderConfig.sprites` (`blinky`, `pinky`, `inky`, `clyde`).

**Tuning values**

| Value | Where | Default | Effect |
|---|---|---|---|
| `PACMAN_STEP_S` | `PacmanPlay` | 0.22 | Seconds per cell for Pac-Man (about 4.5 cells/s). |
| `GHOST_STEP_S` | `PacmanPlay` | 0.26 | Seconds per cell for a ghost. |
| `FRIGHTENED_STEP_S` | `PacmanPlay` | 0.36 | Seconds per cell for a frightened ghost. |
| `HIT_RADIUS` | `PacmanPlay` | 0.6 | Distance in tiles under which Pac-Man and a ghost touch. |
| `READY_FREEZE_S` | `PacmanPlay` | 1.5 | Pause after spawn or after losing a life. |
| `GHOST_RESPAWN_S` | `PacmanPlay` | 3.0 | Time an eaten ghost waits in its house. |
| `MAX_DT` | `PacmanPlay` | 0.1 | Longest frame the logic accepts (window drag, breakpoint). |
| `lives` | `GameConfig` | 3 | Lives per run. |
| `level_max_time` | `GameConfig` | 90 | Seconds per level; reaching 0 loses the run. |
| `pacgum_count` | `GameConfig` | 42 | Normal pacgums per level. |
| `power_duration` | `GameConfig` | 10 | Seconds ghosts stay frightened after a super pacgum. |
| `pacgum`, `super_pacgum`, `ghost` | `ScoringConfig` | 10, 20, 50 | Points. |
| number of super pacgums | `PacmanPlay.play_maze` | 4 | Hard-coded (`super_count = 4`). |
| `levels` | `Config` | 10 minimum | Maze size and seed per level; the run is won after the last one. |

**Behaviour to know**

- Cheat mode (key C): Pac-Man cannot be hurt, the maze turns orange, the
  `CHEATED` label replaces the hearts, and ghosts are always frightened
  (edible). Touching a frightened ghost scores `scoring.ghost` points and
  sends it back to its house; it is frightened again when it leaves.
  Score earned while cheating is counted and can be registered.
- Frightened ghosts wander randomly (no turn back unless in a dead end).
- A ghost boxed in by other ghosts waits. Two ghosts facing each other in a
  one-cell-wide corridor can block each other until Pac-Man moves and their
  targets change.
- ESC during a game abandons it: `PacmanPlay.restart()` creates a new run
  (new maze, score, lives, timer) before returning to the menu.
- The first draw of a sprite size or direction, and of the end-page images,
  runs pure-Python scaling (`scale_surface`, `rotate_cw`) and takes a moment;
  results are cached afterwards.
- The maze is printed in the terminal each time a level is generated
  (`MazeViewer.display_terminal()` in `play_maze`).

**Known issues and technical debt**

- `maze/validation.py`: `loops = edges - cells - 1` is not the cycle count
  (`edges - cells + 1`); the current test demands two independent loops.
- `maze/factory.py`: `if seed:` treats seed `0` as "no seed"; use
  `seed is not None`.
- `entities/ghost/pathfinder/bfs.py`: `while queue is not None` never ends on
  an unreachable goal, and `invalid_move` is mandatory unlike in `AStar`.
- Three direction types exist: `maze.Direction` (IntFlag wall bits),
  `entities.entity.EntityDirection`, `render.view_model.Direction`.
  Conversions live in `entities/pacman.py` and `game.py`.
- The leaderboard path comes from `RenderConfig.highscore_file`
  (`<repo>/data/leaderboard.json`). `Renderer` is built without a render
  configuration in `core.py`, so `StorageConfig.highscore_filename` is not used.
- Leaderboard loading removes identical (name, score) pairs
  (`list(set(scores))` in `Renderer._load_highscores`).
- Scatter behaviour, Inky and Clyde are not implemented; the ghost default
  state is `SCATTER` but it behaves like `CHASE`.
- `assets/text/PLAYER_INSTRUCTION.md` and `DEFAULT_INSTRUCTIONS` (in
  `render/config.py`) must be kept in sync with the controls table below;
  `DEFAULT_INSTRUCTIONS` does not mention SPACE (pause) or C (cheat).
- The `term/` directory is a separate terminal version; `Maze.term_maze()`
  imports it lazily.

## Instructions

### Prerequisites

- Python 3.12 or newer (the `type` statement is used in `maze/types.py` and `entities/entity.py`)
- pygame 2.x (mouse wheel events are used)
- pydantic 2.x (`model_fields`, `ConfigDict`)
- `mazegenerator` wheel provided in `lib/mazegenerator-2.1.0-py3-none-any.whl`
- Assets in `src/pacman/assets/` (sprites, fonts, images, texts)
- Optional: `uv` (a `uv.lock` is present), `pytest` (a `conftest.py` is present), PyInstaller (`pacman.spec`)

### Compilation / Build

```
pip install lib/mazegenerator-2.1.0-py3-none-any.whl
pip install pygame pydantic
```

The project is run from sources; there is no compilation step. Refer to the
`Makefile` and `pyproject.toml` for the targets and entry points defined by
the project, and to `pacman.spec` for the PyInstaller bundle.

### Available Commands

- `PYTHONPATH=src python -m pacman data/config.json` - run the game with a configuration file (exactly one argument, an existing file)
- `PYTHONPATH=src python -m pytest tests/` - run the test suite
- `python -m py_compile src/pacman/game.py` - quick syntax check of a modified file
- `SDL_VIDEODRIVER=dummy PYTHONPATH=src python script.py` - run pygame code without a window (simulations, screenshots)

### Using the Project / Library

**Controls**

| Context | Key | Action |
|---|---|---|
| Menu | ENTER | Start the game |
| Menu | H or click HELP | Instructions page |
| Menu | R | README page |
| Menu | ESC | Quit |
| Instructions / README | ESC | Back to the menu |
| Instructions / README | arrows, W/S, Page keys, mouse wheel | Scroll |
| Game | arrows or WASD | Steer Pac-Man (buffered) |
| Game | P or SPACE | Pause (screen at 60 % brightness) |
| Game | C | Toggle cheat mode |
| Game | ESC | Abandon the run (a new one is created) and go to the menu |
| End page | letters and digits | Type the name (upper-cased, `name_max_length` characters) |
| End page | BACKSPACE | Erase |
| End page | ENTER | Save name and score, back to the menu |
| End page | ESC | Skip, back to the menu |

**One game frame** (`Renderer.run_game_loop`)

1. `handle_game_events()`: keyboard to `PacmanPlay.steer()`, `toggle_cheat()`, pause, ESC.
2. `begin_frame()`: clock tick (returns `dt`), background.
3. `PacmanPlay.update(dt)` (skipped while paused).
4. `PacmanPlay.to_game_view()`: read-only snapshot with interpolated positions.
5. `show_game(view)`: `GameScreen.draw` (HUD, maze, items, ghosts, Pac-Man), pause filter if paused.
6. `present()`, then the end-of-run check.

**Inside `PacmanPlay.update(dt)`**

1. Clamp `dt` to `MAX_DT`. During the "get ready" freeze nothing moves.
2. Decrease the level time; at 0 the run is lost.
3. Decrease the power timer, then `_sync_fright()`.
4. For Pac-Man, then each ghost, `_run_stepper()` accumulates `dt`. Each time a
   glide ends (`acc >= interval`):
   - Pac-Man eats what is on his cell (`_collect`); the last pacgum calls `up_level()`.
   - the next glide starts: the speed is chosen, `src` is stored, then
     `entity.update()` picks the next cell. A ghost first receives the cells
     claimed by the other ghosts (`set_blocked`).
5. `_check_collisions()` measures the distance between drawn positions.
   Frightened ghost: score and return to the house. Otherwise: lose a life
   (or nothing in cheat mode).
6. `_sync_fright()` again, so a ghost leaving its house is never one frame late.

**Ghost behaviour** (`entities/ghost/base.py`)

- `update()`: frightened ghosts wander; others compute a target
  (`_get_target`, then `_sanitize`), re-plan at decision points
  (`_is_decision_point`: no plan, target changed at an intersection), then
  `_move()` consumes one cell of the plan.
- `_update_path()` forbids the previous cell (no U-turn) and the blocked cells;
  in a dead end it retries allowing the U-turn but still avoiding other ghosts.
- `_move()` refuses to enter a blocked cell and drops the plan.
- Blinky targets Pac-Man's cell. Pinky targets four cells ahead of Pac-Man
  (`Entity.direction`), snapped to the nearest open cell.

**How to modify the code**

1. **Change speeds or feel.** Edit the constants of `PacmanPlay`. Keep
   `PACMAN_STEP_S` smaller than `GHOST_STEP_S` if ghosts must be slower than
   Pac-Man. Per-frame movement must stay well below `HIT_RADIUS`.
2. **Change gameplay values** (lives, time, pacgum count, points, power
   duration). Edit `config/model.py` defaults or the JSON file. A new field in a
   `ConfigModel` is picked up automatically by `ConfigLoader` (it iterates
   `model_fields`, applies defaults and reports invalid values).
3. **Add a ghost (Inky, Clyde).**
   - Create `entities/ghost/inky.py` with a class deriving from `Ghost` and a
     `_get_target()`; export it in `entities/ghost/__init__.py`.
   - Instantiate it in `entities/factory.py` (`nearest_open_cell` for the
     spawn, name `"Inky"`, `sprite_name="inky"`) and add it to the returned tuple.
   - Nothing else changes: `PacmanPlay`, claims, view and sprites handle any
     number of ghosts (the sprite keys already exist in `RenderConfig.sprites`).
4. **Add a ghost behaviour (scatter, new state).** Add the state to
   `GhostState`, handle it at the top of `Ghost.update()` like `FRIGHTENED`, and
   set it from `PacmanPlay`. Derive it from facts every frame as `_sync_fright`
   does, rather than toggling it at events.
5. **Add a collectible.** Add a value to `ItemKind` (`view_model.py`), place
   it in `PacmanPlay.generate_items` (`_take`), apply its effect in
   `PacmanPlay._collect`, and draw it in `MazeViewer._draw_items`.
6. **Change a rule** (time out costs a life instead of the run, lives bonus,
   level-clear bonus). All rules are in `game.py`: `update`, `_collect`,
   `_check_collisions`, `decrease_health`, `up_level`.
7. **Change colours, fonts, layout.** Edit `render/config.py` only: palette,
   `hud_box`, `play_box`, end-page positions (`end_*`, all vertical values are
   centres), `name_box`, animation speeds (`pacman_fps`, `ghost_fps`). Lengths
   are written with `px()` (scaled from the 1480-wide mockup to 1280x720).
8. **Change the maze look.** `MazeViewer._build_static`: the four `layers`
   (halo, glow, body, core) control the neon effect, `_mix` blends colours
   (no alpha is used on purpose, to stay portable to an MLX image buffer).
   Cheat colours are `color_wall_cheat` and `color_super_cheat`.
9. **Change the HUD.** `GameScreen`: `_rebuild_hud_zones` (zone widths),
   `_draw_lives`, `_draw_title_level`, `_draw_stats`. The `CHEATED` label is
   drawn in `_draw_lives`.
10. **Add or change a key.** `_KEY_DIRECTION` and `Renderer.handle_game_events`
    for the game, `handle_menu_events` for the menu, `run_end_loop` for the end
    page. Update the controls in `PLAYER_INSTRUCTION.md`.
11. **Add a page.** Add a value to `Page`, a `show_<page>()` method, an event
    handler, and route it in `run_menu_loop` or the game loop. The end page
    (`show_end`, `run_end_loop`) is a complete example.
12. **Change the leaderboard.** `Renderer.save_highscore` and
    `_load_highscores`; size `max_highscores`, name length `name_max_length`
    in `RenderConfig`.
13. **Change the maze generation.** `maze/factory.py` (`default_generator`) and
    `maze/validation.py`. Any callable matching `MazeGeneratorFunc` can be
    passed to `MazeFactory(generator=...)`.

**Before committing a change**

1. Run the game and play a level; press C, P and ESC once each.
2. Check the invariants listed in the NB section, in particular items 2, 5 and 7.
3. Run the tests, and run a headless simulation (see the example below) after
   any change to `game.py` or `entities/`.

### Example Usage

Headless simulation of the game logic (no window, no renderer):

```python
import random
from pacman.config import Config
from pacman.game import PacmanPlay, PlayState
from pacman.render.view_model import Direction

play = PacmanPlay(Config())          # generates level 1
rng = random.Random(1)

for frame in range(60 * 60):         # one simulated minute at 60 fps
    if frame % 12 == 0:
        play.steer(rng.choice(list(Direction)))
    play.update(1 / 60)
    view = play.to_game_view()       # what the renderer would draw
    if play.state in (PlayState.WIN, PlayState.LOSE):
        break

print(play.state, play.score, play.current_life, play.level)
```

Skeleton of a new ghost:

```python
# entities/ghost/clyde.py
from .base import Ghost
from ..entity import Entity, Position, EntityDirection
from ...maze import Maze
from .pathfinder import Pathfinder


class Clyde(Ghost):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str,
        pathfinder: Pathfinder,
        pacman: Entity,
        sprite_name: str = "default",
        entity_direction: EntityDirection = EntityDirection.UP,
    ) -> None:
        super().__init__(
            start_position, maze, name, pathfinder,
            sprite_name, entity_direction
        )
        self.__pacman = pacman

    def _get_target(self) -> Position:
        # Any cell: the base class snaps it to an open cell if needed.
        return self.__pacman.position
```

Registering it in `entities/factory.py`:

```python
clyde = Clyde(
    nearest_open_cell(maze, (0, height - 1)),
    maze, "Clyde", finder, pacman, sprite_name="clyde"
)
return pacman, (blinky, pinky, clyde)
```

Changing a speed and the cheat colour:

```python
# game.py
PACMAN_STEP_S: float = 0.18

# render/config.py
color_wall_cheat: Color = (255, 60, 0)
```

## Resources

- Official documentation
  - Python: https://docs.python.org/3/
  - pygame: https://www.pygame.org/docs/
  - pydantic: https://docs.pydantic.dev/
- Learning resources
  - Game Programming Patterns, "Game Loop": https://gameprogrammingpatterns.com/game-loop.html
  - Glenn Fiedler, "Fix Your Timestep": https://gafferongames.com/post/fix_your_timestep/
  - The Pac-Man Dossier (ghost targeting rules): https://pacman.holenet.info/
  - A* and breadth-first search references for grid pathfinding
- Project-specific tools
  - `mazegenerator` wheel (`lib/`), maze generation
  - `uv` (`uv.lock`), dependency management
  - `pytest` (`tests/`), unit tests of maze, configuration and generator
  - PyInstaller (`pacman.spec`), standalone bundle
  - `assets/text/RENDER_CHART.md`, renderer layout reference

### AI Usage in This Project

- Documentation: this guide and the docstrings of the game loop, entities and renderer were drafted with an AI assistant from the source code, then checked against the behaviour of the program.
- Code review: an AI assistant reviewed the architecture (module dependencies, import cycle, validation and pathfinding defects listed in the NB section) and produced the implementation of the game loop, ghost rules, end page, cheat mode and maze viewer, which were exercised with headless simulations.
- Concept clarification: fixed-timestep loops, interpolation between logic and rendering, A* with forbidden cells, and cycle counting in maze validation were explained with an AI assistant.
