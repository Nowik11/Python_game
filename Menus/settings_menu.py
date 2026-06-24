import pygame_menu as pm
from .keybind_menu import keybind_menu
from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme

screen_sizes = [("800x600", (800,600)),
               ("1024x768", (1024,768)),
               ("1280x720", (1280,720)),
               ("1440x1080", (1440,1080)),
               ("1920x1080", (1920,1080))]


def create_settings_menu(screen, settings, settings_update):
    """
    creates and returns an instance of the settings menu
    :param screen:
    :param settings:
    :param settings_update:
    :return:
    """

    def apply_settings():
        """
        applies selected settings to game settings
        :return:
        """
        data = settingsMenu.get_input_data()

        settings.fps = 15 * int( data.get('fps', settings.fps) )

        settings.is_fullscreen = data.get('is_fullscreen', settings.is_fullscreen)

        res = data.get('resolution', None)

        settings.screen_width = res[0][1][0] if not res is None else settings.screen_width
        settings.screen_height = res[0][1][1] if not res is None else settings.screen_height

        settings.music_volume = data.get('music_volume', settings.music_volume)
        settings.sfx_volume = data.get('sfx_volume', settings.sfx_volume)

        settings.save_settings()
        settings_update()
        settingsMenu.reset(1)



    settingsMenu = pm.Menu(title="Settings",
                           width=screen.get_width(),
                           height=screen.get_height(),
                           theme=get_custom_theme(),
                           keyboard_ignore_nonphysical=False)

    settingsMenu.add.range_slider(title="FPS",
                                  default= settings.fps/15,
                                  range_values=(2, 16),
                                  increment=1,
                                  value_format=lambda x: str(15*int(x)),
                                  rangeslider_id="fps",
                                  range_line_height = 5,
                                  range_text_value_tick_thick = 5,
                                  slider_color = (60, 60, 60),
                                  slider_selected_color = (60, 60, 60),
                                  slider_text_value_color = (255, 255, 255),
                                  slider_text_value_bgcolor = (60, 60, 60),
                                  repeat_keys = False)

    settingsMenu.add.range_slider(title="Music_Volume",
                                  default=settings.music_volume,
                                  range_values=(0.0, 1.0),
                                  increment=0.05,
                                  rangeslider_id="music_volume",
                                  range_line_height=5,
                                  range_text_value_tick_thick=5,
                                  slider_color=(60, 60, 60),
                                  slider_selected_color=(60, 60, 60),
                                  slider_text_value_color=(255, 255, 255),
                                  slider_text_value_bgcolor=(60, 60, 60),
                                  repeat_keys=False)

    settingsMenu.add.range_slider(title="SFX_Volume",
                                  default=settings.sfx_volume,
                                  range_values=(0.0, 1.0),
                                  increment=0.05,
                                  rangeslider_id="sfx_volume",
                                  range_line_height=5,
                                  range_text_value_tick_thick=5,
                                  slider_color=(60, 60, 60),
                                  slider_selected_color=(60, 60, 60),
                                  slider_text_value_color=(255, 255, 255),
                                  slider_text_value_bgcolor=(60, 60, 60),
                                  repeat_keys=False)

    settingsMenu.add.toggle_switch(title="Fullscreen",
                                   default=settings.is_fullscreen,
                                   toggleswitch_id="is_fullscreen")

    settingsMenu.add.dropselect(title="Screen size: ", items=screen_sizes,
                                default=screen_sizes.index( (f"{settings.screen_width}x{settings.screen_height}",
                                                            (settings.screen_width, settings.screen_height)) ),
                                dropselect_id="resolution")

    settingsMenu.add.button(title="Keybinds", action=keybind_menu(screen, settings))

    settingsMenu.add.button(title="Save and return", action=apply_settings)

    resize_buttons(settingsMenu)
    return settingsMenu