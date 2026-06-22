import pygame_menu as pm
import pygame
from .settings_menu import settings_menu

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

#Default menu theme
tempTheme = pm.themes.THEME_DARK
tempTheme.widget_background_color = BLACK
tempTheme.widget_font_color = WHITE
tempTheme.widget_font_size = 25
tempTheme.widget_margin = (0, 20)
tempTheme.widget_selection_effect = pm.widgets.HighlightSelection(2,5,5)

def create_main_menu(screen, settings, settings_update, on_game_start):
    pygame.key.set_repeat(0)

    mainMenu = pm.Menu(title="Main Menu",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=pm.themes.THEME_DARK)

    mainMenu.add.button(title="Start game", action=on_game_start)

    mainMenu.add.button(title="Settings", action=settings_menu(screen, settings, settings_update))

    mainMenu.add.button(title="Exit game", action=pm.events.EXIT)
    return mainMenu