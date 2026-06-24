import pygame_menu as pm
from .helper_functions import get_custom_theme

def create_credits_menu(screen):
    """
    creates and returns an instance of the credits menu
    :param screen:
    :return:
    """

    theme = get_custom_theme().copy()
    theme.widget_font_size = 15
    theme.widget_background_color = (0, 0, 0)
    theme.widget_margin = (0,0)

    creditsMenu = pm.Menu(title="Credits",
                          width=screen.get_width(),
                          height=screen.get_height(),
                          theme=theme)

    creditsMenu.add.label(title="Developed by:", font_size = 25, font_color = (255, 255, 0) )
    creditsMenu.add.label(title="Gazda Kacper")
    creditsMenu.add.label(title="Nowicki Szymon")

    creditsMenu.add.label(title="Lead artist:", font_size=25, font_color=(255, 255, 0))
    creditsMenu.add.label(title="Klaudiusz Opusiński")


    creditsMenu.add.label(title="")
    creditsMenu.add.label(title="")
    creditsMenu.add.label(title="")
    creditsMenu.add.button(title="Return", action=pm.events.BACK, font_size=25, background_color=(128, 128, 128))

    return creditsMenu