from .keybind_menu import keybind_menu
from .helper_functions import resize_buttons
from .helper_functions import get_default_menu

screen_sizes = [("800x600", (800,600)),
               ("1024x768", (1024,768)),
               ("1280x720", (1280,720)),
               ("1440x1080", (1440,1080)),
               ("1920x1080", (1920,1080)),
                ]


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
        saves and updates settings and returns to previous menu
        :return:
        """

        settings.save_settings()
        settings_update()
        settings_menu.reset(1)

    def update_fps(value):
        settings.fps = 15*int(value)

    def update_music_volume(value):
        settings.music_volume = value

    def update_sfx_volume(value):
        settings.sfx_volume = value

    def update_is_fullscreen(value):
        settings.is_fullscreen = value

    def update_screen_size(_ , value2):
        settings.screen_width = value2[0]
        settings.screen_height = value2[1]


    settings_menu = get_default_menu("Settings", screen)

    settings_menu.add.range_slider(
        title="FPS",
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
        repeat_keys = False,
        onchange=update_fps
    )

    settings_menu.add.range_slider(
        title="Music_Volume",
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
        repeat_keys=False,
        onchange=update_music_volume
    )

    settings_menu.add.range_slider(
        title="SFX_Volume",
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
        repeat_keys=False,
        onchange=update_sfx_volume
    )

    settings_menu.add.toggle_switch(
        title="Fullscreen",
        default=settings.is_fullscreen,
        toggleswitch_id="is_fullscreen",
        onchange=update_is_fullscreen
    )

    settings_menu.add.dropselect(
        title="Screen size: ",
        items=screen_sizes,
        default=screen_sizes.index(
            (
                f"{settings.screen_width}x{settings.screen_height}",
                (settings.screen_width, settings.screen_height)
            )
        ),
        dropselect_id="resolution",
        onchange=update_screen_size
    )

    settings_menu.add.button(title="Keybinds", action=keybind_menu(screen, settings))

    settings_menu.add.button(title="Save and return", action=apply_settings)

    resize_buttons(settings_menu)
    return settings_menu