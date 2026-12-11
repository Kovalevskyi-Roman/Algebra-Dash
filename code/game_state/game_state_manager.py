import pygame

from .game_state import GameState
from .menu_state import MenuState
from .play_state import PlayState
from .settings_state import SettingsState
from .original_levels_state import OriginalLevelsState
from .editor import TileEditorState, CustomLevelsState, DataEditorState
from .icon_editor_state import IconEditorState
from music_manager import MusicManager


class GameStateManager:
    MENU_STATE: type[GameState] = MenuState
    PLAY_STATE: type[GameState] = PlayState
    SETTINGS_STATE: type[GameState] = SettingsState
    ICON_EDITOR_STATE: type[GameState] = IconEditorState
    ORIGINAL_LEVELS_STATE: type[GameState] = OriginalLevelsState
    TILE_EDITOR_STATE: type[GameState] = TileEditorState
    CUSTOM_LEVELS_STATE: type[GameState] = CustomLevelsState
    DATA_EDITOR_STATE: type[GameState] = DataEditorState

    PLAY_MENU_MUSIC_IN: tuple[type[GameState], ...] = (
        MENU_STATE,
        SETTINGS_STATE,
        ICON_EDITOR_STATE,
        ORIGINAL_LEVELS_STATE,
        CUSTOM_LEVELS_STATE
    )

    def __init__(self) -> None:
        self.game_states: dict[type[GameState], GameState] = {
            self.MENU_STATE: MenuState(self),
            self.PLAY_STATE: PlayState(self),
            self.SETTINGS_STATE: SettingsState(self),
            self.ICON_EDITOR_STATE: IconEditorState(self),
            self.ORIGINAL_LEVELS_STATE: OriginalLevelsState(self),
            self.TILE_EDITOR_STATE: TileEditorState(self),
            self.CUSTOM_LEVELS_STATE: CustomLevelsState(self),
            self.DATA_EDITOR_STATE: DataEditorState(self)
        }

        self.current_state_type: type[GameState] = self.MENU_STATE
        self.previous_state_type: type[GameState] = self.MENU_STATE
        self.__current_state: GameState | None = None

        self.change_state(self.MENU_STATE)

    def change_state(self, new_state: type[GameState]) -> None:
        if self.__current_state is not None:
            self.__current_state.on_state_exit()

        self.previous_state_type = self.current_state_type
        self.current_state_type = new_state

        self.__current_state = self.game_states.get(self.current_state_type, None)
        if self.__current_state is not None:
            # stops menu music
            if not type(self.__current_state) in self.PLAY_MENU_MUSIC_IN and MusicManager.loaded_music == "menu_music.ogg":
                pygame.mixer.music.set_volume(round(self.game_states.get(self.SETTINGS_STATE).music_volume_slider.value) / 100)
                MusicManager.stop()
                MusicManager.unload()

            self.__current_state.on_state_enter()

    def change_state_to_previous(self) -> None:
        self.change_state(self.previous_state_type)

    def update(self) -> None:
        # plays menu music
        if type(self.__current_state) in self.PLAY_MENU_MUSIC_IN and not MusicManager.playing:
            if MusicManager.loaded_music == "menu_music.ogg" or not MusicManager.loaded_music:
                pygame.mixer.music.set_volume(round(self.game_states.get(self.SETTINGS_STATE).menu_music_volume_slider.value) / 100)
                MusicManager.play("menu_music.ogg", fade_ms=3000)

        self.__current_state.update()

    def draw(self, surface: pygame.Surface) -> None:
        self.__current_state.draw(surface)
