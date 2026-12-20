import pygame

from window import Window
from ui import Layout, get_ui


class Trigger:
    ui_layout: Layout | None = None

    def __init__(self, json_trigger: dict[str, ...]) -> None:
        self.id: str = ""
        self.position: pygame.Vector2 | None = None
        self.group_id: int = -1
        self.work_time: float = 0
        self.data: dict[str, ...] | None = None
        self.iterations: int = 0
        self.texture_offset: pygame.Vector2 = pygame.Vector2(0, 0)

        self.from_json(json_trigger)

        self.remaining_time: float = self.work_time

    @classmethod
    def load_ui_layout(cls) -> None:
        cls.ui_layout = get_ui("../resources/data/ui/trigger_ui.json")

    def from_json(self, json_trigger: dict[str, ...]) -> None:
        self.id = json_trigger.get("id", self.id)
        self.position = pygame.Vector2(json_trigger.get("xy", self.position))
        self.group_id = json_trigger.get("gId", self.group_id)
        self.work_time = json_trigger.get("wT", self.work_time)
        self.data = json_trigger.get("data", {})
        self.iterations = round(self.work_time / Window.DELTA)
        if self.iterations <= 0:
            self.iterations = 1

    def to_json(self) -> dict[str, ...]:
        return {
            "id": self.id,
            "xy": [self.position.x, self.position.y],
            "gId": self.group_id,
            "wT": self.work_time,
            "data": self.data,
        }

    def update(self, *args, **kwargs) -> None:
        ...

    def reset(self) -> None:
        self.remaining_time = self.work_time
        self.iterations = round(self.work_time / Window.DELTA)
        if self.iterations <= 0:
            self.iterations = 1
