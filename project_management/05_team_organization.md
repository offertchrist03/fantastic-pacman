# Team organization

## Members

| Login | Name | Role |
|---|---|---|
| mahendri | Hendriniaina Christ-Offert | Rendering, game rules, documentation |
| trakotoz | Teddy Andrianina | Build tooling, packaging, repository hygiene |

Maze integration, entities and configuration were shared, and each of us reviewed the other's work.

## Who did what

| Area | Main author | Reviewer |
|---|---|---|
| Makefile, `pyproject.toml`, `uv.lock`, PyInstaller spec | trakotoz | mahendri |
| Configuration models, loader, parser | shared | shared |
| Maze wrapper and validation | shared | shared |
| Entities, ghosts, pathfinders | shared | shared |
| `game.py` (rules, clocks, cheat) | mahendri | trakotoz |
| `render/` package and assets | mahendri | trakotoz |
| Tests | shared | shared |
| README, project management folder, in-game instructions | mahendri | trakotoz |
| itch.io page and build | trakotoz | mahendri |

## How we decided

- Small decisions were taken by whoever owned the area, and written in the commit message.
- Decisions that cross areas (data passed to the renderer, direction types, who owns the game state) were discussed together and the result is in [03_analysis_and_choices.md](03_analysis_and_choices.md).
- When we disagreed, we wrote the two options with their cost, picked the one that was easier to explain at the defense, and moved on. Example: pure-Python image scaling (slow first draw, MLX compatible) against pygame's built-in scaling (fast, not allowed by the subject). We kept the first.

## Working rules

- Short iterations, one topic at a time. The main branch is always runnable.
- Before a merge: `make lint` and the game launched once, with a level played, C, P and ESC pressed.
- Cross review: the author explains the change, the other asks questions. If the explanation fails, the code is simplified or rewritten.
- AI tools are used for drafts, reviews and explanations. Nothing is kept that we cannot explain, as asked by the subject.

## How issues were handled

Problems were written in [07_blocking_points.md](07_blocking_points.md) with the cause, the decision and who fixed it. A problem that blocked the other one for more than a day was handled together.

[`Prev - (4) Risk analysis`](04_risk_analysis.md)
[`Next - (6) Acceptance test_plan`](06_acceptance_test_plan.md)
