import pygame

from trigger import Trigger
from ui import Entry, CheckBox, Select


class TriggerPropertyScreen:
    def __init__(self) -> None:
        self.active: bool = False
        self.__selected_trigger: Trigger | None = None
        self.__entries: list[dict[str, Entry | str]] = list()
        self.__checkboxes: list[dict[str, CheckBox | str]] = list()
        self.__selects: list[dict[str, Select | str]] = list()

    def on_enter(self, selected_trigger: Trigger):
        self.__selected_trigger = selected_trigger
        self.__entries: list[dict[str, Entry | str]] = self.__selected_trigger.ui_layout.get_elements_with_type(Entry.__name__)
        self.__checkboxes: list[dict[str, CheckBox | str]] = self.__selected_trigger.ui_layout.get_elements_with_type(CheckBox.__name__)
        self.__selects: list[dict[str, Select | str]] = self.__selected_trigger.ui_layout.get_elements_with_type(Select.__name__)

        for entry in self.__entries:
            if hasattr(self.__selected_trigger, entry.get("name")):
                entry.get("element").set_text(self.__selected_trigger.__getattribute__(entry.get("name")))
                continue

            entry.get("element").set_text(self.__selected_trigger.data.get(entry.get("name")))

        for checkbox in self.__checkboxes:
            if hasattr(self.__selected_trigger, checkbox.get("name")):
                checkbox.get("element").value = self.__selected_trigger.__getattribute__(checkbox.get("name"))
                continue

            checkbox.get("element").value = self.__selected_trigger.data.get(checkbox.get("name"))

        for select in self.__selects:
            if hasattr(self.__selected_trigger, select.get("name")):
                select.get("element").set_value(self.__selected_trigger.__getattribute__(select.get("name")))
                continue

            select.get("element").set_value(self.__selected_trigger.data.get(select.get("name")))

    def on_escape_pressed(self) -> None:
        self.active = False
        for entry in self.__entries:
            if entry.get("element").active:
                entry.get("element").active = False
                self.active = True

            if hasattr(self.__selected_trigger, entry.get("name")):
                self.__selected_trigger.__setattr__(entry.get("name"), entry.get("element").get_text(False))
                continue

            self.__selected_trigger.data[entry.get("name")] = entry.get("element").get_text(False)

        for checkbox in self.__checkboxes:
            if hasattr(self.__selected_trigger, checkbox.get("name")):
                self.__selected_trigger.__setattr__(checkbox.get("name"), checkbox.get("element").value)
                continue

            self.__selected_trigger.data[checkbox.get("name")] = checkbox.get("element").value

        for select in self.__selects:
            if hasattr(self.__selected_trigger, select.get("name")):
                self.__selected_trigger.__setattr__(select.get("name"), select.get("element").value)
                continue

            self.__selected_trigger.data[select.get("name")] = select.get("element").value

    def update(self) -> None:
        self.__selected_trigger.ui_layout.update()

    def draw(self, surface: pygame.Surface) -> None:
        self.__selected_trigger.ui_layout.draw(surface)
