# Project Timeline and Milestones

[Back to README](../README.md) · [Team organization](team_organization.md) · [Blocking points](blocking_points.md) · [Technical decisions](technical_decisions.md)

The project started on 17 October 2026. We planned five phases of roughly one week each, with the packaging kept for the end because it depends on everything else.

```
Week      1 (17 Oct)   2 (24 Oct)   3 (31 Oct)   4 (7 Nov)    5 (14 Nov)   6 (21 Nov)
          ------------ ------------ ------------ ------------ ------------ ------------
Setup     ########
Core                   ########     ####
Maze + items                        ########
Entities + ghosts                   ####         ########
Rendering                           ####         ########     ####
Game rules + cheat                               ####         ########
Docs                                                          ####         ########
Packaging                                                                  ####         ####
Peer-review prep                                                                        ####
```

## Milestones

| # | Milestone | Planned | Content |
|---|---|---|---|
| M1 | Skeleton | end of week 1 | Repository, `pyproject.toml`, Makefile (install, run, debug, test, lint, clean), `.gitignore`, `uv` environment, `Reporter` |
| M2 | Configuration | end of week 2 | JSON with `#` comments, pydantic models, defaults and fallbacks, `used_config.json` log, config tests |
| M3 | Maze | week 3 | Integration of the assigned `mazegenerator`, validation, `Maze` class, maze tests |
| M4 | Window and menus | week 4 | Menu, instructions page, README page, scrolling background, highscore list |
| M5 | Playable level | week 4 | Pac-Man movement, items, score, lives, HUD, win and lose pages, highscore saving |
| M6 | Ghosts | week 5 | A* pathfinder, Blinky and Pinky, then Inky and Clyde, scatter and chase scheduler, frightened and eaten states |
| M7 | Cheat mode and 10+ levels | week 5 | Cheat key, level skip, `data/config.json` with 25 levels |
| M8 | Documentation | week 5 to 6 | README with every required section, project management folder, in-game instructions |
| M9 | Packaging | week 6 | PyInstaller spec, standalone build, itch.io unlisted build |
| M10 | Peer-review rehearsal | week 6 | Run the checklist of the acceptance test plan, rebuild the package from scratch |

## Fixed constraints

- The configuration can be replaced during the defense, so nothing may depend on the shipped `data/config.json`.
- The reviewer reinstalls the assigned maze generator, so only its public interface is used.
- A recode request is possible during the defense, so each of us has to be able to explain every module.
