"""Shared text page used by Instructions and README screens.

Loads a plain-text / light markdown file and draws it under a smaller
PAC-MAN title on a darkened background. Long content can be scrolled
with the mouse wheel or the Up / Down / Page keys.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from .assets import AssetBank
from .render_config import RenderConfig
from .text import TextRenderer
from ..cli import Reporter


class TextPage:
    """Draws a title + multi-line text page from a file on disk."""

    # How many pixels one wheel notch / arrow key moves the text.
    SCROLL_STEP: int = 40
    PAGE_STEP: int = 200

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
        self.reporter: Reporter = Reporter("TextPage")
        self._cfg: RenderConfig = cfg
        self._assets: AssetBank = assets
        self._text: TextRenderer = text
        self._cache: dict[Path, list[str]] = {}
        self._scroll: int = 0
        self._max_scroll: int = 0
        self._current_path: Path | None = None

    def reset_scroll(self) -> None:
        """Reset the scroll offset (call when switching files / pages)."""
        self._scroll = 0

    def scroll_by(self, delta: int) -> None:
        """Move the text by ``delta`` pixels (positive = down / content up).

        Args:
            delta: Pixel amount to add to the scroll offset.
        """
        self._scroll = max(0, min(self._max_scroll, self._scroll + delta))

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
            self.reporter.warning(f"cannot read {path}: {exc}")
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
        w, h = cfg.window_size

        # Darken the background so body text stays readable.
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        target.blit(dim, (0, 0))

        # Smaller title than the main menu
        title = self._assets.image_by_width("title", cfg.instr_title_width)
        title_rect = title.get_rect(midtop=(w // 2, cfg.instr_title_y))
        target.blit(title, title_rect)

        # Visible text region (between title and bottom prompt)
        text_top = cfg.instr_text_y
        text_bottom = cfg.instr_prompt_y - 20
        clip_height = max(1, text_bottom - text_top)

        lines = self._load_lines(path)
        step = cfg.instr_line_step
        total_height = len(lines) * step
        self._max_scroll = max(0, total_height - clip_height)
        if self._current_path != path:
            self._current_path = path
            self._scroll = 0
        self._scroll = max(0, min(self._max_scroll, self._scroll))

        # Clip body text so it does not overlap title or prompt
        prev_clip = target.get_clip()
        target.set_clip(pygame.Rect(0, text_top, w, clip_height))

        x = cfg.instr_text_x
        y = text_top - self._scroll
        for line in lines:
            # Only spend time drawing lines that can be visible
            if y + step >= text_top and y <= text_bottom:
                self._text.draw(
                    target,
                    line,
                    "body",
                    cfg.color_text,
                    (x, y),
                    anchor="topleft",
                )
            y += step

        target.set_clip(prev_clip)

        # Bottom prompt (always on top of the text region)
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
