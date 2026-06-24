import pygame_menu as pm

from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme

from .settings_menu import create_settings_menu
from .credits_menu import create_credits_menu
from .save_selector_menu import create_save_selector_menu

def create_main_menu(screen, settings, settings_update, load_game):
    """
    creates and returns an instance of the main menu
    :param screen:
    :param settings:
    :param settings_update:
    :param load_game:
    :return:
    """

    mainMenu = pm.Menu(title="Main Menu",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=get_custom_theme(),
                       keyboard_ignore_nonphysical=False
                       )

    mainMenu.add.button(title="Start game", action=create_save_selector_menu(screen, load_game) )

    mainMenu.add.button(title="Settings", action=create_settings_menu(screen, settings, settings_update))

    mainMenu.add.button(title="Credits", action=create_credits_menu(screen))

    mainMenu.add.button(title="Exit game", action=pm.events.EXIT)

    resize_buttons(mainMenu)
    return mainMenu