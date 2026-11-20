"""Gameplay page: HUD panel and maze play area.

Layout matches the design mockup:

* ``hud_box``  – lives (left), PAC-MAN + level (centre), score + timer (right)
* ``play_box`` – maze container (fill only, no border)

All geometry and colours come from the config so the layout stays
fully customizable.  Maze contents and entity sprites are left to
``Maze`` / ``entities_view`` in later steps; this module only builds
the frames and the HUD chrome.
"""

from __future__ import annotations

import pygame

from .assets import AssetBank
from .render_config import Box, Color, RenderConfig
from .maze_viewer import MazeViewer
from .text import TextRenderer
from .view_model import Direction, GameView


def _box_to_rect(box: Box) -> pygame.Rect:
    """Convert a config ``(x, y, w, h)`` box to a pygame Rect.

    Args:
        box: Layout box from ``RenderConfig``.

    Returns:
        Equivalent ``pygame.Rect``.
    """
    x, y, w, h = box
    return pygame.Rect(x, y, w, h)


class GameScreen:
    """Renders the gameplay page (HUD + maze frame).

    Responsibilities for this step:
        - Draw the HUD bar (lives, title, level, score, timer).
        - Draw the play/maze rectangle (fill only, no border).
        - Show values from a read-only ``GameView``.

    Collision logic, maze tiles and character animation are out of scope
    here; they will plug into the same rectangles later.

    Attributes:
        CHIP_BG: Background colour of the score / timer chips.
        CHIP_FG: Text colour of the score / timer chips.
        hud_rect: Rectangle of the HUD bar.
        play_rect: Rectangle of the maze play area.
    """

    # White chip behind score / timer numbers (mockup style).
    CHIP_BG: Color = (255, 255, 255)
    CHIP_FG: Color = (0, 0, 0)

    def __init__(
        self,
        cfg: RenderConfig,
        assets: AssetBank,
        text: TextRenderer,
    ) -> None:
        """Store shared render helpers and pre-compute layout rects.

        Args:
            cfg: Render configuration (boxes, colours, icon sizes).
            assets: Shared asset bank (hearts, hourglass, trophy, …).
            text: Cached text renderer.
        """
        self._cfg = cfg
        self._assets = assets
        self._text = text

        # The viewer caches the rendered walls: keep ONE instance per grid
        # instead of rebuilding it every frame.
        self._viewer: MazeViewer | None = None
        self._viewer_grid: list[list[int]] | None = None

        self.hud_rect: pygame.Rect = _box_to_rect(cfg.hud_box)
        self.play_rect: pygame.Rect = _box_to_rect(cfg.play_box)

        # HUD zones: lives | title+level | score+timer
        self._zone_lives: pygame.Rect
        self._zone_title: pygame.Rect
        self._zone_stats: pygame.Rect
        self._rebuild_hud_zones()

    def _rebuild_hud_zones(self) -> None:
        """Split the HUD bar into three horizontal zones.

        Zone widths are proportional so changing ``hud_box`` in config
        automatically rescales the layout.
        """
        r = self.hud_rect
        # lives ~20%, title/level ~45%, score+timer ~35%
        w_lives = int(r.w * 0.20)
        w_title = int(r.w * 0.45)
        w_stats = r.w - w_lives - w_title

        x = r.x
        self._zone_lives = pygame.Rect(x, r.y, w_lives, r.h)
        x += w_lives
        self._zone_title = pygame.Rect(x, r.y, w_title, r.h)
        x += w_title
        self._zone_stats = pygame.Rect(x, r.y, w_stats, r.h)

    def maze_rect(self) -> pygame.Rect:
        """Return the rectangle reserved for maze tiles.

        Returns:
            Copy of the play-area rect (no border inset).
        """
        return self.play_rect.copy()

    def hud_rect_copy(self) -> pygame.Rect:
        """Return a copy of the HUD rectangle.

        Returns:
            Copy of the HUD rect.
        """
        return self.hud_rect.copy()

    def draw(self, target: pygame.Surface, view: GameView) -> None:
        """Draw the full gameplay chrome onto ``target``.

        Draws the HUD bar and maze frame, then (when ``view.grid`` is
        not empty) the maze walls, pacgums and entities, and finally the
        HUD contents. A new ``MazeViewer`` is built only when the grid
        object changes.

        Args:
            target: Destination surface.
            view: Current game state.
        """
        self._draw_hud_bar(target)
        self._draw_maze_frame(target)

        # Draw maze walls + pacgums, then the entities on top.
        if view.grid:
            # New level => PacmanPlay builds a new grid list => new viewer.
            if self._viewer is None or self._viewer_grid is not view.grid:
                self._viewer = MazeViewer(maze=view.grid, pacgums=view.items)
                self._viewer_grid = view.grid
            else:
                self._viewer.set_pacgums(view.items)

            self._viewer.draw(
                target,
                self.play_rect,
                # Cheat mode: the maze turns orange ("on fire").
                color_wall=(
                    self._cfg.color_wall_cheat
                    if view.cheated else self._cfg.color_wall_outer
                ),
                color_pacgum=self._cfg.color_pacgum,
                color_super=(
                    self._cfg.color_super_cheat
                    if view.cheated else self._cfg.color_super
                ),
                color_bg=self._cfg.color_black,
            )
            self._draw_entities(target, view)

        self._draw_lives(target, view)
        self._draw_title_level(target, view)
        self._draw_stats(target, view)

    def _draw_entities(self, target: pygame.Surface, view: GameView) -> None:
        """Draw ghosts then Pac-Man at their (fractional) tile positions.

        Args:
            target: Destination surface.
            view: Current game state.
        """
        if self._viewer is None:
            return
        cfg = self._cfg
        tile, ox, oy = self._viewer.geometry(self.play_rect)
        size = max(8, int(tile * 0.9))   # slightly smaller than a cell
        now = pygame.time.get_ticks() / 1000.0

        def blit(frame: pygame.Surface, gx: float, gy: float) -> None:
            """Blit ``frame`` centred on a (fractional) tile position.

            Args:
                frame: Sprite frame to draw.
                gx: Tile column (may be fractional).
                gy: Tile row (may be fractional).
            """
            # Tile coords -> pixel centre of that (possibly fractional) cell.
            center = (
                round(ox + (gx + 0.5) * tile),
                round(oy + (gy + 0.5) * tile),
            )
            target.blit(frame, frame.get_rect(center=center))

        for ghost in view.ghosts:
            # Blink while the ghost waits in its house after being eaten.
            if ghost.respawn_cooldown > 0 and int(now * 8) % 2:
                continue

            if ghost.eaten:
                # Eyeballs: Slice-1 up, 2 right, 3 down, 4 left; 5-8 middle.
                # Pick facing frame; optional middle pulse while waiting.
                frames = self._assets.sprite_frames("ghost_eaten", size)
                dir_index = {
                    Direction.UP: 0,
                    Direction.RIGHT: 1,
                    Direction.DOWN: 2,
                    Direction.LEFT: 3,
                }.get(ghost.direction, 1)
                if ghost.respawn_cooldown > 0 and len(frames) >= 8:
                    # At house: alternate middle frames (Slice-5..8).
                    index = 4 + int(now * cfg.ghost_fps) % min(
                        4, len(frames) - 4
                    )
                else:
                    index = dir_index if dir_index < len(frames) else 0
                blit(frames[index], ghost.x, ghost.y)
            else:
                key = "ghost_edible" if ghost.edible else ghost.name
                frames = self._assets.sprite_frames(key, size)
                blit(
                    frames[int(now * cfg.ghost_fps) % len(frames)],
                    ghost.x,
                    ghost.y,
                )

        pac = view.pacman
        frames = self._assets.sprite_frames("pacman", size, pac.direction)
        if pac.moving:
            index = int(now * cfg.pacman_fps) % len(frames)
        else:
            index = cfg.pacman_idle_frame % len(frames)   # mouth pose at rest
        blit(frames[index], pac.x, pac.y)

    def _draw_hud_bar(self, target: pygame.Surface) -> None:
        """Fill the HUD strip (no outer cyan border – mockup style).

        Args:
            target: Destination surface.
        """
        pygame.draw.rect(target, self._cfg.color_panel, self.hud_rect)

    def _draw_maze_frame(self, target: pygame.Surface) -> None:
        """Draw the maze container fill (no border).

        Args:
            target: Destination surface.
        """
        pygame.draw.rect(target, self._cfg.color_black, self.play_rect)

    def _draw_lives(self, target: pygame.Surface, view: GameView) -> None:
        """Draw heart icons for remaining lives (left HUD zone).

        Args:
            target: Destination surface.
            view: Current game state.
        """
        cfg = self._cfg
        zone = self._zone_lives

        # Cheat mode: the label takes the place of the hearts (lives do
        # not matter while invincible), centred in the same HUD box.
        if view.cheated:
            self._text.draw(
                target,
                "CHEATED",
                "cheated",
                cfg.color_pink,
                zone.center,
                anchor="center",
            )
            return

        heart = self._assets.sprite_frames("heart", cfg.heart_size)[0]
        gap = 6
        count = max(0, view.lives)
        start_x = zone.x + 12
        y = zone.centery - cfg.heart_size // 2

        for i in range(count):
            target.blit(heart, (start_x + i * (cfg.heart_size + gap), y))

    def _draw_title_level(
        self, target: pygame.Surface, view: GameView
    ) -> None:
        """Draw 'PAC-MAN' title and 'LVL. NN' centred in the full HUD bar.

        Args:
            target: Destination surface.
            view: Current game state.
        """
        cfg = self._cfg
        # Centre of the entire HUD container (not only the middle zone).
        cx = self.hud_rect.centerx
        cy = self.hud_rect.centery

        title_surf = self._text.render("PAC-MAN", "hud_big", cfg.color_yellow)
        level_str = f"LVL. {view.level:02d}"
        level_surf = self._text.render(level_str, "hud", cfg.color_text)

        gap = 4
        block_h = title_surf.get_height() + gap + level_surf.get_height()
        top_y = cy - block_h // 2

        target.blit(
            title_surf,
            (cx - title_surf.get_width() // 2, top_y),
        )
        target.blit(
            level_surf,
            (
                cx - level_surf.get_width() // 2,
                top_y + title_surf.get_height() + gap,
            ),
        )

    def _draw_stats(self, target: pygame.Surface, view: GameView) -> None:
        """Draw score (trophy) and timer (hourglass) stacked on the right.

        Each value sits on a white chip with black digits, matching the
        mockup (score on top, timer below).

        Args:
            target: Destination surface.
            view: Current game state.
        """
        cfg = self._cfg
        zone = self._zone_stats
        icon_size = cfg.hud_icon_size
        gap = 6
        chip_pad_x = 8
        chip_pad_y = 2

        # --- Score row (top half) ---
        score_str = f"{view.score:05d}"
        score_surf = self._text.render(score_str, "hud", self.CHIP_FG)
        trophy = self._assets.sprite_frames("trophy", icon_size)[0]

        chip_w = chip_pad_x * 2 + score_surf.get_width()
        chip_h = max(icon_size, score_surf.get_height() + chip_pad_y * 2)
        row_w = icon_size + gap + chip_w
        row_x = zone.right - row_w - 12
        row1_y = zone.y + (zone.h // 2 - chip_h) // 2

        target.blit(trophy, (row_x, row1_y + (chip_h - icon_size) // 2))
        chip_rect = pygame.Rect(
            row_x + icon_size + gap, row1_y, chip_w, chip_h
        )
        pygame.draw.rect(target, self.CHIP_BG, chip_rect)
        target.blit(
            score_surf,
            (
                chip_rect.x + chip_pad_x,
                chip_rect.centery - score_surf.get_height() // 2,
            ),
        )

        # --- Timer row (bottom half) – whole seconds, zero-padded ---
        time_str = f"{max(0, int(view.time)):03d}"
        time_surf = self._text.render(time_str, "hud", self.CHIP_FG)
        hourglass = self._assets.sprite_frames("hourglass", icon_size)[0]

        chip_w = chip_pad_x * 2 + time_surf.get_width()
        chip_h = max(icon_size, time_surf.get_height() + chip_pad_y * 2)
        row_w = icon_size + gap + chip_w
        row_x = zone.right - row_w - 12
        row2_y = zone.y + zone.h // 2 + (zone.h // 2 - chip_h) // 2

        target.blit(hourglass, (row_x, row2_y + (chip_h - icon_size) // 2))
        chip_rect = pygame.Rect(
            row_x + icon_size + gap, row2_y, chip_w, chip_h
        )
        pygame.draw.rect(target, self.CHIP_BG, chip_rect)
        target.blit(
            time_surf,
            (
                chip_rect.x + chip_pad_x,
                chip_rect.centery - time_surf.get_height() // 2,
            ),
        )
