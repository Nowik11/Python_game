import pygame_menu as pm

BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
WHITE = (255, 255, 255)

#Default menu theme
_customTheme = pm.themes.THEME_DARK.copy()
_customTheme.title_close_button = False
_customTheme.background_color = BLACK
_customTheme.widget_background_color = GRAY
_customTheme.widget_font_color = WHITE
_customTheme.widget_font_size = 25
_customTheme.widget_margin = (0, 20)
_customTheme.widget_selection_effect = pm.widgets.HighlightSelection(3,4,4)

def resize_buttons(menu : pm.Menu):
    """
    changes width of all widgets of a menu to the same size
    :param menu:
    :return:
    """
    widgets = menu.get_widgets()
    max_width = max(widget.get_width() for widget in widgets)
    for widget in widgets:
        widget.set_padding((10, (max_width - widget.get_width()) // 2 + 20 ))

def add_filler_label(menu: pm.Menu):
    """
    creates a filler label with the same background color as the menu
    :param menu:
    :return:
    """
    menu.add.label("",background_color= menu._theme.background_color )

def get_custom_theme():
    """
    returns the custom theme used for all menus
    :return:
    """
    return _customTheme.copy()