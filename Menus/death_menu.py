import pygame_menu as pm

from .helper_functions import get_custom_theme
from .helper_functions import get_default_menu

def create_death_menu(screen,back_to_menu, restart_from_last_save ):
    """
    creates and returns an instance of the death menu
    :param screen:
    :param back_to_menu:
    :param restart_from_last_save:
    :return:
    """

    death_menu = get_default_menu("Death Menu",screen)

    death_menu.add.label(title="YOU DIED", font_color = (255,0,0), font_size = 50, background_color = (0,0,0))



    death_menu.add.button(title="Respawn", action=restart_from_last_save)

    death_menu.add.button(title="Main Menu", action=back_to_menu)

    return death_menu