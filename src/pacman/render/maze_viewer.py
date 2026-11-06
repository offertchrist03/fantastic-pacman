"""Maze + entities viewer used by the game screen.

Responsibilities:
- Hold a snapshot of the maze grid, pacgums, Pac-Man and ghosts.
- Draw walls and collectibles onto a pygame surface.
- Offer a terminal dump (via Reporter) for debugging.
"""

from __future__ import annotations

from pacman.cli import Reporter
from pacman.entities.entity import Entity
from pacman.render.view_model import Item, ItemKind

import pygame


# Terminal glyphs (2-char wide so the grid stays aligned).
_TERMINAL_WALL = "██"
_TERMINAL_EMPTY = "  "
_PACGUM = "··"
_TERMINAL_SUPER = "○○"
_TERMINAL_PACMAN = "PP"
_TERMINAL_GHOST = "GG"


class MazeViewer:
    """Read-only view of one maze frame (walls + items + entities).

    Args:
        maze: 2-D list of wall bitmasks (same layout as ``Maze.grid``).
        pacgums: Collectible items still present on the board.
        pacman: Optional Pac-Man entity (position only for now).
        ghosts: Optional list of ghost entities.
    """

    def __init__(
        self,
        maze: list[list[int]],
        pacgums: list[Item],
        pacman: Entity | None = None,
        ghosts: list[Entity] | None = None,
    ) -> None:
        self._reporter = Reporter("MazeViewer")
        self._maze: list[list[int]] = maze
        self._pacgums: list[Item] = list(pacgums)
        self._pacman: Entity | None = pacman
        self._ghosts: list[Entity] = list(ghosts) if ghosts else []

        self.height = len(maze)
        self.width = len(maze[0]) if maze else 0

        # Fast lookup: (x, y) -> Item (only non-eaten)
        self._item_at: dict[tuple[int, int], Item] = {
            (it.x, it.y): it for it in self._pacgums if not it.eaten
        }

        if not pacman or not len(self._ghosts):
            self._reporter.warning(
                f"Viewer ready — {self.width}x{self.height} maze, "
                f"{len(self._item_at)} uneaten items, "
                f"{'Pac-Man present' if pacman else 'no Pac-Man'}, "
                f"{len(self._ghosts)} ghost(s)"
            )
        else:
            self._reporter.info(
                f"Viewer ready — {self.width}x{self.height} maze, "
                f"{len(self._item_at)} uneaten items, "
                f"{'Pac-Man present' if pacman else 'no Pac-Man'}, "
                f"{len(self._ghosts)} ghost(s)"
            )

    def set_pacman(self, pacman: Entity | None) -> None:
        """Update the Pac-Man reference."""
        self._pacman = pacman

    def set_ghosts(self, ghosts: list[Entity] | None) -> None:
        """Replace the ghost list."""
        self._ghosts = list(ghosts) if ghosts else []

    def set_pacgums(self, pacgums: list[Item]) -> None:
        """Replace the item list and rebuild the lookup table."""
        self._pacgums = list(pacgums)
        self._item_at = {
            (it.x, it.y): it for it in self._pacgums if not it.eaten
        }

    def mark_eaten(self, x: int, y: int) -> Item | None:
        """Mark the item at ``(x, y)`` as eaten and return it (or None)."""
        item = self._item_at.pop((x, y), None)
        if item is not None:
            item.eaten = True
        return item

    def display_terminal(self) -> None:
        """Print an ASCII representation of the maze to the terminal.

        Uses the same expansion as ``term.render`` so walls appear
        between cells rather than only as solid blocks.

        Legend:
            ██  wall
            ·   regular pacgum
            ○   super pacgum
            C   Pac-Man
            M   ghost
        """
        north, east, south, west = 0b0001, 0b0010, 0b0100, 0b1000

        h, w = self.height, self.width
        expanded: list[list[int]] = [
            [1] * (2 * w + 1) for _ in range(2 * h + 1)
        ]
        for y, row in enumerate(self._maze):
            for x, cell in enumerate(row):
                cy, cx = 2 * y + 1, 2 * x + 1
                expanded[cy][cx] = 0
                if not cell & north:
                    expanded[cy - 1][cx] = 0
                if not cell & east:
                    expanded[cy][cx + 1] = 0
                if not cell & south:
                    expanded[cy + 1][cx] = 0
                if not cell & west:
                    expanded[cy][cx - 1] = 0

        overlay: dict[tuple[int, int], str] = {}
        for ghost in self._ghosts:
            gx, gy = ghost.position
            overlay[(gx * 2 + 1, gy * 2 + 1)] = _TERMINAL_GHOST
        if self._pacman is not None:
            px, py = self._pacman.position
            overlay[(px * 2 + 1, py * 2 + 1)] = _TERMINAL_PACMAN
        for (ix, iy), item in self._item_at.items():
            key = (ix * 2 + 1, iy * 2 + 1)
            if key not in overlay:
                overlay[key] = (
                    _TERMINAL_SUPER if item.type == ItemKind.SUPER_PACGUM else _PACGUM
                )

        self._reporter.info("----- Maze snapshot -----")
        for ey, line in enumerate(expanded):
            chars: list[str] = []
            for ex, cell in enumerate(line):
                if (ex, ey) in overlay:
                    chars.append(overlay[(ex, ey)])
                elif cell == 1:
                    chars.append(_TERMINAL_WALL)
                else:
                    chars.append(_TERMINAL_EMPTY)
            print("".join(chars))
        self._reporter.info(
            f"----- end ({self.width}x{self.height}, "
            f"{len(self._item_at)} items left) -----"
        )

    def draw(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        *,
        color_wall: tuple[int, int, int] = (70, 60, 215),
        color_pacgum: tuple[int, int, int] = (255, 150, 50),
        color_super: tuple[int, int, int] = (90, 80, 210),
        color_bg: tuple[int, int, int] = (10, 8, 30),
    ) -> None:
        """Draw the maze walls and remaining pacgums into ``rect``."""
        if self.width == 0 or self.height == 0:
            return

        pygame.draw.rect(surface, color_bg, rect)

        tile_w = rect.width / self.width
        tile_h = rect.height / self.height
        tile = min(tile_w, tile_h)
        offset_x = rect.x + (rect.width - tile * self.width) / 2
        offset_y = rect.y + (rect.height - tile * self.height) / 2

        wall_thickness = max(2, int(tile * 0.18))

        for y in range(self.height):
            for x in range(self.width):
                cx = offset_x + x * tile
                cy = offset_y + y * tile
                cell = self._maze[y][x]

                if cell == 0b1111:
                    pygame.draw.rect(
                        surface,
                        color_wall,
                        pygame.Rect(cx, cy, tile + 1, tile + 1),
                    )
                    continue

                if cell & 0b0001:  # NORTH
                    pygame.draw.rect(
                        surface,
                        color_wall,
                        pygame.Rect(cx, cy, tile + 1, wall_thickness),
                    )
                if cell & 0b0010:  # EAST
                    pygame.draw.rect(
                        surface,
                        color_wall,
                        pygame.Rect(
                            cx + tile - wall_thickness,
                            cy,
                            wall_thickness,
                            tile + 1,
                        ),
                    )
                if cell & 0b0100:  # SOUTH
                    pygame.draw.rect(
                        surface,
                        color_wall,
                        pygame.Rect(
                            cx,
                            cy + tile - wall_thickness,
                            tile + 1,
                            wall_thickness,
                        ),
                    )
                if cell & 0b1000:  # WEST
                    pygame.draw.rect(
                        surface,
                        color_wall,
                        pygame.Rect(cx, cy, wall_thickness, tile + 1),
                    )

                item = self._item_at.get((x, y))
                if item is None:
                    continue
                center = (int(cx + tile / 2), int(cy + tile / 2))
                if item.type == ItemKind.SUPER_PACGUM:
                    radius = max(3, int(tile * 0.28))
                    pygame.draw.circle(surface, color_super, center, radius)
                else:
                    radius = max(2, int(tile * 0.12))
                    pygame.draw.circle(surface, color_pacgum, center, radius)
