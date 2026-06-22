import pygame_menu as pm
from .settings_menu import settings_menu

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


# Main Function
def main_menu(screen, settings):
    mainMenu = pm.Menu(title="Main Menu",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=pm.themes.THEME_DARK)

    mainMenu._theme.widget_background_color = BLACK
    mainMenu._theme.widget_font_color = WHITE
    mainMenu._theme.widget_font_size = 25
    mainMenu._theme.widget_border_color = WHITE
    mainMenu._theme.widget_border_width = 2
    mainMenu._theme.widget_margin = (0,20)

    mainMenu.add.button(title="Start game", action=mainMenu.disable)

    mainMenu.add.button(title="Settings", font_color=WHITE, action=settings_menu(screen, settings))

    mainMenu.add.button(title="Exit game", action=pm.events.EXIT)

    mainMenu.mainloop(screen)
