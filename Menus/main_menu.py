import pygame_menu as pm

from .helper_functions import resize_buttons
from .helper_functions import get_default_menu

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

    main_menu = get_default_menu("Main Menu", screen)

    main_menu.add.button(title="Start game", action=create_save_selector_menu(screen, load_game) )

    main_menu.add.button(title="Settings", action=create_settings_menu(screen, settings, settings_update))

    main_menu.add.button(title="Credits", action=create_credits_menu(screen))

    main_menu.add.button(title="Exit game", action=pm.events.EXIT)

    resize_buttons(main_menu)
    return main_menu