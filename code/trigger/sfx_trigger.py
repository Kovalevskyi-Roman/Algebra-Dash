import pygame

from .trigger import Trigger
from window import Window
from sfx_manager import SFXManager
from ui import VBoxLayout, convert_ui_file_types, load_ui_file


class SFXTrigger(Trigger):
    def __init__(self, json_trigger: dict[str, ...]) -> None:
        super().__init__(json_trigger)
        self.data["sound"] = self.data.get("sound", "")
        self.data["volume"] = self.data.get("volume", 1)
        self.data["loops"] = self.data.get("loops", 0)
        self.__sound: pygame.mixer.Sound | None = None

    @classmethod
    def load_ui_layout(cls) -> None:
        super().load_ui_layout()
        cls.ui_layout: VBoxLayout
        cls.ui_layout.add_elements(convert_ui_file_types(load_ui_file("../resources/data/ui/sfx_trigger_ui.json")))

    def update(self, *args, **kwargs) -> None:
        if self.remaining_time + round(Window.DELTA, 3) >= self.work_time:
            self.__sound = SFXManager.play(
                self.data.get("sound"), loops=self.data.get("loops"),
                max_time=int(self.work_time * 1000), volume=self.data.get("volume")
            )

        elif self.remaining_time <= 0:
            self.__sound.stop()

        if self.work_time - self.__sound.get_length() > self.remaining_time:
            self.remaining_time = 0
