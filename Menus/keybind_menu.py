import pygame_menu as pm
import pygame
from typing_extensions import override

from Settings.keymap import Keymap
from .helper_functions import resize_buttons
from .helper_functions import get_custom_theme
from .helper_functions import add_filler_label

class RebindMenu(pm.Menu):
    def __init__(self, *args, on_keybind_change=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._listening_action = None
        self._on_keybind_change = on_keybind_change

    def start_listening(self, action: str) -> None:
        self._listening_action = action

    @property
    def is_listening(self) -> bool:
        return self._listening_action is not None

    @override
    def update(self, events):
        if self._listening_action is not None:
            for event in events:
                if event.type == pygame.KEYDOWN and event.mod != 65536:
                    action = self._listening_action
                    self._listening_action = None
                    if self._on_keybind_change is not None:
                        self._on_keybind_change(action, event.key)

                    events = [e for e in events if e is not event]
                    break
        return super().update(events)


def keybind_menu(screen, settings):

    def button_label(action: str) -> str:
        readable = action.replace('_', ' ').title()
        key_name = pygame.key.name(settings.keymap.get_key(action)).upper()
        return f"{readable}: {key_name}"

    def on_action_clicked(action: str) -> None:
        if keybindMenu.is_listening:
            previous_action = keybindMenu._listening_action
            keybindMenu.get_widget(previous_action).set_title(button_label(previous_action))
        keybindMenu.start_listening(action)
        keybindMenu.get_widget(action).set_title(f"{action.replace('_', ' ').title()}: Press a key...")

    def on_keybind_change(action: str, key_code: int) -> None:
        if key_code == pygame.K_ESCAPE:
            keybindMenu.get_widget(action).set_title(button_label(action))
            return

        settings.keymap.set_key(action, key_code)
        keybindMenu.get_widget(action).set_title(button_label(action))
        conflict_checker()

    def conflict_checker():
        for action in Keymap.action_names():
            key = settings.keymap.get_key(action)
            conflict = settings.keymap.find_action_for_key(key, exclude=action)

            widget = keybindMenu.get_widget(action)
            if conflict is not None:
                widget._font_color = (255,0,0)
                widget._font_selected_color = (255,0,0)
            else:
                widget._font_color = (255, 255, 255)
                widget._font_selected_color = (255, 255, 255)

    def save():
        keybindMenu._listening_action = None
        settings.save_settings()
        keybindMenu.reset(1)

    def reset_to_defaults():
        defaults = Keymap()
        for action in Keymap.action_names():
            settings.keymap.set_key(action, defaults.get_key(action))
            keybindMenu.get_widget(action).set_title(button_label(action))
            keybindMenu._listening_action = None

    keybindMenu = RebindMenu(
        title="Keybindings",
        width=screen.get_width(),
        height=screen.get_height(),
        theme=get_custom_theme(),
        on_keybind_change=on_keybind_change,
        keyboard_ignore_nonphysical=False
    )

    for action in Keymap.action_names():
        keybindMenu.add.button(
            button_label(action),
            on_action_clicked,
            action,
            button_id=action,
        )

    keybindMenu.add.button("Reset to Defaults", reset_to_defaults)
    keybindMenu.add.button("Save and return", save)
    add_filler_label(keybindMenu)

    conflict_checker()

    resize_buttons(keybindMenu)
    return keybindMenu