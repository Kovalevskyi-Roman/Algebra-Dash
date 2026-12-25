import json

from typing import Any

from ui.layout.layout import Layout
from ui.layout.v_box_layout import VBoxLayout
from ui.layout.h_box_layout import HBoxLayout
from ui.ui_element import UIElement
from ui.label import Label
from ui.button import Button
from ui.check_box import CheckBox
from ui.entry import Entry
from ui.slider import Slider
from ui.select import Select
from ui.progress_bar import ProgressBar
from window import Window
from sfx_manager import SFXManager
from game_state.icon_editor_state import IconEditorState

# UI loading process:
#   1: Reads file
#   2: Replaces window width and height with actual integer values
#   3: Converts file to a dictionary
#   4: Goes through all elements and changes their type from string object to class object
#   5: Initializes parent node and passes its data as arguments
#   _: Next steps depends on parent node

def get_element_type_from_str(type_name: str) -> type[UIElement] | str:
    match type_name:
        case UIElement.__name__:
            return UIElement

        case Label.__name__:
            return Label

        case Button.__name__:
            return Button

        case CheckBox.__name__:
            return CheckBox

        case Entry.__name__:
            return Entry

        case Slider.__name__:
            return Slider

        case Select.__name__:
            return Select

        case ProgressBar.__name__:
            return ProgressBar

        case Layout.__name__:
            return Layout

        case VBoxLayout.__name__:
            return VBoxLayout

        case HBoxLayout.__name__:
            return HBoxLayout

        case _:
            return type_name

def load_ui_file(path: str) -> dict[str, Any] | list[dict[str, Any]]:
    with open(path) as file:
        raw_content = file.read()
        raw_content = raw_content.replace("window.width", str(Window.SIZE[0]))
        raw_content = raw_content.replace("window.height", str(Window.SIZE[1]))
        raw_content = raw_content.replace("sound_effects", str(list(SFXManager.sounds.keys())))
        raw_content = raw_content.replace("game_modes", str(list(IconEditorState.icons.keys())))

        return json.loads(raw_content)

def convert_element_type(parent_element: dict[str, Any]) -> dict[str, Any]:
    parent_element["type"] = get_element_type_from_str(parent_element["type"])
    if parent_element.get("data", {}).get("elements", []):
        for child_element in parent_element.get("data", {}).get("elements"):
            convert_element_type(child_element)

    return parent_element

def convert_ui_file_types(ui_file_content: dict[str, Any] | list[dict[str, Any]]) -> dict[str, Any] | list[dict[str, Any]]:
    """
    Replaces all elements type, from string object to actual class object

    Example:
    {"name": "button", "type": "Button", "data": {...}} =>
    {"name": "button", "type": class<Button>, "data": {...}}
    """
    if isinstance(ui_file_content, dict):
        return convert_element_type(ui_file_content)

    for element in ui_file_content:
        element = convert_element_type(element)

    return ui_file_content

def get_ui(path: str) -> UIElement | Any:
    content: dict[str, Any] = load_ui_file(path)
    converted_content: dict[str, Any] = convert_ui_file_types(content)
    parent_element: type[UIElement] = converted_content.get("type")

    return parent_element(**converted_content.get("data"))
