import pygame

from typing import Any
from .trigger import Trigger
from window import Window
from tile import Tile
from ui import VBoxLayout, load_ui_file, convert_ui_file_types, UIConfig


class ColorTrigger(Trigger):
    def __init__(self, json_trigger: dict[str, ...]) -> None:
        super().__init__(json_trigger)

        if not self.data.get("color", False):
            self.data["color"] = "#000000"

        self.__color = pygame.Color(UIConfig.fix_hex_color(self.data.get("color")))

    @classmethod
    def load_ui_layout(cls) -> None:
        super().load_ui_layout()
        cls.ui_layout: VBoxLayout
        cls.ui_layout.add_elements(convert_ui_file_types(load_ui_file("../resources/data/ui/color_trigger_ui.json")))

    def update(self, *args, **kwargs) -> None:
        level: Any = kwargs.get("level", None)
        if level is None:
            raise AttributeError("Cannot update color trigger because level is None")

        if self.group_id == -2:
            level.bg_color = pygame.Color(level.bg_color).lerp(self.__color, 1 / self.iterations).hex

        elif self.group_id == -1:
            level.ground_color = pygame.Color(level.ground_color).lerp(self.__color, 1 / self.iterations).hex

        else:
            tile: Tile | None = kwargs.get("tile", None)
            if tile is None:
                return

            tile.color = pygame.Color(tile.color).lerp(self.__color, 1 / self.iterations).hex

        self.iterations: int = round(self.remaining_time / Window.DELTA)
        if self.iterations <= 0:
            self.iterations = 1
