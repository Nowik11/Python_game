import pygame_menu as pm

from .settings_menu import create_settings_menu
from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme

# Main Function
def create_pause_menu(screen, settings, settings_update, on_save, on_game_resume):
    theme = pm.themes.THEME_DARK
    theme.background_color = (0,0,0,0)

    pauseMenu = pm.Menu(title="Paused",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=get_custom_theme())

    pauseMenu.add.button(title="Resume", action=on_game_resume)

    pauseMenu.add.button(title="Settings", action=create_settings_menu(screen, settings, settings_update))

    pauseMenu.add.button(title="Save and exit", action=on_save)

    resize_buttons(pauseMenu)
    return pauseMenu