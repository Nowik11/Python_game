import pygame_menu as pm
import os

from pygame_menu.locals import POSITION_CENTER
from .helper_functions import get_custom_theme
from paths import user_data_path

def create_save_selector_menu(screen, game_load):
    """
    creates and returns an instance of the save selector class
    :param screen:
    :param game_load:
    :return:
    """

    def delete_slot(id, save_path):
        """
        deletes a save file from a chosen slot
        :param id:
        :param save_path:
        :return:
        """
        save_menu.get_widget(f"{id}_save").set_title("New game")
        os.remove(save_path)

    save_menu = pm.Menu(
        title="Choose save file",
        width=screen.get_width(),
        height=screen.get_height(),
        theme=get_custom_theme(),
        keyboard_ignore_nonphysical=False
    )

    for i in range(4):
        slot_id = i + 1

        save_path = user_data_path(f"Levels/Saved/save{slot_id}.json")
        if os.path.exists(save_path):
            title = f"Save {slot_id}"
        else:
            title = "New game"

        frame = save_menu.add.frame_h(
            height=60,
            width=600,
            frame_id=f"slot_{slot_id}",
            background_color= (40, 40, 40),
        )

        slot_button = save_menu.add.button(
            title=title,
            action=lambda s=save_path: (
                save_menu.reset(1),
                game_load(s)
            ),
            margin = (0,0),
            button_id =f"{slot_id}_save",
        )

        delete_button = save_menu.add.button(
            title="Delete save",
            action=lambda s = save_path, id=slot_id: delete_slot(id, s),
            margin = (0,0),
            button_id = f"{slot_id}_delete",
        )

        frame.pack(slot_button, align=pm.locals.ALIGN_LEFT, vertical_position= POSITION_CENTER)
        frame.pack(delete_button, align=pm.locals.ALIGN_RIGHT, vertical_position= POSITION_CENTER)

    save_menu.add.button("Return", action=pm.events.BACK)

    return save_menu