from .settings_menu import create_settings_menu
from .helper_functions import resize_buttons
from .helper_functions import get_default_menu

# Main Function
def create_pause_menu(screen, settings, settings_update, on_exit, on_game_resume):
    """
    creates and returns an instance of the pause menu
    :param screen:
    :param settings:
    :param settings_update:
    :param on_exit:
    :param on_game_resume:
    :return:
    """

    pause_menu = get_default_menu("Paused", screen)

    pause_menu._theme.background_color += (0,)

    pause_menu.add.button(title="Resume", action=on_game_resume)

    pause_menu.add.button(title="Settings", action=create_settings_menu(screen, settings, settings_update))

    pause_menu.add.button(title="Exit", action=on_exit)

    resize_buttons(pause_menu)
    return pause_menu