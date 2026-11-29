# Team Organization

[Back to README](../README.md) · [Blocking points](blocking_points.md) · [Timeline](timeline.md) · [Technical decisions](technical_decisions.md)

## Team

| Login | Name | Git author |
|---|---|---|
| `mahendri` | Hendriniaina Christ-Offert | `mahendri`, `Christ-Offert` (initial commit) |
| `trakotoz` | Teddy Andrianina Rakotozafy | `Teddy Andrianina Rakotozafy` |


## Responsibilities and task distribution


| Area | Main committer | Examples |
|---|---|---|
| Project setup, packaging, Makefile | trakotoz | `dbd3522`, `47beef1`, `83e4e62` |
| Command line, parser, configuration, logging | trakotoz | `1d505f2`, `a482007`, `b6c8a74` |
| Maze adapter and validation | trakotoz | `801083a`, `3d528de` |
| Ghosts, pathfinding, scheduler | trakotoz | `954be56`, `c0c5764`, `114d8de` |
| Assets, fonts, menus and pages | mahendri | `7d081f5`, `6b3a24e`, `c22e7b0` |
| Maze viewer and playable game | mahendri | `5e7aa6a`, `9158cac`, `5388d75` |
| Highscore storage integration | mahendri | `3524905`, `18314ad` |
| Ghost spawn and respawn integration | Both | `0dcca1c`, `d7f3630`, `529d0a6` |
| Docstrings and documentation | mahendri | `56d498b`, `022f97d`, `f95d1f0` |
| Tests | trakotoz | `e38250e`, `8cf492e`, `562530f` |
| Publication | mahendri | none |


## Collaboration workflow

Visible in the history:

- Each member worked on a personal branch (`mahendri`, `trakotoz`).
- Branches were merged into one another and into `main` (`3a2ea45`, `c3e9888`, `f981a85`, `95eae06`, ...).
- Commit subjects mostly use an area tag such as `[Ghost]` or `[Setup]`; later commits use the `type(scope): message` form (`feat(scheduler): …`, `fix(ghost): …`).

## Shared components and integration


| Interface | Connects |
|---|---|
| `GameView` and related classes (`render/view_model.py`) | Game logic and drawing |
| `Maze` and its wall bitmask | Generator adapter, entities and maze viewer |
| `Config` | Loader, game and storage paths |
| `Entity.update()` | Entity behaviour and the game loop that sets speed |


## Technical decisions and coordination


- Decisions were made through face-to-face discussions. Work was divided among team members, and whenever someone needed something from another member, we discussed it together to coordinate the entire workflow.
- Synchronization meetings were often held whenever a major part was modified. Before merging changes, we discussed what had changed and what should remain.
- Disagreements were resolved by sharing ideas and discussing different perspectives to determine the best approach.
- Bugs were quite common, and whenever someone found a bug in another member's work, we did not modify it ourselves. Instead, we discussed it with the responsible member, mostly through `Slack`.
