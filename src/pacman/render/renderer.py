"""Public facade of the render package.

Owns the window, page state and navigation between screens.

Navigation (see also the facade documentation):

- Main Menu (start page)
    ENTER          -> GAME
    H / Help btn   -> INSTRUCTIONS
    R              -> README
    ESC            -> quit

- Instructions / README
    ESC            -> MENU

- Game
    SPACE / P      -> pause toggle
    C              -> cheat toggle
    ESC            -> MENU

- Win / Lose
    ENTER          -> save score then MENU
    ESC            -> MENU (discard)
"""

from __future__ import annotations

from pacman.cli import Reporter
import json
from pathlib import Path
from typing import Callable

import pygame

from ..game import PacmanPlay, PlayState
from .assets import AssetBank, darken
from .background import ScrollingBackground
from .render_config import RenderConfig, DEFAULT_CONFIG
from .game_screen import GameScreen
from .reading_md import TextPage
from .text import TextRenderer
from .view_model import Direction, GameView, PacmanView, Page

# Keyboard -> direction (arrows and WASD).
_KEY_DIRECTION: dict[int, Direction] = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


class Renderer:
    """Owns the window and draws any page from read-only data.

    Per frame: ``begin_frame()``, one ``show_*()``, then ``present()``.
    The class also runs a simple event loop for menu navigation until a
    full core game loop is wired in.

    Attributes:
        page: Page currently shown.
        on_start_game: Optional callback fired when a game is started.
        on_quit: Optional callback fired when the app is closed.
    """

    def __init__(
        self,
        pacman_play: PacmanPlay,
        render_cfg: RenderConfig | None = None,
    ) -> None:
        """Open the window and load the shared resources.

        Args:
            pacman_play: Game logic object that gets steered and drawn.
            render_cfg: Render configuration. Falls back to
                ``DEFAULT_CONFIG`` when omitted.
        """
        self.reporter: Reporter = Reporter("Renderer")
        self._render_cfg = render_cfg or DEFAULT_CONFIG
        self._pacman_play = pacman_play
        self._paused: bool = False
        pygame.init()
        pygame.display.set_caption(self._render_cfg.caption)
        self._screen = pygame.display.set_mode(self._render_cfg.window_size)
        self._clock = pygame.time.Clock()
        self._assets = AssetBank(self._render_cfg)
        self._text = TextRenderer(self._render_cfg)
        self._bg = ScrollingBackground(self._render_cfg, self._assets)
        self._text_page = TextPage(self._render_cfg, self._assets, self._text)
        self._game_screen = GameScreen(
            self._render_cfg, self._assets, self._text
        )

        self.page: Page = Page.MENU
        self._running = True
        self._highscores: list[tuple[str, int]] = []
        self._load_highscores()

        # Optional callbacks the future core can register.
        self.on_start_game: Callable[[], None] | None = None
        self.on_quit: Callable[[], None] | None = None

    # High-score persistence
    def _highscore_path(self) -> Path:
        """Resolve the high-score file path, creating parents if needed.

        Returns:
            Path of the leaderboard JSON file.
        """
        path = self._render_cfg.highscore_file
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _load_highscores(self) -> None:
        """Read the leaderboard from disk.

        Names are upper-cased and cut to ``name_max_length``, duplicate
        entries are dropped, and only the best ``max_highscores`` are
        kept. A missing file gives an empty list; an unreadable one also
        gives an empty list and prints a warning.
        """
        path = self._highscore_path()
        if not path.is_file():
            self._highscores = []
            return
        try:
            with path.open(encoding="utf-8") as fh:
                data = json.load(fh)
            max_len = self._render_cfg.name_max_length
            scores = []
            for entry in data:
                name = str(entry.get("name", "???"))[:max_len]
                score = int(entry.get("score", 0))
                scores.append((name.upper(), score))

            scores = list(set(scores))

            scores.sort(key=lambda t: t[1], reverse=True)
            self._highscores = scores[: self._render_cfg.max_highscores]
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            self._pacman_play.reporter.warning(
                f"cannot load highscores: {exc}"
            )
            self._highscores = []

    def save_highscore(self, name: str, score: int) -> None:
        """Add a score to the leaderboard and write it to disk.

        The name is trimmed, upper-cased and cut to ``name_max_length``;
        an empty name becomes ``ANON``. Only the best ``max_highscores``
        entries are kept. If the write fails a warning is printed, but
        the in-memory list is still updated.

        Args:
            name: Player name.
            score: Score to record.
        """
        limit = self._render_cfg.name_max_length
        name = name.strip().upper()[:limit] or "ANON"
        self._highscores.append((name, int(score)))
        self._highscores.sort(key=lambda t: t[1], reverse=True)
        self._highscores = self._highscores[: self._render_cfg.max_highscores]
        path = self._highscore_path()
        try:
            payload = [{"name": n, "score": s} for n, s in self._highscores]
            with path.open("w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2)
        except OSError as exc:
            self.reporter.error(exc)

    # Frame protocol
    def begin_frame(self) -> float:
        """Clear the screen and advance the background.

        Returns:
            Delta time in seconds since the previous frame.
        """
        dt = self._clock.tick(self._render_cfg.fps) / 1000.0
        self._screen.fill(self._render_cfg.color_bg)
        self._bg.update(dt)
        self._bg.draw(self._screen)
        return dt

    def present(self) -> None:
        """Flip the display buffers."""
        pygame.display.flip()

    # Main menu drawing
    def show_menu(self) -> None:
        """Draw the main menu: logo, high scores, HELP button, prompt."""
        render_cfg = self._render_cfg
        w, h = render_cfg.window_size

        # Title image (PAC-MAN logo)
        title = self._assets.image_by_width(
            "title", render_cfg.menu_title_width
        )
        title_rect = title.get_rect(midtop=(w // 2, render_cfg.menu_title_y))
        self._screen.blit(title, title_rect)

        # High-score list
        self._draw_highscore_list()

        # HELP button (top-right yellow box)
        self._draw_help_button()
        self._draw_exit_button()

        # Bottom prompt
        self._text.draw(
            self._screen,
            "PRESS ENTER TO PLAY",
            "button",
            render_cfg.color_text,
            (w // 2, render_cfg.menu_prompt_y),
            anchor="center",
            backdrop=render_cfg.color_black,
            pad=8,
        )

    def _draw_highscore_list(self) -> None:
        """Draw the ranked high-score lines in the middle of the menu."""
        render_cfg = self._render_cfg
        w = render_cfg.window_size[0]
        y = render_cfg.menu_list_y
        step = render_cfg.menu_list_step
        dots = render_cfg.score_dots

        # Demo / placeholder scores when the file is empty so the layout
        # matches the showcase mockup.
        scores = self._highscores
        if not scores:
            self._text.draw(
                self._screen,
                "<No score yet>",
                "list",
                render_cfg.color_text,
                (w // 2, y),
                anchor="center",
            )
            scores = []

        # Fixed width for the "NAME......SCORE" block so every line aligns.
        # name + dots fill `name_max_length + len(dots)` characters, then
        # the score.
        block_width = render_cfg.name_max_length + len(dots)

        for name, score in scores[: render_cfg.max_highscores]:
            # "DOE......455" style: name immediately followed by dots,
            # no spaces
            filled = (name + dots * 3)[:block_width]
            line = f"{filled}{score}"
            self._text.draw(
                self._screen,
                line,
                "list",
                render_cfg.color_text,
                (w // 2, y),
                anchor="center",
            )
            y += step

    def _draw_help_button(self) -> pygame.Rect:
        """Draw the yellow HELP button.

        Returns:
            The button rectangle, handy for hit tests.
        """
        render_cfg = self._render_cfg
        # help_box is (x, y, w, h) in scaled coordinates
        bx, by, bw, bh = render_cfg.help_box
        rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(self._screen, render_cfg.color_yellow, rect)
        self._text.draw(
            self._screen,
            "HELP (H)",
            "button",
            render_cfg.color_black,
            rect.center,
            anchor="center",
        )
        return rect

    def _draw_exit_button(self) -> pygame.Rect:
        """Draw the yellow HELP button.

        Returns:
            The button rectangle, handy for hit tests.
        """
        render_cfg = self._render_cfg
        # help_box is (x, y, w, h) in scaled coordinates
        bx, by, bw, bh = render_cfg.quit_box
        rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(self._screen, render_cfg.color_lose, rect)
        self._text.draw(
            self._screen,
            "QUIT (ESC)",
            "button",
            render_cfg.color_black,
            rect.center,
            anchor="center",
        )
        return rect

    def help_button_rect(self) -> pygame.Rect:
        """Return the HELP button rectangle, for click tests.

        Returns:
            A new rect built from ``RenderConfig.help_box``.
        """
        bx, by, bw, bh = self._render_cfg.help_box
        return pygame.Rect(bx, by, bw, bh)

    def quit_button_rect(self) -> pygame.Rect:
        """Return the QUIT button rectangle, for click tests.

        Returns:
            A new rect built from ``RenderConfig.quit_box``.
        """
        bx, by, bw, bh = self._render_cfg.quit_box
        return pygame.Rect(bx, by, bw, bh)

    # Instructions / README (same layout, different source file)
    def show_instructions(self) -> None:
        """Draw the instructions page.

        The text comes from ``RenderConfig.instructions_file``.
        """
        self._text_page.draw(self._screen, self._render_cfg.instructions_file)

    def show_readme(self) -> None:
        """Draw the README page from ``RenderConfig.readme_file``."""
        self._text_page.draw(self._screen, self._render_cfg.readme_file)

    def show_game(self, view: GameView) -> None:
        """Draw the gameplay page from a read-only view.

        The background is dimmed, then the HUD and maze are drawn. While
        the game is paused the frame is darkened and a PAUSED label is
        added on top.

        Args:
            view: Snapshot of the current game state.
        """
        dim = pygame.Surface(self._render_cfg.window_size, pygame.SRCALPHA)
        dim.fill((0, 0, 0, self._render_cfg.game_bg_dim))
        self._screen.blit(dim, (0, 0))
        self._game_screen.draw(self._screen, view)
        if self._paused:
            # Backdrop filter: everything already drawn goes to 60 %
            # brightness (153 / 255), then the label is drawn on top.
            darken(self._screen, 153)
            self._text.draw(
                self._screen,
                "PAUSED",
                "hud_big",
                self._render_cfg.color_yellow,
                (
                    self._render_cfg.window_size[0] // 2,
                    self._render_cfg.pause_y,
                ),
                anchor="center",
                backdrop=self._render_cfg.color_black,
                pad=12,
            )

    def handle_game_events(self) -> None:
        """Process the event queue while a game is running.

        ESC abandons the run (a fresh one is created) and goes back to
        the menu. P or SPACE toggles pause, C toggles cheat mode, and
        the arrow keys / WASD steer PAC-MAN unless the game is paused.
        Closing the window stops the app.

        Side effects:
            Updates ``self.page``, ``self._paused`` and ``self._running``
            and calls ``restart``, ``toggle_cheat`` or ``steer`` on the
            game object.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                if self.on_quit:
                    self.on_quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # Leaving a game abandons it: the run is destroyed and
                    # a brand new one (new maze, score, lives, timer) is
                    # created, so ENTER on the menu always starts fresh.
                    self._paused = False
                    self._pacman_play.restart()
                    self.page = Page.MENU
                    return
                if event.key == pygame.K_n:
                    # Go to next level
                    self._pacman_play.up_level()
                if event.key in (pygame.K_p, pygame.K_SPACE):
                    self._paused = not self._paused
                if event.key == pygame.K_c:
                    self._pacman_play.toggle_cheat()
                if event.key in _KEY_DIRECTION and not self._paused:
                    self._pacman_play.steer(_KEY_DIRECTION[event.key])

    @staticmethod
    def demo_game_view() -> GameView:
        """Build a placeholder ``GameView`` (blank 11x10 grid, no ghosts).

        Returns:
            A view that can be drawn before the core is connected.
        """
        cols, rows = 11, 10
        grid = [[0 for _ in range(cols)] for _ in range(rows)]
        return GameView(
            grid=grid,
            pacman=PacmanView(x=5, y=5, direction=Direction.RIGHT),
            ghosts=[],
            items=[],
            time=90,
            score=0,
            lives=3,
            level=1,
            cheated=False,
        )

    def run_game_loop(self) -> Page:
        """Run the game until ESC, game over, or window close.

        Each frame goes events -> ``update(dt)`` -> ``to_game_view()``
        -> draw, so the logic never draws and the drawing never touches
        the logic.

        When the run ends (WIN / LOSE) the end page registers the
        score, a fresh run is created, and the page goes back to the
        menu.

        Returns:
            The page to show next.
        """
        play = self._pacman_play
        self.page = Page.GAME
        self._paused = False
        while self._running and self.page is Page.GAME:
            self.handle_game_events()
            if not self._running or self.page is not Page.GAME:
                break
            dt = self.begin_frame()
            if not self._paused:
                play.update(dt)
            self.show_game(play.to_game_view())
            self.present()
            if play.state in (PlayState.WIN, PlayState.LOSE):
                self.run_end_loop(
                    win=play.state is PlayState.WIN, score=play.score
                )
                if self._running:
                    play.restart()      # next ENTER starts a new run
                self.page = Page.MENU
        return self.page

    # Win / Lose pages (score registration)
    def show_end(self, win: bool, score: int, name: str) -> None:
        """Draw the WIN / LOSE page with the name being typed.

        Args:
            win: True for the win page, False for game over.
            score: Final score of the run.
            name: Name typed so far.
        """
        cfg = self._render_cfg
        w = cfg.window_size[0]
        accent = cfg.color_win if win else cfg.color_lose

        # Darken the background so the page stays readable.
        dim = pygame.Surface(cfg.window_size, pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        self._screen.blit(dim, (0, 0))

        # All vertical positions in the config are centres.
        title = self._assets.image_by_width("title", cfg.end_title_width)
        self._screen.blit(
            title, title.get_rect(center=(w // 2, cfg.end_title_y))
        )
        self._text.draw(
            self._screen,
            "YOU WIN" if win else "GAME OVER",
            "title",
            accent,
            (w // 2, cfg.end_headline_y),
        )

        face = self._assets.image(
            "face_smile" if win else "face_sad",
            (cfg.end_face_size, cfg.end_face_size),
        )
        self._screen.blit(
            face, face.get_rect(center=(w // 2, cfg.end_face_y))
        )

        self._text.draw(
            self._screen, "FINAL SCORE", "label", cfg.color_text,
            (w // 2, cfg.end_label_y),
        )
        self._text.draw(
            self._screen,
            f"{score:0{cfg.final_score_digits}d}",
            "score",
            accent,
            (w // 2, cfg.end_score_y),
        )

        # Name field: panel + border, typed text, blinking underscore.
        box = pygame.Rect(cfg.name_box)
        pygame.draw.rect(self._screen, cfg.color_panel, box)
        pygame.draw.rect(self._screen, accent, box, 3)
        if name:
            rect = self._text.draw(
                self._screen, name, "hud_big", cfg.color_text, box.center,
            )
            if (pygame.time.get_ticks() // 500) % 2 == 0:
                pygame.draw.rect(
                    self._screen,
                    cfg.color_text,
                    pygame.Rect(
                        rect.right + 4, rect.bottom - 4, rect.h // 2, 4
                    ),
                )
        else:
            self._text.draw(
                self._screen, "TYPE YOUR NAME", "hud", cfg.color_placeholder,
                box.center,
            )

        self._text.draw(
            self._screen,
            "ENTER: SAVE    ESC: SKIP",
            "button",
            cfg.color_text,
            (w // 2, cfg.instr_prompt_y),
            backdrop=cfg.color_black,
            pad=8,
        )

    def run_end_loop(self, win: bool, score: int) -> None:
        """Let the player type a name and register the score.

        ENTER saves ``name -> score`` to the leaderboard, ESC discards.
        Either way the page goes back to the menu. Letters and digits
        only, upper-cased, at most ``name_max_length`` characters.

        Args:
            win: True for the win page, False for game over.
            score: Final score of the run.
        """
        cfg = self._render_cfg
        self.page = Page.WIN if win else Page.LOSE
        name = ""

        # Keys still being hammered at the moment of the last hit (WASD,
        # arrows) must not end up in the name field: drop what is queued
        # and ignore the keyboard for a short moment.
        pygame.event.clear()
        locked_until = pygame.time.get_ticks() + 700

        while self._running and self.page in (Page.WIN, Page.LOSE):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._running = False
                    if self.on_quit:
                        self.on_quit()
                    return
                if event.type != pygame.KEYDOWN:
                    continue
                if pygame.time.get_ticks() < locked_until:
                    continue
                if event.key == pygame.K_ESCAPE:
                    self.page = Page.MENU
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.save_highscore(name, score)
                    self.page = Page.MENU
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    char = event.unicode
                    if (
                        char
                        and (
                            (char.isascii() and char.isalnum()) or char == " "
                        )
                        and len(name) < cfg.name_max_length
                    ):
                        name += char.upper()

            if self.page is Page.MENU:
                break
            self.begin_frame()
            self.show_end(win, score, name)
            self.present()

    # Event handling for the menu (and simple page transitions)
    def handle_menu_events(self) -> None:
        """Process the event queue while the main menu is active.

        ENTER starts the game, H or the HELP button opens the
        instructions, R opens the README, and ESC or closing the window
        quits.

        Side effects:
            May change ``self.page`` or set ``self._running`` to False.
        """
        help_rect = self.help_button_rect()
        quit_rect = self.quit_button_rect()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                if self.on_quit:
                    self.on_quit()
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._running = False
                    if self.on_quit:
                        self.on_quit()
                    return
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.page = Page.GAME
                    if self.on_start_game:
                        self.on_start_game()
                    return
                if event.key == pygame.K_h:
                    self._text_page.reset_scroll()
                    self.page = Page.INSTRUCTIONS
                    return
                if event.key == pygame.K_r:
                    self._text_page.reset_scroll()
                    self.page = Page.README
                    return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if help_rect.collidepoint(event.pos):
                    self._text_page.reset_scroll()
                    self.page = Page.INSTRUCTIONS
                    return
                if quit_rect.collidepoint(event.pos):
                    self._running = False
                    if self.on_quit:
                        self.on_quit()
                    return

    def handle_text_page_events(self) -> None:
        """Process events while Instructions or README is active.

        ESC / window-close returns to the main menu (or quits on close).
        Mouse wheel and arrow / page keys scroll long content.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                if self.on_quit:
                    self.on_quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.page = Page.MENU
                    self._text_page.reset_scroll()
                    return
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    self._text_page.scroll_by(self._text_page.SCROLL_STEP)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    self._text_page.scroll_by(-self._text_page.SCROLL_STEP)
                elif event.key == pygame.K_PAGEDOWN:
                    self._text_page.scroll_by(self._text_page.PAGE_STEP)
                elif event.key == pygame.K_PAGEUP:
                    self._text_page.scroll_by(-self._text_page.PAGE_STEP)
            if event.type == pygame.MOUSEWHEEL:
                # event.y > 0 => wheel up => content moves down
                self._text_page.scroll_by(
                    -event.y * self._text_page.SCROLL_STEP
                )

    # Simple standalone loop (useful until core is wired)
    def run_menu_loop(self) -> Page:
        """Run menu + text pages until GAME is requested or the user quits.

        Returns:
            The page that should be shown next (typically GAME) or MENU
            if the user quit.
        """
        while self._running and self.page is not Page.GAME:
            if self.page is Page.MENU:
                self.handle_menu_events()
            elif self.page in (Page.INSTRUCTIONS, Page.README):
                self.handle_text_page_events()
            else:
                # Unknown page – fall back to menu
                self.page = Page.MENU

            if not self._running:
                break

            self.begin_frame()
            if self.page is Page.MENU:
                self.show_menu()
            elif self.page is Page.INSTRUCTIONS:
                self.show_instructions()
            elif self.page is Page.README:
                self.show_readme()
            self.present()

        return self.page

    @property
    def running(self) -> bool:
        """Whether the application should keep running."""
        return self._running

    def quit(self) -> None:
        """Shut pygame down."""
        pygame.quit()
