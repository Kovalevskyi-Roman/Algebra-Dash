import pygame

from .layout import Layout
from ui.ui_element import UIElement
from ui.entry import Entry


class VBoxLayout(Layout):
    def __init__(self, rect: pygame.Rect | pygame.typing.SequenceLike[int], padding: int = 0,
                 centered: bool = False, elements: list = None, *args, **kwargs):
        super().__init__(rect, padding, centered, elements, *args, **kwargs)

    def add_element(self, name: str, element_type: type(UIElement), element_data: dict[str, ...]) -> None:
        super().add_element(name, element_type, element_data)
        elements_height = 0
        if self.elements:
            elements_height = self.elements[-1].get("element").rect.bottom + self.padding

        element_x = self.rect.x + element_data.get("rect").x
        if self.centered:
            element_x = self.rect.centerx - element_data.get("rect").centerx

        element_rect = pygame.Rect(
            element_x,
            self.rect.y + element_data.get("rect").y + elements_height,
            element_data.get("rect").width,
            element_data.get("rect").height
        )

        element = element_type(
            rect=element_rect,
            texture=element_data.get("texture", None),
            font=element_data.get("font", None),
            text=element_data.get("text", ""),
            max_text_length=element_data.get("max_text_length", 99),
            antialias=element_data.get("antialias", True),
            f_color=element_data.get("f_color", "#ffffff"),
            bg_color=element_data.get("bg_color", None),
            min_value=element_data.get("min_value", 0),
            max_value=element_data.get("max_value", 0),
            progress_color=element_data.get("progress_color", "#ff0000"),
            border_radius=element_data.get("border_radius", -1),
            entry_type=element_data.get("entry_type", Entry.TEXT),
            centered=element_data.get("centered", False),
            elements=element_data.get("elements", None),
            padding=element_data.get("padding", 0),
            values=element_data.get("values", []),
            default=element_data.get("default", 0)
        )

        self.elements.append({"name": name, "element": element})
