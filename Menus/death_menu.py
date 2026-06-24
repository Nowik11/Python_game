import pygame_menu as pm

from .helper_functions import get_custom_theme

def create_death_menu(screen,back_to_menu, restart_from_last_save ):
    """
    creates and returns an instance of the death menu
    :param screen:
    :param back_to_menu:
    :param restart_from_last_save:
    :return:
    """

    deathMenu = pm.Menu(title="Death Menu",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=get_custom_theme(),
                       keyboard_ignore_nonphysical=False,
                       )

    deathMenu.add.label(title="YOU DIED", font_color = (255,0,0), font_size = 50, background_color = (0,0,0))



    deathMenu.add.button(title="Respawn", action=restart_from_last_save)

    deathMenu.add.button(title="Main Menu", action=back_to_menu)

    return deathMenu