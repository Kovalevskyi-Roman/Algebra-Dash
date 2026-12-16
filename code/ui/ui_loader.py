import json

from typing import Any
from ui.layout.layout import Layout
from ui.layout.v_box_layout import VBoxLayout
from ui.layout.h_box_layout import HBoxLayout
from ui.ui_element import UIElement
from ui.button import Button
from ui.check_box import CheckBox
from ui.entry import Entry
from ui.slider import Slider
from ui.progress_bar import ProgressBar
from window import Window

# UI loading process:
#   1: Reads file
#   2: Replaces window width and height with actual integer values
#   3: Converts file to a dictionary
#   4: Goes through all elements and changes their type from string object to class object
#   5: Initializes parent node and passes its data as arguments
#   _: Next steps depends on parent node

def convert_ui_element_type(type_name: str) -> type[UIElement] | str:
    match type_name:
        case UIElement.__name__:
            return UIElement

        case Button.__name__:
            return Button

        case CheckBox.__name__:
            return CheckBox

        case Entry.__name__:
            return Entry

        case Slider.__name__:
            return Slider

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

def get_ui(path: str) -> UIElement | Any:
    content: dict[str, ...] = dict()
    with open(path) as file:
        raw_content = file.read()
        raw_content = raw_content.replace("window.width", str(Window.SIZE[0]))
        raw_content = raw_content.replace("window.height", str(Window.SIZE[1]))

        content = json.loads(raw_content)

    converted_content: dict[str, ...] = convert_types(content)

    return converted_content.get("type")(**converted_content.get("data"))

def convert_types(json_layout: dict[str, ...]) -> dict[str, ...]:
    """
    Replaces all elements type, from string object to actual class object

    Example:
    {"name": "button", "type": "Button", "data": {...}} =>
    {"name": "button", "type": class<Button>, "data": {...}}
    """
    json_layout["type"] = convert_ui_element_type(json_layout.get("type"))
    if json_layout.get("data", {}).get("elements", []):
        for element in json_layout.get("data", {}).get("elements", []):
            convert_types(element)

    return json_layout
