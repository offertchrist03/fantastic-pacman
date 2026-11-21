"""Image loading and pixel helpers.

Only operations reproducible with an MLX image buffer are used:
reading and writing single pixels, and cutting source rectangles.
"""

from __future__ import annotations

import sys

import pygame

from typing import Any
from .render_config import ASSETS_DIR, RenderConfig, Size
from .view_model import Direction


def warn(message: str) -> None:
    """Print a non-fatal render warning to stderr.

    Args:
        message: Text to print.
    """
    print(f"[render] {message}", file=sys.stderr)


def placeholder(size: Size) -> pygame.Surface:
    """Build a magenta/black checker used when a file cannot be loaded.

    Args:
        size: Width and height in pixels.

    Returns:
        A new surface.
    """
    surf = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(size[1]):
        for x in range(size[0]):
            on = ((x // 8) + (y // 8)) % 2 == 0
            surf.set_at((x, y), (255, 0, 255, 255) if on else (0, 0, 0, 255))
    return surf


def strip_black(src: pygame.Surface, threshold: int) -> pygame.Surface:
    """Make near-black pixels transparent (JPG has no alpha).

    A threshold is used instead of an exact color key because JPEG
    compression leaves noisy near-black pixels around sprites.

    Args:
        src: Source surface.
        threshold: Pixels whose brightest channel is below it vanish.

    Returns:
        A new surface with per-pixel alpha.
    """
    width, height = src.get_size()
    out = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(height):
        for x in range(width):
            r, g, b, _ = src.get_at((x, y))
            if max(r, g, b) >= threshold:
                out.set_at((x, y), (r, g, b, 255))
    return out


def scale_surface(src: pygame.Surface, size: Size) -> pygame.Surface:
    """Resize by averaging source blocks (alpha-weighted).

    Args:
        src: Source surface.
        size: Target width and height.

    Returns:
        A new surface of the requested size.
    """
    sw, sh = src.get_size()
    dw, dh = size
    out = pygame.Surface(size, pygame.SRCALPHA)
    for dy in range(dh):
        y0 = dy * sh // dh
        y1 = max(y0 + 1, (dy + 1) * sh // dh)
        for dx in range(dw):
            x0 = dx * sw // dw
            x1 = max(x0 + 1, (dx + 1) * sw // dw)
            r = g = b = a = n = 0
            for sy in range(y0, y1):
                for sx in range(x0, x1):
                    pr, pg, pb, pa = src.get_at((sx, sy))
                    r += pr * pa
                    g += pg * pa
                    b += pb * pa
                    a += pa
                    n += 1
            if a:
                out.set_at((dx, dy), (r // a, g // a, b // a, a // n))
    return out


def rotate_cw(src: pygame.Surface, turns: int) -> pygame.Surface:
    """Rotate by quarter turns clockwise, pixel by pixel.

    Args:
        src: Source surface.
        turns: Number of 90 degree clockwise turns.

    Returns:
        A new rotated surface (or ``src`` when ``turns % 4 == 0``).
    """
    out = src
    for _ in range(turns % 4):
        w, h = out.get_size()
        nxt = pygame.Surface((h, w), pygame.SRCALPHA)
        for y in range(w):
            for x in range(h):
                nxt.set_at((x, y), out.get_at((y, h - 1 - x)))
        out = nxt
    return out


def flip_horizontal(src: pygame.Surface) -> pygame.Surface:
    """Mirror a surface left to right.

    Args:
        src: Source surface.

    Returns:
        A new mirrored surface.
    """
    w, h = src.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        for x in range(w):
            out.set_at((x, y), src.get_at((w - 1 - x, y)))
    return out


def darken(surface: pygame.Surface, level: int) -> None:
    """Multiply every pixel by ``level / 255`` in place.

    Args:
        surface: Surface to darken.
        level: 0 (black) to 255 (unchanged).
    """
    surface.fill((level, level, level), special_flags=pygame.BLEND_RGB_MULT)


def orient(frame: pygame.Surface, direction: Direction) -> pygame.Surface:
    """Derive a facing from a right-facing square frame.

    Args:
        frame: Square frame facing right.
        direction: Wanted facing.

    Returns:
        The oriented frame. LEFT mirrors, so the sprite is not upside down.
    """
    if direction is Direction.LEFT:
        return flip_horizontal(frame)
    if direction is Direction.DOWN:
        return rotate_cw(frame, 1)
    if direction is Direction.UP:
        return rotate_cw(frame, 3)
    return frame


class AssetBank:
    """Loads, cuts, scales and caches every image of the game.

    Attributes:
        _cfg: Render configuration used to resolve sprite and image names.
        _sheets: Cache of raw (unscaled) animation frames per sprite key.
        _frames: Cache of scaled and oriented frames, keyed by sprite key,
            size and direction tag.
        _images: Cache of standalone images, keyed by image key and size.
    """

    def __init__(self, cfg: RenderConfig) -> None:
        """Create an empty bank.

        Args:
            cfg: Render configuration.
        """
        self._cfg = cfg
        self._sheets: dict[str, list[pygame.Surface]] = {}
        self._frames: dict[tuple[str, int, str], list[pygame.Surface]] = {}
        self._images: dict[tuple[str, Size | None], pygame.Surface] = {}

    def _load(self, path: str) -> pygame.Surface | None:
        """Load an image file and convert it to per-pixel alpha.

        Args:
            path: Filesystem path of the image.

        Returns:
            The loaded surface, or None if loading failed (a warning is
            printed to stderr in that case).
        """
        try:
            return pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError, OSError) as exc:
            warn(f"cannot load {path}: {exc}")
            return None

    def _sheet(self, key: str) -> list[pygame.Surface]:
        """Load the eight animation frames for ``key``.

        New layout (preferred)::

            assets/sprites/<folder>/Slice-1.png … Slice-8.png

        Legacy fallback: a single horizontal strip JPG
        ``assets/sprites/<folder>.png`` or
        ``assets/sprites/<folder>/<folder>.png``.

        Args:
            key: Sprite key from ``RenderConfig.sprites``.

        Returns:
            Cached list of unscaled frames with near-black pixels made
            transparent. A single placeholder frame is returned when
            nothing could be loaded.
        """
        if key in self._sheets:
            return self._sheets[key]

        folder_name = self._cfg.sprites.get(key, "")
        folder = ASSETS_DIR / "sprites" / folder_name
        frame_size = self._cfg.frame_size
        frames: list[Any] = []

        # Preferred: individual 100×100 PNG slices.
        if folder.is_dir():
            for i in range(1, 9):
                path = folder / f"Slice-{i}.png"
                raw = self._load(str(path))
                if raw is None:
                    continue
                frame = strip_black(raw, self._cfg.black_threshold)
                frames.append(frame)

        # Legacy strip fallback…
        if not frames:
            candidates = [
                ASSETS_DIR / "sprites" / f"{folder_name}.png",
                folder / f"{folder_name}.png",
            ]
            for strip_path in candidates:
                raw = self._load(str(strip_path))
                if raw is None:
                    continue
                img = strip_black(raw, self._cfg.black_threshold)
                fw = min(frame_size, img.get_width())
                fh = img.get_height()
                count = max(1, img.get_width() // fw)
                frames = [
                    img.subsurface(pygame.Rect(i * fw, 0, fw, fh)).copy()
                    for i in range(count)
                ]
                break

        if not frames:
            frames = [placeholder((frame_size, frame_size))]

        self._sheets[key] = frames
        return frames

    def sprite_frames(
        self,
        key: str,
        size: int,
        direction: Direction | None = None,
    ) -> list[pygame.Surface]:
        """Get the animation frames of a sprite sheet.

        Args:
            key: Sprite key from ``RenderConfig.sprites``.
            size: Target square size in pixels.
            direction: Facing to derive, or None to keep the original.

        Returns:
            Cached list of scaled frames.
        """
        tag = direction.value if direction else ""
        cache_key = (key, size, tag)
        if cache_key not in self._frames:
            frames = [scale_surface(f, (size, size)) for f in self._sheet(key)]
            if direction is not None:
                frames = [orient(f, direction) for f in frames]
            self._frames[cache_key] = frames
        return self._frames[cache_key]

    def image(self, key: str, size: Size | None = None) -> pygame.Surface:
        """Get a standalone image from ``assets/game``.

        Args:
            key: Image key from ``RenderConfig.images``.
            size: Optional target size.

        Returns:
            Cached surface.
        """
        cache_key = (key, size)
        if cache_key not in self._images:
            if size is None:
                path = ASSETS_DIR / "game" / self._cfg.images.get(key, "")
                self._images[cache_key] = (
                    self._load(str(path)) or placeholder((64, 64))
                )
            else:
                self._images[cache_key] = scale_surface(
                    self.image(key), size
                )
        return self._images[cache_key]

    def image_by_width(self, key: str, width: int) -> pygame.Surface:
        """Get an image scaled to ``width`` keeping its aspect ratio.

        Args:
            key: Image key from ``RenderConfig.images``.
            width: Target width in pixels.

        Returns:
            Cached surface.
        """
        raw = self.image(key)
        height = max(1, raw.get_height() * width // max(1, raw.get_width()))
        return self.image(key, (width, height))
