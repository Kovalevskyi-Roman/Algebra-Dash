import pygame

from typing import Any
from ui.ui_element import UIElement


class Layout(UIElement):
    """
    Stores elements in this format:

    list[
        {"name": "button", "element": Button object at 0xN"},
        {"name": "layout", "element": Layout object at 0xN"},
        ...,
    ]

    "name" - is used as variable name\n
    "element" - hold a value of actual element
    """
    def __init__(self, rect: pygame.Rect | pygame.typing.SequenceLike[int], padding: int = 0,
                 centered: bool = False, elements: list = None, *args, **kwargs):
        super().__init__(rect, *args, **kwargs)
        self.padding = padding
        self.centered = centered

        self.elements: list[dict[str, UIElement | str]] = list()

        if elements:
            self.add_elements(elements)

    def add_element(self, name: str, element_type: type(UIElement), element_data: dict[str, ...]) -> None:
        ...

    def add_elements(self, elements: list[dict[str, str | type[UIElement] | dict[str, ...]]]) -> None:
        for element in elements:
            self.add_element(element.get("name"), element.get("type"), element.get("data"))

    def get_element_by_name(self, name: str, elements: list = None) -> UIElement | Any:
        if elements is None:
            elements = self.elements

        for element in elements:
            if element.get("name") == name:
                return element.get("element")

            if isinstance(element.get("element", None), Layout):
                result = self.get_element_by_name(name, element.get("element").elements)
                if result:
                    return result

        if elements is None:
            raise NameError(f"Element with name '{name}' does not exist")

        return None

    def update(self, *args, **kwargs) -> None:
        for element in self.elements:
            element.get("element").update(*args, **kwargs)

    def draw(self, surface: pygame.Surface) -> None:
        for element in self.elements:
            element.get("element").draw(surface)
