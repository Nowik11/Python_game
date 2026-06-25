import pygame_menu as pm
import pygame
from typing_extensions import override

from Settings.keymap import Keymap
from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme
from .helper_functions import add_filler_label

gamepad_no_keybind_flag = 2 ** 16

class RebindMenu(pm.Menu):
    """
    extension of the menu class used for changing keyboard keybinds
    """
    def __init__(self, *args, on_keybind_change=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._listening_action = None
        self._on_keybind_change = on_keybind_change

    def start_listening(self, action: str) -> None:
        """
        starts listening for the new keybind
        :param action:
        :return:
        """
        self._listening_action = action

    @property
    def is_listening(self) -> bool:
        """
        returns whether the menu is listening or not
        :return:
        """
        return self._listening_action is not None

    @override
    def update(self, events):
        """
        overrides the update function to listen to the keyboard events
        :param events:
        :return:
        """
        if self._listening_action is not None:
            for event in events:
                if event.type == pygame.KEYDOWN and event.mod != gamepad_no_keybind_flag:
                    action = self._listening_action
                    self._listening_action = None
                    if self._on_keybind_change is not None:
                        self._on_keybind_change(action, event.key)

                    events = [e for e in events if e is not event]
                    break
        return super().update(events)


def keybind_menu(screen, settings):
    """
    creates and returns an instance of the keybind menu
    :param screen:
    :param settings:
    :return:
    """

    def button_label(action: str) -> str:
        """
        creates a readable button label
        :param action:
        :return:
        """
        readable = action.replace('_', ' ').title()
        key_name = pygame.key.name(settings.keymap.get_key(action)).upper()
        return f"{readable}: {key_name}"

    def on_action_clicked(action: str) -> None:
        """
        executes when a keybind button is pressed
        starts listening for keyboard inputs, for the action assigned to the button
        :param action:
        :return:
        """
        if keybind_menu.is_listening:
            previous_action = keybind_menu._listening_action
            keybind_menu.get_widget(previous_action).set_title(button_label(previous_action))
        keybind_menu.start_listening(action)
        keybind_menu.get_widget(action).set_title(f"{action.replace('_', ' ').title()}: Press a key...")

    def on_keybind_change(action: str, key_code: int) -> None:
        """
        changes the keybind for assigned action unless the new keybind is an Escape (Esc) key
        :param action:
        :param key_code:
        :return:
        """
        if key_code == pygame.K_ESCAPE:
            keybind_menu.get_widget(action).set_title(button_label(action))
            return

        settings.keymap.set_key(action, key_code)
        keybind_menu.get_widget(action).set_title(button_label(action))
        conflict_checker()

    def conflict_checker():
        """
        checks and highlights conflicts in the keybinds
        :return:
        """
        for action in Keymap.action_names():
            key = settings.keymap.get_key(action)
            conflict = settings.keymap.find_action_for_key(key, exclude=action)

            widget = keybind_menu.get_widget(action)
            if conflict is not None:
                widget._font_color = (255,0,0)
                widget._font_selected_color = (255,0,0)
            else:
                widget._font_color = (255, 255, 255)
                widget._font_selected_color = (255, 255, 255)

    def save():
        """
        saves the keybind settings and returns to the previous menu
        :return:
        """
        if keybind_menu.is_listening:
            previous_action = keybind_menu._listening_action
            keybind_menu.get_widget(previous_action).set_title(button_label(previous_action))
        keybind_menu._listening_action = None
        settings.save_settings()
        keybind_menu.reset(1)

    def reset_to_defaults():
        """
        resets the keybind settings to defaults
        :return:
        """
        defaults = Keymap()
        for action in Keymap.action_names():
            settings.keymap.set_key(action, defaults.get_key(action))
            keybind_menu.get_widget(action).set_title(button_label(action))
            keybind_menu._listening_action = None

    keybind_menu = RebindMenu(
        title="Keybindings",
        width=screen.get_width(),
        height=screen.get_height(),
        theme=get_custom_theme(),
        on_keybind_change=on_keybind_change,
        keyboard_ignore_nonphysical=False
    )

    for action in Keymap.action_names():
        keybind_menu.add.button(
            button_label(action),
            on_action_clicked,
            action,
            button_id=action,
        )

    add_filler_label(keybind_menu)
    keybind_menu.add.button("Reset to Defaults", reset_to_defaults)
    keybind_menu.add.button("Save and return", save)

    conflict_checker()

    resize_buttons(keybind_menu)
    return keybind_menu