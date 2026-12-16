import json
import pygame

from .game_state import GameState
from sfx_manager import SFXManager
from ui import get_ui, VBoxLayout, CheckBox, Slider


class SettingsState(GameState):
    GRAVITY: float = 0.7

    def __init__(self, game_state_manager, *args, **kwargs) -> None:
        super().__init__(game_state_manager, *args, **kwargs)
        self.player_first_color: str = ""
        self.player_second_color: str = ""
        self.player_icons: dict[str, int] = dict()

        self.ui_elements: VBoxLayout = get_ui("../resources/data/ui/settings_ui.json")
        self.show_hitboxes: CheckBox = self.ui_elements.get_element_by_name("show_hitboxes")
        self.show_triggers: CheckBox = self.ui_elements.get_element_by_name("show_triggers")
        self.pause_after_death: CheckBox = self.ui_elements.get_element_by_name("pause_after_death")
        self.is_player_immortal: CheckBox = self.ui_elements.get_element_by_name("is_player_immortal")
        self.platformer_mode: CheckBox = self.ui_elements.get_element_by_name("platformer_mode")
        self.music_volume: Slider = self.ui_elements.get_element_by_name("music_volume")
        self.menu_music_volume: Slider = self.ui_elements.get_element_by_name("menu_music_volume")
        self.sfx_volume: Slider = self.ui_elements.get_element_by_name("sfx_volume")

        self.__load_settings()

        pygame.mixer.music.set_volume(round(self.menu_music_volume.value) / 100)
        SFXManager.set_volume(round(self.sfx_volume.value) / 100)

    def on_state_exit(self, *args, **kwargs) -> None:
        pygame.mixer.music.set_volume(round(self.menu_music_volume.value) / 100)
        SFXManager.set_volume(round(self.sfx_volume.value) / 100)
        self.save_settings()

    def __load_settings(self) -> None:
        with open("../resources/data/settings.json", "r") as file:
            content: dict[str, bool | dict[str, int] | int] = json.load(file)

            self.show_hitboxes.value = content.get("show_hitboxes", False)
            self.show_triggers.value = content.get("show_triggers")
            self.pause_after_death.value = content.get("pause_after_death", False)
            self.is_player_immortal.value = content.get("is_player_immortal", False)
            self.platformer_mode.value = content.get("platformer_mode", False)

            self.player_first_color = content.get("player_first_color", "#ffdd00")
            self.player_second_color = content.get("player_second_color", "#0000ff")
            self.player_icons = content.get("player_icons", dict())
            self.music_volume.set_value(content.get("music_volume", 50))
            self.menu_music_volume.set_value(content.get("menu_music_volume", 50))
            self.sfx_volume.set_value(content.get("sfx_volume", 50))

    def save_settings(self) -> None:
        with open("../resources/data/settings.json", "w") as file:
            content: dict[str, bool | dict[str, int] | int] = {
                "show_hitboxes": self.show_hitboxes.value,
                "show_triggers": self.show_triggers.value,
                "pause_after_death": self.pause_after_death.value,
                "is_player_immortal": self.is_player_immortal.value,
                "platformer_mode": self.platformer_mode.value,

                "player_first_color": self.player_first_color,
                "player_second_color": self.player_second_color,
                "player_icons": self.player_icons,
                "music_volume": round(self.music_volume.value),
                "menu_music_volume": round(self.menu_music_volume.value),
                "sfx_volume": round(self.sfx_volume.value)
            }
            json.dump(content, file, indent=4)

    def update(self, *args, **kwargs) -> None:
        if pygame.key.get_just_pressed()[pygame.K_ESCAPE]:
            self._game_state_manager.change_state_to_previous()
            return

        self.ui_elements.update()

    def draw(self, surface: pygame.Surface, *args, **kwargs) -> None:
        self.ui_elements.draw(surface)
