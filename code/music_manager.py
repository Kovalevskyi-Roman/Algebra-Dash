import pathlib
import pygame

from window import Window
from tile import TileManager


class MusicManager:
    music: tuple[str, ...] | None = None
    loaded_music: str = ""
    playing: bool = False
    paused: bool = False
    position: float = 0.0  # in seconds
    music_line_speed: float = 0.0  # pixels per frame

    @classmethod
    def init(cls) -> None:
        music: list[str] = list()

        path: pathlib.Path = pathlib.Path("../resources/music/")
        for obj in path.iterdir():
            if not obj.is_file():
                continue

            if obj.suffix == ".ogg":
                music.append(obj.name)

        cls.music = tuple(music)
        cls.music_line_speed = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")

    @classmethod
    def update(cls) -> None:
        if not pygame.mixer.music.get_busy() and not cls.paused and cls.playing:
            cls.stop()
            cls.music_line_speed = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")

        if cls.playing and not cls.paused and pygame.mixer.music.get_busy():
            cls.position += Window.DELTA
            cls.position = round(cls.position, 5)

    @classmethod
    def load(cls, music_name: str) -> None:
        if music_name not in cls.music:
            raise ValueError(f"Music '{music_name}' not found")

        if cls.loaded_music:
            cls.unload()

        pygame.mixer.music.load(f"../resources/music/{music_name}")
        cls.loaded_music = music_name
        cls.playing = False
        cls.paused = False
        cls.position = 0
        cls.music_line_speed = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")

    @classmethod
    def unload(cls) -> None:
        pygame.mixer.music.unload()
        cls.loaded_music = ""
        cls.playing = False
        cls.paused = False
        cls.position = 0

    @classmethod
    def play(cls, music_name: str = "", loops: int = 0, start: float = 0, fade_ms: int = 0) -> None:
        """Loads and plays music, if music_name is empty plays loaded music"""
        if music_name:
            cls.load(music_name)

        cls.playing = True
        cls.paused = False
        cls.position = start
        pygame.mixer.music.play(loops, cls.position, fade_ms)

    @classmethod
    def set_position(cls, position: float) -> None:
        cls.position = position
        pygame.mixer.music.set_pos(cls.position)

    @classmethod
    def stop(cls) -> None:
        pygame.mixer.music.stop()
        cls.playing = False
        cls.paused = False
        cls.position = 0

    @classmethod
    def fade_out(cls, time_ms: int) -> None:
        pygame.mixer.music.fadeout(time_ms)
        cls.playing = False
        cls.paused = False

    @classmethod
    def pause(cls) -> None:
        pygame.mixer.music.pause()
        cls.paused = True

    @classmethod
    def unpause(cls) -> None:
        pygame.mixer.music.unpause()
        cls.paused = False

    @classmethod
    def rewind(cls, time: float) -> None:
        cls.position -= time
        cls.position = round(cls.position, 5)
        if cls.position < 0 or time <= 0:
            cls.position = 0
            pygame.mixer.music.rewind()
            return

        was_paused: bool = cls.paused
        cls.play(start=cls.position)
        if was_paused:
            cls.pause()

    @classmethod
    def step_music_line(cls, position: float, tiles: list) -> float:
        for tile in tiles:
            if position >= tile.rect.x and hasattr(tile, "speed"):
                cls.music_line_speed = tile.speed

        return position + cls.music_line_speed

    @classmethod
    def get_position_from_time(cls, time: float, tiles: list) -> float:
        music_line_pos: float = 0

        while round(time, 5) > 0:
            time -= Window.DELTA
            music_line_pos = cls.step_music_line(music_line_pos, tiles)

        return music_line_pos

    @classmethod
    def get_time_from_x_pos(cls, x_pos: float, tiles: list) -> float:
        time: float = 0.0
        music_speed: float = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")
        speed_busters = filter(lambda tile: hasattr(tile, "speed"), tiles)
        speed_busters = filter(lambda tile: tile.rect.x <= x_pos, speed_busters)
        speed_busters = tuple(sorted(speed_busters, key=lambda tile: tile.rect.x))

        for i in range(len(speed_busters) - 1):
            speed_buster = speed_busters[i]
            next_speed_buster = speed_busters[i + 1]

            # between X=0 and first speed_buster
            if not i:
                time += speed_buster.rect.x / (music_speed * Window.FPS)
                music_speed = speed_buster.speed

            time += (next_speed_buster.rect.x - speed_buster.rect.x) / (music_speed * Window.FPS)
            music_speed = speed_buster.speed

            # from last speed_buster to the end
            if i + 2 == len(speed_busters):
                time += (x_pos - next_speed_buster.rect.x) / (music_speed * Window.FPS)

        if len(speed_busters) == 1:
            time += speed_busters[0].rect.x / (music_speed * Window.FPS)
            music_speed = speed_busters[0].speed
            time += (x_pos - speed_busters[0].rect.x) / (music_speed * Window.FPS)

        elif not speed_busters:
            time = x_pos / (music_speed * Window.FPS)
            
        if time < 0:
            time = 0

        return round(time, 5)
