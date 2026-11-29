# Project Timeline and Milestones

[Back to README](../README.md) · [Team organization](team_organization.md) · [Blocking points](blocking_points.md) · [Technical decisions](technical_decisions.md)

## Dates

The supplied Git log records commits from **2026-10-17 to 2026-11-29**. The periods below are based on the dates of the cited commits. They are approximate activity windows, not strict phase boundaries.

## Phases

Phases overlap, since the two members worked in parallel.

| # | Period | Phase | Milestones (commits) |
|---|---|---|---|
| 1 | 2026-10-17 | Foundation and project setup | Initial commit `688a855`; project structure `9006dca`; `uv` and Makefile `dbd3522`; first program `7a3a961`; application pipeline `8a0cc85` |
| 2 | 2026-10-17 – 2026-10-24 | CLI, parser, and configuration | CLI reporter `f90df38`; argument and parser work `ff4e8f6`; JSON parsing and comment handling `1d505f2`, `f7a19dc`; configuration model and validation `a482007`, `aecbf4c`; application entry point and CLI reorganization `0fe1d36`, `8e902de` |
| 3 | 2026-10-18 – 2026-10-28 | Assets, rendering, and menus | Asset and font uploads `be404d2`, `7d081f5`; rendering started `9d41c06`; main menu and instructions `6b3a24e`, `c22e7b0`; character assets `4ca44c7`; UI progress `d90721d` |
| 4 | 2026-10-23 – 2026-10-29 | Maze integration and validation | Maze adapter `801083a`; maze template `f34956c`; direction and adapter fixes `b94df2d`, `543fb4e`; maze factory and validation pipeline `3d528de`; maze tests `e38250e`, `8cf492e`; grid exposed through the maze API `6b101c6` |
| 5 | 2026-10-27 – 2026-11-03 | Entity model and pathfinding foundations | Entity template `b06731e`; entity and engine work `f145ed3`; BFS and A* implementations `e1d1cfb`, `954be56`; abstract ghost base `a636125`; ghost movement contract `8244587` |
| 6 | 2026-11-01 – 2026-11-07 | First playable game | Blinky's first A* implementation `e6a8a45`; Blinky movement and decision-making `84e509d`; maze rendering `9158cac`; Pacman implementation and playability `5388d75`, `29a382e`; first integration checkpoint `c47c237` |
| 7 | 2026-11-02 – 2026-11-20 | Ghost behaviours, targeting, and states | Blinky movement `84e509d`; Pinky and Clyde implementations `6a99206`, `c0c5764`; target clamping `50ee8fd`, `efc532f`, `fd4495e`; scatter patrol and frightened/eaten states `80f93db`, `dde74c1`; Inky implementation `72db53f`, `5c2ee70`; Pinky's shy behaviour `61e4903`; ghost respawn and state transitions `529d0a6` |
| 8 | 2026-11-14 – 2026-11-21 | Game integration and behaviour tuning | Ghost model integrated into the game pipeline `44e3ccb`; scheduler introduced and updated `ab82fe5`, `03ddff4`; scheduler uses game-loop delta time `114d8de`; respawn and spawn fixes `c026fbb`, `0dcca1c`, `0becf59`, `d7f3630`; integration merge `c3e9888`, `f981a85` |
| 9 | 2026-11-18 – 2026-11-21 | Configuration, documentation, and version 1.0.0 | Default configuration and loader updates `8c09468`, `0cd130c`, `0bcb4d2`, `9979689`; docstrings and linting `56d498b`, `022f97d`, `23cf6d3`; project version `c38a4cd`; project rename `430f587` |
| 10 | 2026-11-24 – 2026-11-29 | Final documentation, fixes, and standalone packaging | Rich documentation `f95d1f0`; BFS made available through the pathfinder API `729f56d`; Pinky's retreat fix `16a221a`; CLI configuration message `e411827`; final scheduler/configuration fixes `c308bb3`, `1f0c0ca`; README and LICENSE copied into the standalone directory `1dcbc79`; lint fixes `0c03627`, `9169b82` |

## Testing and integration

| Activity | Evidence |
|---|---|
| Configuration loader tests added or updated | `18a17e4`, `7222acd` |
| Maze tests added | `e38250e` |
| Tests updated after maze restructuring | `8cf492e` |
| Test files restored | `96457e3` |
| Tests removed, then re-added | `c833244`, `562530f` |
| Linting and style checks | `4b373c8`, `2151075`, `23cf6d3`, `0c03627`, `9169b82` |
| Integration merges between team branches | `ced4be5`, `b3bf986`, `3a2ea45`, `c3e9888`, `f981a85`, `95eae06` |


## Changes of direction

| Change | Evidence |
|---|---|
| The application was restructured to run independently of the maze generator | `76840d3` |
| `pygame` was replaced by `pygame-ce` | `a8dc805` |
| Terminal visualisation experiments were abandoned | `648cd91`, `a322778`, `1929e99` |
| `Engine` was removed in favour of a game model | `6a393c3` |
| The `rich` dependency was removed | `f34de3c` |
| BFS was removed from the ghost pathfinding workflow in favour of A*, then made available through the pathfinder API again | `37f8428`, `729f56d` |
| The ghost scheduler was changed to use elapsed game-loop time | `114d8de` |
| The standalone build was updated to include the README and LICENSE | `1dcbc79` |
