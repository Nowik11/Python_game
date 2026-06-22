import pygame_menu as pm

from .settings_menu import settings_menu

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Main Function
def pause_menu(screen, settings, game):
    pauseMenu = pm.Menu(title="Paused",
                       width=screen.get_width(),
                       height=screen.get_height(),
                       theme=pm.themes.THEME_DARK)

    pauseMenu._theme.widget_background_color = BLACK
    pauseMenu._theme.widget_font_color = WHITE
    pauseMenu._theme.widget_font_size = 25
    pauseMenu._theme.widget_border_color = WHITE
    pauseMenu._theme.widget_border_width = 2
    pauseMenu._theme.widget_margin = (0,20)

    pauseMenu.add.button(title="Resume", action=pauseMenu.disable)

    pauseMenu.add.button(title="Settings", font_color=WHITE, action=settings_menu(screen, settings))

    pauseMenu.add.button(title="Save and exit",
                         action= lambda: (
                             setattr(game, 'is_running', False),
                             pauseMenu.disable()
                         )
    )


    pauseMenu.mainloop(screen)