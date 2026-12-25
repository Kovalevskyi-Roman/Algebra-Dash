import pygame

from .trigger import Trigger
from tile.tile import Tile
from ui import VBoxLayout, load_ui_file, convert_ui_file_types


class StartPosTrigger(Trigger):
    def __init__(self, json_trigger: dict[str, ...]) -> None:
        super().__init__(json_trigger)
        self.texture_offset = pygame.Vector2(Tile.SIZE, Tile.SIZE) * 0.5

        self.data["speed"] = self.data.get("speed", 2)
        self.data["game_mode"] = self.data.get("game_mode", "cube")
        self.data["flip_gravity"] = self.data.get("flip_gravity", False)

    @classmethod
    def load_ui_layout(cls) -> None:
        super().load_ui_layout()
        cls.ui_layout: VBoxLayout
        cls.ui_layout.add_elements(convert_ui_file_types(load_ui_file("../resources/data/ui/start_pos_trigger_ui.json")))
