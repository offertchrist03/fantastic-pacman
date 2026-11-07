"""Menu background built from the cover images.

``cover_1`` scrolls slowly and dimmed; ``cover_2`` stays fixed on top.
Both share the page color, so they are merged with a per-channel
maximum (a plain per-pixel operation, also possible on an MLX image).
"""

from __future__ import annotations

import pygame

from .assets import AssetBank, darken
from .render_config import RenderConfig


class ScrollingBackground:
    """Two stacked cover layers, one of them scrolling."""

    def __init__(self, cfg: RenderConfig, assets: AssetBank) -> None:
        """Load the layers.

        Args:
            cfg: Render configuration.
            assets: Shared asset bank.
        """
        self._cfg = cfg
        self._static = assets.image("cover_static")
        self._scroll = assets.image("cover_scroll").copy()
        darken(self._scroll, cfg.bg_scroll_dim)
        self._offset = 0.0

    def update(self, dt: float) -> None:
        """Advance the scrolling layer.

        Args:
            dt: Elapsed seconds since last frame.
        """
        height = max(1, self._scroll.get_height())
        self._offset = (self._offset + self._cfg.bg_scroll_speed * dt) % height

    def draw(self, target: pygame.Surface) -> None:
        """Draw both layers over a target already filled with the page color.

        Args:
            target: Destination surface.
        """
        height = self._scroll.get_height()
        y = int(self._offset)
        flag = pygame.BLEND_RGB_MAX
        target.blit(self._scroll, (0, y), special_flags=flag)
        target.blit(self._scroll, (0, y - height), special_flags=flag)
        target.blit(self._static, (0, 0), special_flags=flag)
