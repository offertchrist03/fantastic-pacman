# Blocking points and open issues

## Resolved

| # | Problem | Cause | Decision | Who |
|---|---|---|---|---|
| P1 | The centre of the maze is a solid block, spawns and ghost targets failed with "Invalid start Position" | The generator draws a "42" in the middle, and A* only accepts open cells | `nearest_open_cell` for every spawn and every target | shared |
| P2 | Circular import between `game` and `render` | `game` needs `view_model`, `renderer` needs `game` | Lazy loading of `Renderer` | mahendri |
| P3 | Ghosts jammed each other in corridors | Each ghost planned as if alone | Claimed cells, dead-end exception | shared |
| P4 | Image operations had to stay MLX-compatible | The subject forbids functions with no MLX equivalent | Hand-written scale, rotate and flip, with caches to hide the cost | mahendri |
| P5 | A game that stays frozen on the first frame of a new sprite size | Pure Python scaling | Cache, accept a short first draw | shared |
| P6 | Disagreement on where speeds should live | Constants in `game.py` or in the configuration | Constants stay in `PacmanPlay` for now, configuration keeps the values a reviewer is likely to change | shared |

## Open issues

| # | Issue | Where | Impact | Plan |
|---|---|---|---|---|
| B1 | `"levels": []` crashes the loader with an IndexError (`level_data[0]["seed"] = ...` runs before the list is padded) | `setup/loader.py` | The subject says no crash on a faulty config | Pad first, then force the seed of the first level |
| B2 | Names with spaces cannot be typed (only letters and digits are accepted) | `Renderer.run_end_loop` | The subject allows alphanumeric characters and spaces | Accept the space key, strip the ends |
| B3 | 54 failing tests | `tests/test_config.py`, `tests/test_maze_two.py` | `make test` is no longer a safety net | Update the expectations to the new behaviour |
| B4 | `loops = edges - cells - 1` in maze validation is not the number of independent loops (`edges - cells + 1`) | `maze/validation.py` | The check asks for two loops instead of one | Fix the formula, add a test |
| B5 | `if seed:` treats seed 0 as "no seed" | `maze/factory.py` | A seed of 0 gives a random maze | Use `seed is not None` |
| B6 | `BFS` is unused, and loops forever on an unreachable goal | `entities/ghost/pathfinder/bfs.py` | None while unused | Fix or delete |
| B7 | Loading the leaderboard does not check names and negative scores, and removes identical pairs | `Renderer._load_highscores` | A hand-edited file can show odd entries | Validate each entry as the subject describes |
| B8 | Pause menu is only a "PAUSED" label | `Renderer.show_game` | The subject lists a menu with "Resume" and "Return to the main menu" | Add the two entries, or document the keys as the menu |
| B9 | Cheat mode has no ghost freeze, extra lives or speed boost | `game.py` | These are only suggestions of the subject | Optional |
| B10 | `DEVELOPPER_README.md` describes the project with two ghosts | root | Misleading for a new reader | Rewrite from this README |
| B11 | The unlisted itch.io build was not yet checked on a clean machine | packaging | Required deliverable | Push with butler, download, run |
| B12 | `.gitignore` lists `leaderboad.json` (typo) | root | The leaderboard could be committed by accident | Fix the name |

[`Prev - (6) Acceptance test_plan`](06_acceptance_test_plan.md)
