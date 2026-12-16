import pygame

from .layout import Layout
from ui.config import UIConfig
from ui.check_box import CheckBox
from ui.ui_element import UIElement
from ui.entry import Entry


class VBoxLayout(Layout):
    def __init__(self, rect: pygame.Rect | pygame.typing.SequenceLike[int], padding: int = 0,
                 centered: bool = False, elements: list = None, *args, **kwargs):
        super().__init__(rect, padding, centered, elements, *args, **kwargs)

    def add_element(self, name: str, element_type: type(UIElement), element_data: dict[str, ...]) -> None:
        elements_height = sum([e.get("element").rect.height for e in self.elements]) + self.padding * len(self.elements)

        if element_type is CheckBox:
            element_data["rect"] = pygame.Rect(element_data.get("rect", ((0, 0), CheckBox.SIZE)))

        if isinstance(element_data.get("rect"), list):
            element_data["rect"] = pygame.Rect([int(eval(str(val))) for val in element_data.get("rect")])

        element_x = self.rect.x + element_data.get("rect").x
        if self.centered:
            element_x = self.rect.centerx - element_data.get("rect").centerx

        element_rect = pygame.Rect(
            element_x,
            self.rect.y + element_data.get("rect").y + elements_height,
            element_data.get("rect").width,
            element_data.get("rect").height
        )

        font = element_data.get("font", None)
        if font is not None:
            font = UIConfig.fonts.get(font, None)

        element = element_type(
            rect=element_rect,
            texture=element_data.get("texture", None),
            font=font,
            text=element_data.get("text", ""),
            max_text_length=element_data.get("max_text_length", 99),
            antialias=element_data.get("antialias", True),
            f_color=element_data.get("f_color", "#ffffff"),
            bg_color=element_data.get("bg_color", None),
            min_value=element_data.get("min_value", 0),
            max_value=element_data.get("max_value", 0),
            progress_color=element_data.get("progress_color", "#ff0000"),
            border_radius=element_data.get("border_radius", -1),
            type_=element_data.get("type", Entry.TEXT),
            centered=element_data.get("centered", False),
            elements=element_data.get("elements", None),
            padding=element_data.get("padding", 0)
        )

        self.elements.append({"name": name, "element": element})
