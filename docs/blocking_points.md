# Blocking Points and Conflicts

[Back to README](../README.md) · [Team organization](team_organization.md) · [Timeline](timeline.md) · [Technical decisions](technical_decisions.md)

## 1. Making the game playable at a fair speed

1. **Problem:** the first playable version ran too fast and was then too hard.
2. **Context and cause:** commits `29a382e` ("Playable but too fast") and `3a3a05c` ("Playable but too hard (Need weak pathfinder)").
3. **Impact:** the game loop and ghost behaviour needed more work after the first integration.
4. **Resolution:** the current code gives each entity its own step interval, independent of the frame rate, and ghosts have individual targets and scatter phases.
5. **Outcome and lesson:** speed and difficulty are tunable values separate from movement rules.

## 2. Ghost spawning and respawning

1. **Problem:** ghosts did not spawn or return home correctly.
2. **Context and cause:** `c026fbb` ("Ghost respawn faulty"), then `0dcca1c`, `0becf59`, `d7f3630`. The code notes that the maze centre is usually a solid block, which pathfinders reject.
3. **Impact:** several correction commits.
4. **Resolution:** all spawns and targets go through `nearest_open_cell`; an eaten ghost that finds no path is placed directly at home.
5. **Outcome and lesson:** positions derived from geometry must be checked against the real maze.

## 3. Targets outside the maze

1. **Problem:** chase targets could fall outside the maze or in unusable cells.
2. **Context and cause:** Pinky and Inky aim at computed points. Commits `50ee8fd`, `fd4495e`, and the fix `9f4251d` (wrong result on the right border).
3. **Impact:** invalid pathfinding requests.
4. **Resolution:** `clamp_target_to_bounds`, followed by a nearest-open-cell correction.

## 4. Ghost state transitions

1. **Problem:** moving between scatter, chase, frightened and eaten needed coordination between the ghosts and the game loop.
2. **Context and cause:** `dde74c1` ("need transition from game loop"), `6bed6d1` (return to code without state transitions), `9baa8e6` (frightened-to-eaten fix).
3. **Impact:** one approach was rolled back and redone.
4. **Resolution:** ghosts handle their own state changes (`0dc6ce6`); the game loop decides when to frighten, release or reset them.
5. **Outcome and lesson:** define who owns each transition before implementing it.

## 5. Scheduler tied to the real clock

1. **Problem:** the scatter/chase timer did not follow game time.
2. **Context and cause:** `import time` was removed because the loop now supplies the elapsed time.
3. **Impact:** pause and freeze periods would have advanced the schedule.
4. **Resolution:** `114d8de`, the scheduler is updated with `dt`.
5. **Outcome and lesson:** game timers should share one time source.

## 6. Pathfinder choice

1. **Problem:** BFS was removed from the ghost API and later had to be restored.
2. **Context and cause:** `37f8428` made A* the only algorithm; `729f56d` made BFS available again through the same interface.
3. **Impact:** rework of the pathfinding package.
4. **Resolution:** both implement `Pathfinder`; A* is the default.
5. **Outcome and lesson:** a common interface keeps alternatives cheap.

## 7. Integrating parallel work

1. **Problem:** UI and entity work had to be joined.
2. **Context and cause:** parallel branches; `3a7c17b`, `c4c9f71` ("Broken"), `b487ef5` ("Can run with 'make run'").
3. **Impact:** periods where the merged project needed repair.
4. **Resolution:** fix commits after merges; a view model between logic and drawing.
5. **Outcome and lesson:** agree on shared types early.

## 8. Configuration defaults and limits

1. **Problem:** default values and accepted sizes had to be revised.
2. **Context and cause:** `9979689` (use the provided default configuration instead of model defaults), `fc8205e` (limits for the maze generator), `4597aff`, `d71b8b3`.
3. **Impact:** repeated configuration changes.
4. **Resolution:** a built-in configuration for unusable files, model defaults for single fields, and size limits of 15–42 × 15–21.
5. **Outcome and lesson:** two default sets are easy to confuse; a missing `levels` array is still unhandled.
