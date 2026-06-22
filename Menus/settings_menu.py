import pygame_menu as pm

# Standard RGB colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

resolutions = [("800x600", (800,600)),
               ("1024x768", (1024,768)),
               ("1280x720", (1280,720)),
               ("1440x1080", (1440,1080)),
               ("1920x1080", (1920,1080))]


def settings_menu(screen, settings):

    # Helper to apply menu values back to the settings object
    def apply_settings():
        data = settingsMenu.get_input_data()

        settings.fps = 15 * int(data.get('fps', settings.fps))

        settings.is_fullscreen = data.get('is_fullscreen', settings.is_fullscreen)

        res = data.get('resolution', None)

        settings.screen_width = res[0][1][0] if not res is None else settings.screen_width
        settings.screen_height = res[0][1][1] if not res is None else settings.screen_height

        settings.save_settings()



    # Create menu sized to the screen
    settingsMenu = pm.Menu(title="Settings",
                           width=screen.get_width(),
                           height=screen.get_height(),
                           theme=pm.themes.THEME_DARK)

    # FPS: range slider (exposes settings.fps)
    settingsMenu.add.range_slider(title="FPS",
                                  default= settings.fps/15,
                                  range_values=(2, 16),
                                  increment=1,
                                  value_format=lambda x: str(15*int(x)),
                                  rangeslider_id="fps")

    # Fullscreen toggle (exposes settings.is_fullscreen)
    settingsMenu.add.toggle_switch(title="Fullscreen",
                                   default=settings.is_fullscreen,
                                   toggleswitch_id="is_fullscreen")

    settingsMenu.add.dropselect(title="Screen size: ", items=resolutions,
                                default=resolutions.index( (f"{settings.screen_width}x{settings.screen_height}",
                                                            (settings.screen_width, settings.screen_height)) ),
                                dropselect_id="resolution")

    # Apply and Back buttons
    settingsMenu.add.button(title="Apply", action=apply_settings,
                            font_color=WHITE)
    settingsMenu.add.button(title="Back", action=pm.events.BACK,
                            align=pm.locals.ALIGN_CENTER)
    return settingsMenu