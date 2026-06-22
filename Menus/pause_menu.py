import pygame_menu
import pygame_menu as pm
import pygame

from .settings_menu import settings_menu

# Main Function
def create_pause_menu(screen, settings, settings_update, on_save, on_game_resume):
    pygame.key.set_repeat(0)

    pauseMenu = pm.Menu(title="Paused",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=pm.themes.THEME_DARK)

    pauseMenu.add.button(title="Resume", action=on_game_resume)

    pauseMenu.add.button(title="Settings", action=settings_menu(screen, settings, settings_update))

    pauseMenu.add.button(title="Save and exit", action=on_save)

    return pauseMenu