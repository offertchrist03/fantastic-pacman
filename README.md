*This project has been created as part of the 42 curriculum by mahendri, trakotoz.*

# Fantastic Pac-Man

A Pac-Man game written in Python with pygame-ce.

**Contents:** [Description](#description) · [Instructions](#instructions) · [Configuration](#configuration) · [Highscore](#highscore) · [Maze Generation](#maze-generation) · [Implementation](#implementation) · [General Software Architecture](#general-software-architecture) · [Project Management](#project-management) · [Resources](#resources)

---

## Description

### Original Pac-Man

Pac-Man is an arcade game released by Namco in 1980 and designed by Toru Iwatani. The player steers Pac-Man through a maze and clears it by eating every pac-dot while avoiding four ghosts: Blinky, Pinky, Inky and Clyde, each with its own way of hunting. A few large power pellets turn the ghosts vulnerable for a short time, so Pac-Man can eat them for bonus points. Touching a normal ghost costs a life.

### Fantastic Pac-Man

Fantastic Pac-Man keeps that loop and plays it on generated mazes. In each level you start near the centre, eat every pacgum before the timer runs out, and avoid the four ghosts.

- **Levels:** at least 10, played in order. The built-in configuration has 25, from 15×15 to 42×21 cells.
- **Pacgums:** a level is cleared when no regular pacgum is left. Super-pacgums are optional.
- **Super-pacgums:** four, placed near the corners. They make ghosts edible and slower.
- **Eaten ghosts:** return to their corner as a pair of eyes, wait for the level's cooldown, and come back as normal ghosts.
- **Lives and score:** both carry over from level to level.
- **Defeat:** losing the last life, or running out of time, ends the run.
- **Highscores:** a top 10 is shown on the main menu.
- **Cheat mode and level skip:** provided to make review and testing easier.

| Topic | Original arcade game | Fantastic Pac-Man |
|---|---|---|
| Maze | Fixed layout | Generated per level, with walls on cell edges |
| Time limit | None | One per level |
| Side tunnels | Yes | No (the outer border is closed) |
| Bonus fruit | Yes | No |
| Cheat mode | No | Yes |

### Controls

| Screen | Key | Action |
|---|---|---|
| Main menu | `Enter` | Start a game |
| Main menu | `H` or the HELP button | Instructions page |
| Main menu | `R` | Show `README.md` as plain text |
| Main menu | `Esc` | Quit |
| Text pages | `↑` `↓` / `W` `S`, `PageUp`, `PageDown`, mouse wheel | Scroll |
| Text pages | `Esc` | Back to the menu |
| Game | Arrow keys or `WASD` | Move Pac-Man |
| Game | `P` or `Space` | Pause / resume |
| Game | `Esc` | Abandon the run and return to the menu (also while paused) |
| Game | `C` | Toggle cheat mode |
| Game | `N` | Skip to the next level (works with or without cheat mode) |
| End screen | letters, digits, `Backspace` | Type your name |
| End screen | `Enter` / `Esc` | Save the score / skip |

Movement input is buffered: press a direction early and Pac-Man turns at the first opening.

**Cheat mode** makes Pac-Man invincible and ghosts edible. The walls turn orange and `CHEATED` replaces the life icons. The level timer keeps running, a ghost you have eaten comes back normal, and the score can still be saved.

---

## Instructions

### Requirements

- Python **3.12 or 3.13** (`>=3.12,<3.14`)
- A graphical display
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- `make` for the Makefile shortcuts
- The assigned maze generator wheel, `lib/mazegenerator-2.1.0-py3-none-any.whl`

| Runtime dependency | Constraint |
|---|---|
| `pygame-ce` | `>=2.5.8` |
| `pydantic` | `>=2.14.1` |
| `mazegenerator` | local wheel in `lib/` |

uv is configured never to build `pygame-ce` from source, so a prebuilt wheel must exist for your platform.

### Installation with uv

Install uv if you do not have it (see the [official guide](https://docs.astral.sh/uv/getting-started/installation/)):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then, from the repository root:

```bash
make install
```

This runs `uv sync` with the environment in `.venv-pac-man` and the cache in `.cache`. A plain `uv sync` also works, but uses uv's default `.venv` directory.

### Installation with pip

pip ignores the `[tool.uv.sources]` table, so install the local wheel **first**. Otherwise pip looks for `mazegenerator` on the package index and may not get the assigned package.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . --find-links ./lib/
```

Use the editable install (`-e`): the in-game README page is looked up relative to the source tree.

For the development tools (pip 25.1 or newer):

```bash
pip install --group dev
```

### Execution

With Make (installs first, then launches):

```bash
make run                          # uses data/config.json
make run ARGS=path/to/config.json
```

Inside an activated environment:

```bash
python3 pac-man.py config.json
pac-man config.json               # console script installed with the package
```

To activate the uv environment created by Make: `source .venv-pac-man/bin/activate`.

The program takes exactly one argument, the configuration file. If the argument count is wrong or the file does not exist, it prints the error and the usage line, then **starts with the built-in configuration**. There are no other command-line options.

### Development commands

| Command | What it does |
|---|---|
| `make` / `make help` | List the main targets |
| `make install` | Check for `python3` and `uv`, then `uv sync` |
| `make run` | Launch the game |
| `make debug` | Launch under `ipdb` |
| `make test` | `pytest tests` |
| `make lint` | `flake8` and `mypy` on `src` and `pac-man.py` |
| `make lint-strict` | `flake8` and `mypy --strict` |
| `make clean` | Remove Python, mypy and pytest caches |
| `make fclean` | `clean`, then remove `.venv-pac-man` and `log/` |
| `make re` | `fclean`, then `install` |
| `make build` | Build the distribution packages into `lib/` |
| `make build-app` | Build a standalone application with PyInstaller |
| `make run-app` | Run `dist/pac-man/pac-man` (built-in configuration) |
| `make clean-app` | Remove `dist/` and `build/` |
| `make add DEP=name` / `make remove DEP=name` | Add or remove a dependency |
| `make tree` | Show the dependency tree |

There is no formatting target.

> **Warning:** with the built-in configuration the leaderboard is stored in `log/`, so `make fclean` and `make re` delete it.

### Standalone build and distribution

`make build-app` uses [`pac-man.spec`](pac-man.spec) to produce a one-folder application in `dist/pac-man/`, with the game assets included. Distribute the entire folder.

A configuration file can be passed to the executable:

```bash
./dist/pac-man/pac-man config.json
```

Since `README.md` is not listed in the spec's data files, the README and LICENSE are copied manually into the standalone directory.

#### Build and launch the standalone application

The standalone application runs without Python or any installed dependency. Build it once, then start it like any other program.

1. Build the application from the root of the repository:

   ```bash
   make build-app
   ```

   PyInstaller reads [`pac-man.spec`](pac-man.spec) and writes the result to `dist/pac-man/`, with the game assets included.

2. Open the folder `dist/pac-man/` in your file manager.

3. Double-click the `pac-man` program.

4. Enjoy playing.

From a terminal, the same application can be started with:

```bash
make run-app
```

or directly, optionally with a configuration file:

```bash
./dist/pac-man/pac-man config.json
```

Notes:

- Keep the whole `dist/pac-man/` folder together. The program needs the files next to it and does not work if it is moved alone.
- Without an argument, the application starts with its built-in configuration.
- If a double-click does nothing on Linux, mark the file as executable (`chmod +x dist/pac-man/pac-man`) or enable "Run executable files" in the file manager settings.
- `make clean-app` removes `dist/` and `build/`.

### Public release

The game is publicly available on itch.io:

**[Fantastic Pac-Man – Download and Play](https://offertchrist03.itch.io/fantastic-pac-man)**

---

## Configuration

### Format

The file is a JSON object. A line whose first non-blank character is `#` is a comment. Comments at the end of a line, `//` and `/* */` are **not** supported. The file extension is not checked.

It has four sections: `game`, `scoring`, `storage` and `levels`. Unknown keys are ignored without a message.

### Two sets of defaults

Which default applies depends on what went wrong:

| Situation | Values used |
|---|---|
| No usable file: wrong argument count, missing or unreadable file, invalid UTF-8 or JSON, top level not an object | **Built-in configuration** (`DEFAULT_CONFIG` in `utils/constant.py`) for everything |
| Valid file, but a field is missing or invalid | **Model default** (`config/model.py`) for that field only, with a warning |

An out-of-range value is replaced by the model default; it is not clamped to the nearest limit.


### Parameter reference

All fields are optional except that `levels` must be a non-empty array.

**`game`**

| Key | Type | Constraint | Model default | Built-in | Meaning |
|---|---|---|---|---|---|
| `lives` | int | ≥ 1 | 3 | 8 | Lives per run |
| `level_max_time` | int | ≥ 1 | 90 | 240 | Seconds per level |
| `power_duration` | int | ≥ 1 | 10 | 10 | Seconds ghosts stay edible |

**`scoring`**

| Key | Type | Constraint | Model default | Built-in | Meaning |
|---|---|---|---|---|---|
| `pacgum` | int | ≥ 0 | 10 | 10 | Points per pacgum |
| `super_pacgum` | int | ≥ 0 | 20 | 50 | Points per super-pacgum |
| `ghost` | int | ≥ 0 | 50 | 200 | Points per eaten ghost |

**`storage`** (relative paths are resolved from the current working directory)

| Key | Type | Model default | Built-in | Meaning |
|---|---|---|---|---|
| `highscore_filename` | path | `log/leaderboard.json` | same | Leaderboard file |
| `used_config` | path | `log/used_config.json` | same | Copy of the configuration actually used |
| `error_path` | path | `log/traceback.log` | same | Traceback log (appended) |

**`levels[]`** (one object per level)

| Key | Type | Constraint | Model default | Meaning |
|---|---|---|---|---|
| `width` | int | 15 to 42 | 15 | Maze width in cells |
| `height` | int | 15 to 21 | 15 | Maze height in cells |
| `respawn_cooldown` | int | ≥ 0 | 1 | Seconds an eaten ghost waits at home |
| `pacgum` | int | ≥ 0 | 10 | Number of regular pacgums |
| `seed` | int or `null` | none | `null` | Maze and pacgum placement seed |

Level rules:

- **First level:** its `seed` is always replaced by `33`, whatever the file says.
- **Random mazes:** `null` (or `0`) gives a random maze each time.
- **Fewer than 10 levels:** the list is completed to 10 with model defaults and random seeds.
- **More than 10 levels:** all are kept.
- **Invalid entry:** an entry that is not an object becomes a default level.
- **Too many pacgums:** the count is reduced to the free cells, with a warning.

The built-in configuration defines 25 levels: sizes grow from 15×15 to 42×21, pacgums from 110 to 660, the respawn cooldown falls from 8 s to 0 s, and every level has a fixed seed.

Values are validated by Pydantic in its default (non-strict) mode, so compatible values are converted: `"5"` is accepted as `5`.

### Loading sequence

1. Check the command-line argument.
2. Read the file, blank out comment lines, parse the JSON.
3. Validate each field separately, so one bad value does not discard the rest.
4. Set the first level seed and complete the level list.
5. Build the immutable `Config` model.
6. Write it to `storage.used_config`.

### Example

A complete, valid file with 10 levels:

```json
# Fantastic Pac-Man configuration
{
  "game": { "lives": 3, "level_max_time": 120, "power_duration": 8 },
  "scoring": { "pacgum": 10, "super_pacgum": 50, "ghost": 200 },
  "storage": {
    "highscore_filename": "data/leaderboard.json",
    "used_config": "log/used_config.json",
    "error_path": "log/traceback.log"
  },
  # The seed of the first level is always replaced by 33
  "levels": [
    { "width": 15, "height": 15, "respawn_cooldown": 8, "pacgum": 110, "seed": 42 },
    { "width": 16, "height": 15, "respawn_cooldown": 7, "pacgum": 120, "seed": null },
    { "width": 17, "height": 16, "respawn_cooldown": 7, "pacgum": 140, "seed": null },
    { "width": 18, "height": 16, "respawn_cooldown": 6, "pacgum": 160, "seed": null },
    { "width": 19, "height": 17, "respawn_cooldown": 6, "pacgum": 180, "seed": null },
    { "width": 20, "height": 17, "respawn_cooldown": 5, "pacgum": 200, "seed": null },
    { "width": 21, "height": 18, "respawn_cooldown": 5, "pacgum": 220, "seed": null },
    { "width": 22, "height": 18, "respawn_cooldown": 4, "pacgum": 240, "seed": null },
    { "width": 23, "height": 19, "respawn_cooldown": 4, "pacgum": 260, "seed": null },
    { "width": 24, "height": 19, "respawn_cooldown": 3, "pacgum": 280, "seed": null }
  ]
}
```

---

## Highscore

The leaderboard is a JSON file chosen by `storage.highscore_filename`:

```json
[
  { "name": "ALICE", "score": 4200 },
  { "name": "BOB", "score": 1310 }
]
```

| Step | Behaviour |
|---|---|
| Load | Once, when the window opens. Parent directories are created. |
| Record | After a win or a loss, the end screen asks for a name. `Enter` saves, `Esc` discards. A run abandoned with `Esc` is not recorded. |
| Name | ASCII letters and digits, at most 10 characters, stored in upper case. An empty name becomes `ANON`. Spaces cannot be typed. |
| Rank | Sorted by score, highest first. Only the top 10 are kept. |
| Save | The whole list is rewritten after each recorded score. |
| Display | On the main menu. |

On load, names are cut to 10 characters and upper-cased, and identical name and score pairs are merged. A missing file gives an empty list. Invalid JSON gives an empty list and a warning, and the next save overwrites the file. A failed write prints a warning and the score stays in memory.

**Why a JSON file:** it needs only the standard library, requires no server or database, can be read and edited by hand, and is enough for a list of ten entries. It is local to one machine and has no protection against editing.

---

## Maze Generation

Mazes come from the assigned A-Maze-ing package, `mazegenerator`, used unmodified. Only `maze/factory.py` imports it.

### Responsibilities

| External package | This project |
|---|---|
| Generates the wall grid from a size and a seed | Chooses size and seed from the level, validates the result, wraps it, places items and entities |

### Contract used

```python
from mazegenerator import MazeGenerator

generator = MazeGenerator(size=(width, height), perfect=False, seed=seed)
grid = generator.maze  # list[list[int]], indexed grid[y][x]
```

- `perfect=False` asks for a maze with loops, so Pac-Man can escape.
- `seed` is only passed when it is neither `None` nor `0`.

### Wall encoding

Each cell is a 4-bit mask. A set bit means a wall on that side.

| Bit value | Side | Step `(dx, dy)` |
|---|---|---|
| 1 | North | `(0, -1)` |
| 2 | East | `(1, 0)` |
| 4 | South | `(0, 1)` |
| 8 | West | `(-1, 0)` |

A cell with value `15` is closed on all sides. It is treated as a solid block: nothing is placed on it and nothing walks on it.

### Validation

`validate_grid` rejects an empty grid, rows of different lengths and values outside 0 to 15. `validate_playable` then requires:

- at least 9 open cells;
- every passage to be open from both sides;
- a closed outer border;
- all open cells to be connected (checked with a breadth-first search);
- enough loops: `edges - open_cells - 1 >= 1`.

A grid that fails raises `MazeError` and the game closes with a message; it does not retry with another seed.

### Internal representation

`MazeFactory.generate()` returns a `Maze`, which copies the grid into nested tuples and offers `in_bounds`, `has_wall`, `is_solid`, `neighbors` and `open_cells`. The factory accepts a replacement generator function with the same signature (`MazeGeneratorFunc`).

### Placement

"Nearest open cell" means smallest Manhattan distance, ties broken by row then column.

| Element | Position |
|---|---|
| Pac-Man | Open cell nearest `(width // 2, height // 2)` |
| Blinky / Inky | Nearest the top-left / top-right corner |
| Clyde / Pinky | Nearest the bottom-left / bottom-right corner |
| Super-pacgums (4) | Nearest each corner |
| Pacgums | Random open cells, shuffled with the level seed |

A pacgum generated under Pac-Man's start cell is removed without awarding points.

---

## Implementation

### Game loop and timing

Each frame, capped at 60 FPS, the renderer processes events, calls `PacmanPlay.update(dt)`, takes a `GameView` snapshot and draws it.

Game logic works on whole cells. Each entity has its own accumulator that triggers one move per interval, and the drawn position slides between the two cells:

| Entity state | Seconds per cell |
|---|---|
| Pac-Man | 0.22 |
| Ghost | 0.26 |
| Frightened ghost | 0.36 |
| Eaten ghost (eyes) | 0.12 |

This keeps speed independent of the frame rate. `dt` is capped at 0.1 s so a stalled window cannot make entities jump several cells. A pacgum is eaten when Pac-Man visually arrives on it. After a start, a new level or a lost life there is a 1.5 s "get ready" freeze.

### State

- **Run state** (`PlayState`): `RUN`, `CHEATED`, `WIN`, `LOSE`, plus the initial `PAUSE`.
- **Page** (`Page`): menu, instructions, README, game, win, lose.
- **Pause:** a flag in the renderer, which stops calling `update`.

### Movement and collisions

Pac-Man remembers the requested direction and applies it when the way is free. A collision happens when the **drawn** centres of Pac-Man and a ghost are closer than 0.6 cell. Testing drawn positions means two entities swapping cells cannot pass through each other.

- Frightened ghost: it is eaten and heads home.
- Normal ghost: Pac-Man loses a life and everyone returns to the start positions. Eaten items stay eaten and the level timer is not reset.

Ghosts do not block each other and can share a cell.

### Ghost behaviour

| Ghost | Chase target |
|---|---|
| Blinky | Pac-Man's cell |
| Pinky | 4 cells ahead of Pac-Man. If the two are heading straight at each other, she first retreats for a few steps |
| Inky | Take the point 2 cells ahead of Pac-Man, then double the vector from Blinky to that point |
| Clyde | Pac-Man when more than 8 cells away; otherwise he goes home, then wanders from there |

Pinky and Inky switch to Pac-Man's own cell when their computed target is the same as the previous one. Targets outside the maze or inside a solid block are moved to a valid cell.

| State | Behaviour |
|---|---|
| Scatter | Paces between the cells next to its home corner |
| Chase | Follows the table above |
| Frightened | Moves to a random neighbour, avoiding reversing when possible. It does not actively flee |
| Eaten | Follows a path home, waits `respawn_cooldown` seconds, then rejoins |

`GhostScheduler` alternates scatter and chase for all ghosts:

| Phase | S | C | S | C | S | C | S | C | final |
|---|---|---|---|---|---|---|---|---|---|
| Seconds | 7 | 21 | 7 | 21 | 5 | 41 | 5 | 50 | chase, endless |

The schedule restarts with each level, is not reset when a life is lost, and is frozen while a super-pacgum is active.

### Pathfinding

Ghosts use **A\*** with a Manhattan heuristic and unit step cost; on a four-direction grid the heuristic never overestimates, so paths are shortest. A ghost recomputes its path when it has none, or when it stands on an intersection and its target has changed. The previous cell is excluded to avoid turning back; if that leaves no path, the search is retried without the restriction. A breadth-first search with the same interface is also available but is not used by default.

### Scoring and progression

Points come only from pacgums, super-pacgums and ghosts, and never decrease. Clearing a level generates the next maze, new entities and a fresh timer; score and lives are kept. Clearing the last level wins the game.

### Rendering and input

Everything is drawn with pygame-ce. Walls are rendered once per level into a cached surface and merged into long segments; only items and sprites change each frame. Scaled sprites and rendered text are cached. A sprite or font that cannot be loaded is replaced by a placeholder or the default font, with a warning.

### Error handling

- All project errors derive from `PacmanError`.
- Configuration problems are reported and replaced by defaults where possible.
- Errors that stop the game are printed as one line, without a traceback, and the traceback is appended to `storage.error_path`.
- `Ctrl+C` exits quietly.

---

## General Software Architecture

```text
.
├── pac-man.py            # launcher
├── pac-man.spec          # PyInstaller build
├── Makefile
├── pyproject.toml
├── lib/                  # assigned mazegenerator wheel
├── data/                 # configuration and data files
├── docs/                 # project management documents
├── tests/
└── src/pacman/
    ├── core.py           # application setup and top-level loop
    ├── game.py           # PacmanPlay: rules and run state
    ├── cli/              # argument check, console reporter
    ├── config/           # Pydantic models
    ├── setup/            # parser, loader, file logger
    ├── maze/             # generator adapter, Maze, validation
    ├── entities/         # Pac-Man, ghosts, pathfinding, scheduler
    ├── render/           # window, pages, drawing, view model
    ├── utils/            # errors, constants, terminal colours
    └── assets/           # fonts, sprites, images, in-game text
```

```mermaid
flowchart TD
    Core["core.Pacman"] --> Setup["setup: ConfigLoader, Logger"]
    Setup --> Config["config: Config"]
    Core --> Play["game.PacmanPlay"]
    Core --> Renderer["render.Renderer"]
    Renderer -- "update, steer, restart,<br/>toggle_cheat, up_level" --> Play
    Play -- "GameView" --> Renderer
    Play --> Factory["maze.MazeFactory"]
    Factory --> Ext["mazegenerator (external)"]
    Factory --> Maze["maze.Maze"]
    Play --> Entities["entities: Pacman, Ghosts, Scheduler"]
    Entities --> Maze
    Entities --> Path["Pathfinder: AStar, BFS"]
    Renderer --> HS[("leaderboard JSON")]
```

### Main abstractions

| Type | Role |
|---|---|
| `Pacman` (`core`) | Wires configuration, game and renderer; top-level error handling |
| `PacmanPlay` | Single owner of the run: level, score, lives, timers, items, entities |
| `Entity` → `Pacman`, `Ghost` | Grid movement. `core.Pacman` and `entities.Pacman` are different classes |
| `Ghost` → `Blinky`, `Pinky`, `Inky`, `Clyde` | Shared state machine; subclasses choose the chase target |
| `Pathfinder` → `AStar`, `BFS` | Interchangeable search algorithms |
| `GhostScheduler` | Shared scatter/chase clock |
| `Maze`, `MazeFactory` | Read-only maze and its construction |
| `Renderer` | Window, page navigation, input and highscores |
| `GameView` | Per-frame description of what to draw |

### Design points

- **Logic and drawing are separated:** entities and rules never draw. The renderer draws from `GameView` and changes the game only through `PacmanPlay` methods.
- **Packages depend on each other in one place:** `game` imports the view types from `render`, and `render.renderer` imports `game`. `Renderer` is loaded lazily to avoid an import cycle.
- **The external generator is isolated** behind `MazeFactory`.
- **Configuration is immutable** once loaded (frozen models).
- **Time is passed in** (`dt`) rather than read from the clock by the game logic, so pausing also pauses ghost schedules.
- **`RenderConfig`** holds layout and colours. It also contains unused placeholder gameplay values; only its `highscore_file` is set from the game configuration.

---

## Project Management

The project was developed by two people using Git, with personal branches (`mahendri`, `trakotoz`) merged into the shared history. Details are in [`docs/`](docs/):

- [Team organization](docs/team_organization.md)
- [Blocking points and conflicts](docs/blocking_points.md)
- [Timeline and milestones](docs/timeline.md)
- [Technical decisions](docs/technical_decisions.md)
- [Acceptance Test plan](docs/acceptance_test_plan.md)

---

## Resources

### Documentation

- [Python](https://docs.python.org/3/) and [`heapq`](https://docs.python.org/3/library/heapq.html)
- [pygame-ce](https://pyga.me/docs/)
- [Pydantic](https://docs.pydantic.dev/)
- [uv](https://docs.astral.sh/uv/)
- [PyInstaller](https://pyinstaller.org/en/stable/)
- [itch.io butler](https://itch.io/docs/butler/)
- [flake8](https://flake8.pycqa.org/) and [mypy](https://mypy.readthedocs.io/)

### Learning resources

- [The Pac-Man Dossier, ghost behaviour](https://pacman.holenet.info/)
- [Pac-Man ghost AI explained](https://www.reddit.com/r/programming/comments/ccvvbm/pacman_ghost_ai_explained/)
- [Red Blob Games, introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html)
- [Game Programming Patterns, Game Loop](https://gameprogrammingpatterns.com/game-loop.html)
- [Glenn Fiedler, Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/)

### Project-specific tools

- The `mazegenerator` wheel in `lib/`
- `uv` and `uv.lock` for the environment
- `pytest` for the tests, PyInstaller and `pac-man.spec` for the standalone build

### AI usage

| Task | AI involvement |
|---|---|
| Tests of the configuration loader | Help from Claude (recorded in commit `7222acd`) |
| This README and the documents in `docs/` | Creation of  template |

