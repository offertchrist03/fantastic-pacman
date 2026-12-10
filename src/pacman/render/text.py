"""Cached text rendering (glyphs are rendered once, then only blitted)."""

from __future__ import annotations

from pacman.cli import Reporter
import pygame

from .render_config import Color, RenderConfig


class TextRenderer:
    """Renders text with the fonts declared in the configuration."""

    def __init__(self, cfg: RenderConfig) -> None:
        """Initialise the font module.

        Args:
            cfg: Render configuration.
        """
        pygame.font.init()
        self.reporter: Reporter = Reporter("TextRenderer")
        self._cfg: RenderConfig = cfg
        self._fonts: dict[str, pygame.font.Font] = {}
        self._cache: dict[tuple[str, str, Color], pygame.Surface] = {}

    def _font(self, role: str) -> pygame.font.Font:
        font = self._fonts.get(role)
        if font is None:
            spec = self._cfg.fonts[role]
            try:
                font = pygame.font.Font(str(spec.file), spec.size)
            except (pygame.error, FileNotFoundError, OSError) as exc:
                self.reporter.warning(f"Font '{role}' unavailable: {exc}")
                font = pygame.font.Font(None, spec.size)
            self._fonts[role] = font
        return font

    def render(self, text: str, role: str, color: Color) -> pygame.Surface:
        """Render (or fetch from cache) a line of text.

        Args:
            text: The text.
            role: Font role from ``RenderConfig.fonts``.
            color: Text color.

        Returns:
            Surface holding the text.
        """
        key = (text, role, color)
        surf = self._cache.get(key)
        if surf is None:
            if len(self._cache) > 512:
                self._cache.clear()
            aa = self._cfg.fonts[role].antialias
            surf = self._font(role).render(text, aa, color)
            self._cache[key] = surf
        return surf

    def draw(
        self,
        target: pygame.Surface,
        text: str,
        role: str,
        color: Color,
        pos: tuple[int, int],
        anchor: str = "center",
        backdrop: Color | None = None,
        pad: int = 6,
    ) -> pygame.Rect:
        """Blit text on ``target``.

        Args:
            target: Destination surface.
            text: The text.
            role: Font role.
            color: Text color.
            pos: Anchor position.
            anchor: Rect attribute used with ``pos`` (e.g. "midtop").
            backdrop: Optional color of a box drawn behind the text.
            pad: Horizontal padding of the backdrop.

        Returns:
            The rectangle covered by the text.
        """
        surf = self.render(text, role, color)
        rect = surf.get_rect(**{anchor: pos})
        if backdrop is not None:
            pygame.draw.rect(target, backdrop, rect.inflate(pad * 2, pad))
        target.blit(surf, rect)
        return rect

    def wrap(self, text: str, role: str, max_width: int) -> list[str]:
        """Word-wrap text to a pixel width.

        Args:
            text: Text, possibly with newlines.
            role: Font role used for measuring.
            max_width: Maximum line width in pixels.

        Returns:
            The wrapped lines (empty lines are kept).
        """
        font = self._font(role)
        lines: list[str] = []
        for paragraph in text.splitlines():
            current = ""
            for word in paragraph.split():
                candidate = f"{current} {word}".strip()
                if current and font.size(candidate)[0] > max_width:
                    lines.append(current)
                    current = word
                else:
                    current = candidate
            lines.append(current)
        return lines
