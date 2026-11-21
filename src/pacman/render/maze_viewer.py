"""Maze + entities viewer used by the game screen.

Responsibilities:
- Hold a snapshot of the maze grid, pacgums, Pac-Man and ghosts.
- Draw a modern "neon" maze (merged wall lines, glow, rounded joints).
- Offer a terminal dump (via Reporter) for debugging.

Rendering strategy
------------------
Walls never change during a level, so they are drawn ONCE into an
off-screen surface (``_static``) and only blitted afterwards. Per frame
we only draw the pacgums (the super ones pulse).

Only primitives reproducible with a pixel buffer are used (lines, rects,
circles, pre-blended colours): no alpha surfaces, so the look can be
ported to MLX later.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

import pygame

from pacman.cli import Reporter
from .view_model import Item, ItemKind

if TYPE_CHECKING:  # type-only: the renderer must not depend on entities
    from pacman.entities.entity import Entity

Color = tuple[int, int, int]

# Wall bitmask (same layout as ``Maze.grid``): bit set => wall on that side.
_N, _E, _S, _W = 0b0001, 0b0010, 0b0100, 0b1000
_SOLID = 0b1111  # fully walled cell (e.g. the "42" logo): filled, not outlined

_WHITE: Color = (255, 255, 255)

# Terminal glyphs (2-char wide so the grid stays aligned).
_TERMINAL_WALL = "██"
_TERMINAL_EMPTY = "  "
_PACGUM = "··"
_TERMINAL_SUPER = "○○"
_TERMINAL_PACMAN = "PP"
_TERMINAL_GHOST = "GG"


def _mix(a: Color, b: Color, t: float) -> Color:
    """Blend ``a`` toward ``b`` (t=0 -> a, t=1 -> b).

    Pre-blending colours replaces alpha: a "glow" is just a thick line
    drawn in a colour already close to the background.

    Args:
        a: Start colour (result when ``t`` is 0).
        b: End colour (result when ``t`` is 1).
        t: Blend factor between 0.0 and 1.0.

    Returns:
        The blended RGB colour, with each channel truncated to an int.
    """
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


class MazeViewer:
    """Read-only view of one maze frame (walls + items + entities).

    Attributes:
        height: Number of rows in the maze.
        width: Number of columns in the maze (0 for an empty maze).
    """

    def __init__(
        self,
        maze: list[list[int]],
        pacgums: list[Item],
        pacman: Entity | None = None,
        ghosts: list[Entity] | None = None,
        *,
        verbose: bool = False,
    ) -> None:
        """Store a snapshot of the maze and prepare the wall cache.

        Args:
            maze: 2-D list of wall bitmasks (same layout as
                ``Maze.grid``).
            pacgums: Collectible items still present on the board.
            pacman: Optional Pac-Man entity (position only for now).
            ghosts: Optional list of ghost entities.
            verbose: Log a one-line summary at creation (off by default:
                the viewer may be rebuilt often and must not spam the
                console).
        """
        self._reporter = Reporter("MazeViewer")
        self._maze: list[list[int]] = maze
        self._pacgums: list[Item] = list(pacgums)
        self._pacman: Entity | None = pacman
        self._ghosts: list[Entity] = list(ghosts) if ghosts else []

        self.height: int = len(maze)
        self.width: int = len(maze[0]) if maze else 0

        # Cache of the wall layers, one per (size, colours). Toggling cheat
        # mode switches between two cached surfaces instead of redrawing.
        self._static_cache: dict[tuple[Any, ...], pygame.Surface] = {}

        if verbose:
            self._reporter.info(
                f"Viewer ready — {self.width}x{self.height} maze, "
                f"{len(self._remaining())} uneaten items, "
                f"{'Pac-Man present' if pacman else 'no Pac-Man'}, "
                f"{len(self._ghosts)} ghost(s)"
            )

    # State
    def _remaining(self) -> list[Item]:
        """Return the items not eaten yet.

        The ``Item.eaten`` flag is read live, since it may change.

        Returns:
            A new list of the uneaten items.
        """
        return [it for it in self._pacgums if not it.eaten]

    def set_pacman(self, pacman: Entity | None) -> None:
        """Update the Pac-Man reference.

        Args:
            pacman: New Pac-Man entity, or None to clear it.
        """
        self._pacman = pacman

    def set_ghosts(self, ghosts: list[Entity] | None) -> None:
        """Replace the ghost list.

        Args:
            ghosts: New ghost entities, or None to clear the list.
        """
        self._ghosts = list(ghosts) if ghosts else []

    def set_pacgums(self, pacgums: list[Item]) -> None:
        """Replace the item list (cheap: walls stay cached).

        Args:
            pacgums: New collectible items to draw.
        """
        self._pacgums = list(pacgums)

    def mark_eaten(self, x: int, y: int) -> Item | None:
        """Mark the item at ``(x, y)`` as eaten and return it.

        Side effect: sets ``eaten`` to True on the matching item.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            The item that was marked, or None if no uneaten item sits
            on that cell.
        """
        for item in self._pacgums:
            if item.x == x and item.y == y and not item.eaten:
                item.eaten = True
                return item
        return None

    # Terminal dump (unchanged behaviour)
    def display_terminal(self) -> None:
        """Print an ASCII representation of the maze to the terminal.

        Legend:
            ██  wall
            ··  regular pacgum
            ○○  super pacgum
            PP  Pac-Man
            GG  ghost
        """
        h, w = self.height, self.width
        expanded: list[list[int]] = [
            [1] * (2 * w + 1) for _ in range(2 * h + 1)
        ]
        for y, row in enumerate(self._maze):
            for x, cell in enumerate(row):
                cy, cx = 2 * y + 1, 2 * x + 1
                expanded[cy][cx] = 0
                if not cell & _N:
                    expanded[cy - 1][cx] = 0
                if not cell & _E:
                    expanded[cy][cx + 1] = 0
                if not cell & _S:
                    expanded[cy + 1][cx] = 0
                if not cell & _W:
                    expanded[cy][cx - 1] = 0

        overlay: dict[tuple[int, int], str] = {}
        for ghost in self._ghosts:
            gx, gy = ghost.position
            overlay[(gx * 2 + 1, gy * 2 + 1)] = _TERMINAL_GHOST
        if self._pacman is not None:
            px, py = self._pacman.position
            overlay[(px * 2 + 1, py * 2 + 1)] = _TERMINAL_PACMAN
        for item in self._remaining():
            key = (item.x * 2 + 1, item.y * 2 + 1)
            if key not in overlay:
                overlay[key] = (
                    _TERMINAL_SUPER
                    if item.type == ItemKind.SUPER_PACGUM
                    else _PACGUM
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
            f"{len(self._remaining())} items left) -----"
        )

    # Geometry helpers
    def _layout(self, size: tuple[int, int]) -> tuple[float, float, float]:
        """Compute (tile, offset_x, offset_y) inside a ``size`` area.

        A small padding keeps the outer glow from being clipped by the
        edge of the play area. The maze is centred.

        Args:
            size: Width and height of the drawing area in pixels.

        Returns:
            Tile size in pixels, then the horizontal and vertical
            offsets of the maze inside the area.
        """
        w, h = size
        pad = max(4, int(min(w, h) * 0.02))
        tile = min((w - 2 * pad) / self.width, (h - 2 * pad) / self.height)
        ox = (w - tile * self.width) / 2
        oy = (h - tile * self.height) / 2
        return tile, ox, oy

    def geometry(self, rect: pygame.Rect) -> tuple[float, float, float]:
        """Public layout for entity drawing: ``(tile, origin_x, origin_y)``.

        The pixel centre of cell (gx, gy) is
        ``(origin_x + (gx + .5) * tile, origin_y + (gy + .5) * tile)``,
        in absolute surface coordinates (``rect`` offset included).

        Args:
            rect: Play area on the destination surface.

        Returns:
            Tile size in pixels, then the absolute x and y of the maze
            origin.
        """
        tile, ox, oy = self._layout(rect.size)
        return tile, rect.x + ox, rect.y + oy

    def _h_wall(self, x: int, y: int) -> bool:
        """Is there a wall on the horizontal edge ABOVE row ``y``, column x?.

        Edge y sits between row y-1 and row y. It is a wall if the cell
        above has a SOUTH wall OR the cell below has a NORTH wall (so one
        shared wall is drawn once, never twice).

        Args:
            x: Column of the edge.
            y: Row index of the edge (0 to ``height`` inclusive).

        Returns:
            True if a wall must be drawn on that edge.
        """
        above = self._maze[y - 1][x] if y > 0 else None
        below = self._maze[y][x] if y < self.height else None
        if above == _SOLID and below == _SOLID:
            return False  # inside a solid block: nothing to outline
        return bool(
            (above is not None and above & _S)
            or (below is not None and below & _N)
        )

    def _v_wall(self, x: int, y: int) -> bool:
        """Is there a wall on the vertical edge LEFT of column ``x``, row y?.

        Args:
            x: Column index of the edge (0 to ``width`` inclusive).
            y: Row of the edge.

        Returns:
            True if a wall must be drawn on that edge.
        """
        left = self._maze[y][x - 1] if x > 0 else None
        right = self._maze[y][x] if x < self.width else None
        if left == _SOLID and right == _SOLID:
            return False
        return bool(
            (left is not None and left & _E)
            or (right is not None and right & _W)
        )

    def _wall_runs(
        self,
    ) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """Merge collinear wall edges into long segments (grid units).

        Long runs + round caps give continuous lines instead of one
        little rectangle per cell side.

        Returns:
            Segments as ``((x0, y0), (x1, y1))`` grid-corner pairs,
            horizontal runs first, then vertical runs.
        """
        runs: list[tuple[tuple[int, int], tuple[int, int]]] = []

        for y in range(self.height + 1):  # horizontal runs
            x = 0
            while x < self.width:
                if self._h_wall(x, y):
                    start = x
                    while x < self.width and self._h_wall(x, y):
                        x += 1
                    runs.append(((start, y), (x, y)))
                else:
                    x += 1

        for x in range(self.width + 1):  # vertical runs
            y = 0
            while y < self.height:
                if self._v_wall(x, y):
                    start = y
                    while y < self.height and self._v_wall(x, y):
                        y += 1
                    runs.append(((x, start), (x, y)))
                else:
                    y += 1

        return runs

    # Static layer (walls + floor), built once
    def _build_static(
        self,
        size: tuple[int, int],
        color_wall: Color,
        color_bg: Color,
    ) -> pygame.Surface:
        """Render floor, solid blocks and glowing walls into a surface.

        Args:
            size: Width and height of the surface in pixels.
            color_wall: Base colour of the walls.
            color_bg: Background colour.

        Returns:
            A new opaque surface holding the static maze layer.
        """
        surf = pygame.Surface(size)
        surf.fill(color_bg)
        tile, ox, oy = self._layout(size)

        def px(gx: float) -> int:
            """Convert a grid x coordinate to a pixel x coordinate.

            Args:
                gx: Horizontal position in tile units.

            Returns:
                Rounded pixel x inside the surface.
            """
            return round(ox + gx * tile)

        def py(gy: float) -> int:
            """Convert a grid y coordinate to a pixel y coordinate.

            Args:
                gy: Vertical position in tile units.

            Returns:
                Rounded pixel y inside the surface.
            """
            return round(oy + gy * tile)

        # 1) Floor: open cells slightly lighter than the background,
        #    solid cells filled with a darker wall tint.
        floor = _mix(color_bg, color_wall, 0.07)
        block = _mix(color_bg, color_wall, 0.20)
        for y in range(self.height):
            for x in range(self.width):
                # Rounded edges shared by neighbours => no seams.
                rect = pygame.Rect(
                    px(x), py(y), px(x + 1) - px(x), py(y + 1) - py(y)
                )
                pygame.draw.rect(
                    surf,
                    block if self._maze[y][x] == _SOLID else floor,
                    rect,
                )

        # 2) Walls: same segments drawn several times, thick+dim first,
        #    thin+bright last => a glow without any alpha blending.
        unit = max(1.0, tile * 0.05)
        layers: list[tuple[int, Color]] = [
            (round(unit * 5.0), _mix(color_bg, color_wall, 0.18)),  # halo
            (round(unit * 3.2), _mix(color_bg, color_wall, 0.45)),  # glow
            (round(unit * 1.8), color_wall),                        # body
            (max(1, round(unit * 0.8)), _mix(color_wall, _WHITE, 0.55)),
        ]
        runs = self._wall_runs()
        for width, color in layers:
            for (x0, y0), (x1, y1) in runs:
                a = (px(x0), py(y0))
                b = (px(x1), py(y1))
                pygame.draw.line(surf, color, a, b, width)
                if width > 2:  # round caps => smooth corners / joints
                    pygame.draw.circle(surf, color, a, width // 2)
                    pygame.draw.circle(surf, color, b, width // 2)

        return surf

    # Per-frame drawing
    def _draw_items(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        color_pacgum: Color,
        color_super: Color,
        color_bg: Color,
    ) -> None:
        """Draw remaining pacgums; super pacgums pulse with a halo.

        Args:
            surface: Destination surface.
            rect: Play area on the destination surface.
            color_pacgum: Colour of regular pacgums.
            color_super: Colour of super pacgums.
            color_bg: Background colour used to pre-blend the halos.
        """
        tile, ox, oy = self._layout(rect.size)
        # 0..1 smooth oscillation, ~1.2 pulses per second.
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 1000 * 7.5)

        for item in self._pacgums:
            if item.eaten:
                continue
            center = (
                round(rect.x + ox + (item.x + 0.5) * tile),
                round(rect.y + oy + (item.y + 0.5) * tile),
            )
            if item.type == ItemKind.SUPER_PACGUM:
                r = max(3, tile * (0.20 + 0.05 * pulse))
                pygame.draw.circle(
                    surface, _mix(color_bg, color_super, 0.30),
                    center, round(r * 1.9),
                )
                pygame.draw.circle(
                    surface, _mix(color_bg, color_super, 0.65),
                    center, round(r * 1.4),
                )
                pygame.draw.circle(
                    surface, _mix(color_super, _WHITE, 0.35),
                    center, round(r),
                )
            else:
                r = max(2, round(tile * 0.10))
                if r >= 3:  # soft halo only when big enough to be visible
                    pygame.draw.circle(
                        surface, _mix(color_bg, color_pacgum, 0.30),
                        center, round(r * 1.8),
                    )
                pygame.draw.circle(surface, color_pacgum, center, r)

    def draw(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        *,
        color_wall: Color = (70, 60, 215),
        color_pacgum: Color = (255, 150, 50),
        color_super: Color = (90, 80, 210),
        color_bg: Color = (10, 8, 30),
    ) -> None:
        """Draw the maze walls and remaining pacgums into ``rect``.

        The wall layer is built once per (size, wall colour, background
        colour) and cached; only the pacgums are redrawn each frame.
        Nothing is drawn for an empty maze.

        Args:
            surface: Destination surface.
            rect: Play area on the destination surface.
            color_wall: Base colour of the walls.
            color_pacgum: Colour of regular pacgums.
            color_super: Colour of super pacgums.
            color_bg: Background colour.
        """
        if self.width == 0 or self.height == 0:
            return

        # Build a wall layer only the first time we see this size/palette.
        key = (rect.size, color_wall, color_bg)
        static = self._static_cache.get(key)
        if static is None:
            if len(self._static_cache) >= 4:   # window resized a lot: reset
                self._static_cache.clear()
            static = self._build_static(rect.size, color_wall, color_bg)
            self._static_cache[key] = static

        surface.blit(static, rect.topleft)
        self._draw_items(surface, rect, color_pacgum, color_super, color_bg)
