"""Shared text page used by Instructions and README screens.

Loads a plain-text / light markdown file and draws it under the PAC-MAN
title on the scrolling background. Only simple formatting is applied
(headings stay bold-looking via a different font role; everything else
is body text). Full markdown rendering is intentionally avoided so the
code stays MLX-compatible.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from .assets import AssetBank, warn
from .config import RenderConfig
from .text import TextRenderer


class TextPage:
    """Draws a title + multi-line text page from a file on disk."""

    def __init__(
        self,
        cfg: RenderConfig,
        assets: AssetBank,
        text: TextRenderer,
    ) -> None:
        """Store shared render helpers.

        Args:
            cfg: Render configuration (layout, colours, paths).
            assets: Shared asset bank (title image).
            text: Cached text renderer.
        """
        self._cfg = cfg
        self._assets = assets
        self._text = text
        self._cache: dict[Path, list[str]] = {}

    def _load_lines(self, path: Path) -> list[str]:
        """Read and word-wrap the file; cache the result.

        Args:
            path: File to load.

        Returns:
            List of display lines (already wrapped to ``instr_max_width``).
        """
        if path in self._cache:
            return self._cache[path]

        try:
            raw = path.read_text(encoding="utf-8")
        except OSError as exc:
            warn(f"cannot read {path}: {exc}")
            raw = f"(missing file: {path.name})"

        # Drop a leading "#TITLE" line from the visual body; the page
        # already shows the PAC-MAN logo. Keep the rest of the content.
        lines_src = raw.splitlines()
        if lines_src and lines_src[0].startswith("#"):
            lines_src = lines_src[1:]

        body = "\n".join(lines_src).strip() or "(empty)"
        wrapped = self._text.wrap(body, "body", self._cfg.instr_max_width)
        self._cache[path] = wrapped
        return wrapped

    def draw(self, target: pygame.Surface, path: Path) -> None:
        """Draw the full text page onto ``target``.

        Args:
            target: Destination surface (already cleared / with background).
            path: Source file for the body text.
        """
        cfg = self._cfg
        w = cfg.window_size[0]

        # Title logo (same as main menu)
        title = self._assets.image_by_width("title", cfg.menu_title_width)
        title_rect = title.get_rect(midtop=(w // 2, cfg.instr_title_y))
        target.blit(title, title_rect)

        # Body text
        lines = self._load_lines(path)
        x = cfg.instr_text_x
        y = cfg.instr_text_y
        step = cfg.instr_line_step
        for line in lines:
            self._text.draw(
                target,
                line,
                "body",
                cfg.color_text,
                (x, y),
                anchor="topleft",
            )
            y += step

        # Bottom prompt
        self._text.draw(
            target,
            "PRESS ESC TO MAIN MENU",
            "button",
            cfg.color_text,
            (w // 2, cfg.instr_prompt_y),
            anchor="center",
            backdrop=cfg.color_black,
            pad=8,
        )
