import pygame_menu as pm
from .helper_functions import get_custom_theme
from .helper_functions import get_default_menu

def create_credits_menu(screen):
    """
    creates and returns an instance of the credits menu
    :param screen:
    :return:
    """

    credits_menu = get_default_menu("Credits", screen)

    credits_menu._theme.widget_font_size = 15
    credits_menu._theme.widget_background_color = (0, 0, 0)
    credits_menu._theme.widget_margin = (0,0)

    credits_menu.add.label(title="Developed by:", font_size = 25, font_color = (255, 255, 0) )
    credits_menu.add.label(title="Gazda Kacper")
    credits_menu.add.label(title="Nowicki Szymon")

    credits_menu.add.label(title="Lead artist:", font_size=25, font_color=(255, 255, 0))
    credits_menu.add.label(title="Klaudiusz Opusiński")


    credits_menu.add.label(title="")
    credits_menu.add.label(title="")
    credits_menu.add.label(title="")
    credits_menu.add.button(title="Return", action=pm.events.BACK, font_size=25, background_color=(128, 128, 128))

    return credits_menu