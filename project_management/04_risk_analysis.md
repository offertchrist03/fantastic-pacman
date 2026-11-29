# Risk analysis

Probability and impact are rated 1 (low) to 3 (high). Score is probability times impact.

| # | Risk | P | I | Score | Mitigation | Status |
|---|---|---|---|---|---|---|
| R1 | The assigned maze generator is replaced during the review and behaves differently | 2 | 3 | 6 | Only `MazeGenerator(size, perfect, seed).maze` is used. The generator is injected, and every maze is validated before play. | Handled |
| R2 | A generated maze is not playable (no loop, unreachable cells, solid centre) | 2 | 3 | 6 | `validate_grid` and `validate_playable`. Spawns go through `nearest_open_cell`. A failure raises `MazeError` instead of starting a broken level. | Handled |
| R3 | The reviewer changes the configuration with invalid values | 3 | 3 | 9 | Field by field validation, defaults, warnings, unknown keys ignored, tests on random garbage | Handled, one crash found on empty `levels` |
| R4 | The game crashes with a traceback during the defense | 2 | 3 | 6 | `Pacman.run()` catches everything, prints a short message, writes the traceback to a log file | Handled |
| R5 | Ghosts block each other or Pac-Man in a corridor | 3 | 2 | 6 | Cells claimed by other ghosts are forbidden, dead-end retry allows a U-turn | Mostly handled, a rare mutual block can last a few seconds |
| R6 | Frame rate drops on large mazes | 2 | 2 | 4 | Cached wall surface, cached text, cached scaled sprites, clamped `dt` | Handled |
| R7 | First display of a sprite is slow (pure Python scaling) | 3 | 1 | 3 | Results cached, small sprites | Accepted |
| R8 | The standalone build misses assets or does not start on another machine | 2 | 3 | 6 | Spec copies `src/pacman/assets`. Build is regenerated from scratch with `make build-app` and run with `make run-app`. | Open until tested on a clean machine |
| R9 | The leaderboard file is missing, corrupt, or not writable | 2 | 2 | 4 | Missing and invalid files give an empty list, write errors only warn | Handled |
| R10 | One of us cannot explain a module during the review or the recode step | 2 | 3 | 6 | Each module is explained to the other during pairing sessions. Docstrings state the reasons, not only the actions. | Ongoing |
| R11 | Documentation drifts from the code | 3 | 2 | 6 | Documentation is written last, from the code, and checked by running the game | Handled for this iteration |
| R12 | Tests rot and stop proving anything | 3 | 2 | 6 | Run `make test` before each merge | Open: the suite currently has failing tests |
| R13 | Dependency problems with pygame-ce on a different Python version | 1 | 3 | 3 | Python range pinned in `pyproject.toml` (3.12 and 3.13), lock file committed | Handled |
| R14 | Use of an AI-generated part nobody can defend | 2 | 3 | 6 | Rule of the team: we only keep code we can explain line by line | Ongoing |

[`Prev - (3) Analysis and choices`](03_analysis_and_choices.md)
[`Next - (5) Team organization`](05_team_organization.md)
