# Progress tracking

Status on 23 November 2026, compared with the milestones of [01_timeline.md](01_timeline.md). The status comes from the state of the repository and from running the game, not from memory.

| # | Milestone | Status | Comment |
|---|---|---|---|
| M1 | Skeleton | Done | Makefile has all required rules plus build and packaging targets. flake8 and mypy (`make lint`) report nothing. |
| M2 | Configuration | Done | Loader covers comments, bad values, missing sections and bad files. One crash found on an empty `levels` list (see blocking points). |
| M3 | Maze | Done | Generator wrapped behind `MazeGeneratorFunc`. Validation checks shape, masks, symmetry, border, connectivity, loops. |
| M4 | Window and menus | Done | Menu, instructions, README page, scrolling background, top 10 on the menu. |
| M5 | Playable level | Done | Movement with buffered turns, items, score, lives, HUD, pause, win and lose pages. |
| M6 | Ghosts | Done | Four ghosts, A*, scheduler, frightened and eaten states, no overlap between ghosts. |
| M7 | Cheat mode and 10+ levels | Done | C and N keys. 25 levels in `data/config.json`. Ghost freeze, extra lives and speed boost were not built. |
| M8 | Documentation | Done in this iteration | README rewritten, this folder written, in-game instructions updated. `DEVELOPPER_README.md` still describes an older state. |
| M9 | Packaging | In progress | `pac-man.spec` and `make build-app` exist. The unlisted itch.io build has to be pushed and checked on a clean machine. |
| M10 | Peer-review rehearsal | Not started | Needs the test suite repaired first. |

## Subject requirements against code

| Requirement | State |
|---|---|
| Config file, JSON with `#` comments | Done |
| Robust error handling, no crash | Mostly done, one known crash |
| Level generation with the assigned package | Done |
| Persistent highscores (top 10, name, score) | Done, spaces in names not accepted |
| Menu, game view, game over | Done |
| Cheat mode | Done |
| Public deployment | In progress |
| At least 10 levels, time limit per level | Done (25 levels, 120 s) |
| Super pacgums in 4 corners, 4 ghosts in corners, player in the middle | Done |
| Pause and resume | Done |
| Pause menu with "Resume" and "Return to main menu" | Partly: PAUSED label, P resumes, ESC returns to the menu |

## Planned versus actual

The ghosts took longer than planned. The first version only had Blinky and Pinky, and the ghost-overlap and dead-end problems pushed Inky and Clyde to the end of week 5. Rendering finished earlier than planned because the layout was measured on mockups from the start. The documentation work was moved to the last two weeks on purpose, so that it would describe the final code.


[`Prev - (1) Timeline`](01_timeline.md)
[`Next - (3) Analysis and choices`](03_analysis_and_choices.md)
