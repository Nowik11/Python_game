import pygame_menu as pm

from .settings_menu import create_settings_menu
from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme

# Main Function
def create_pause_menu(screen, settings, settings_update, on_exit, on_game_resume):
    theme = get_custom_theme().copy()
    theme.background_color = (0,0,0,0)

    pauseMenu = pm.Menu(title="Paused",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=theme,
                        keyboard_ignore_nonphysical=False
                        )

    pauseMenu.add.button(title="Resume", action=on_game_resume)

    pauseMenu.add.button(title="Settings", action=create_settings_menu(screen, settings, settings_update))

    pauseMenu.add.button(title="Exit", action=on_exit)

    resize_buttons(pauseMenu)
    return pauseMenu