"""Public facade of the render package.
will at first display main menu

action on the main menu:
Pressing "ENTER": redirect to GAME page where user can play
Pressing "ESC": quit the game
Pressing "H" or click on help button: redirect to INSTRUCTION page
Pressing "R" or click on help button: redirect to README page

action on the INSTRUCTION or README page:
Pressing "ESC": redirect to main menu

action on the game page:
Pressing "space" or "p": pause the game
Pressing "c": activate cheat mode, that make PACMAN not edigible and make ghost edigible
Pressing "ESC": redirect to main menu

action on the win or lose page:
Pressing "ENTER": save score to the highscore_file (in RenderConfig) the redirect to main menu
Pressing "ESC": redirect to main menu without saving the score and pseudo
"""



class Renderer:
    """Owns the window and draws any page from read-only data.

    Per frame: ``begin_frame()``, one ``show_*()``, then ``present()``.
    """
    pass
