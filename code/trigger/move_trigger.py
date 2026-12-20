import pygame

from tile import Tile
from .trigger import Trigger
from ui import VBoxLayout, load_ui_file, convert_ui_file_types


class MoveTrigger(Trigger):
    def __init__(self, json_trigger: dict[str, ...]) -> None:
        super().__init__(json_trigger)

        if not self.data.get("by_x", False) or not self.data.get("by_y", False):
            self.data["by_x"] = self.data.get("by_x", 0)
            self.data["by_y"] = self.data.get("by_y", 0)

        self.__move_by: pygame.Vector2 = pygame.Vector2(self.data.get("by_x", 0), self.data.get("by_y", 0)) / self.iterations

    @classmethod
    def load_ui_layout(cls) -> None:
        super().load_ui_layout()
        cls.ui_layout: VBoxLayout
        cls.ui_layout.add_elements(convert_ui_file_types(load_ui_file("../resources/data/ui/move_trigger_ui.json")))

    def update(self, *args, **kwargs) -> None:
        tile: Tile | None = kwargs.get("tile", None)
        if tile is None:
            raise AttributeError("Cannot update move trigger because tile is None")
        
        tile.rect.topleft += self.__move_by
