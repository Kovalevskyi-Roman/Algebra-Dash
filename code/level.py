import json
import pathlib
import shutil
import random
import pygame

from music_manager import MusicManager
from trigger import Trigger, TriggerManager, StartPosTrigger
from collider import Collider
from player import Player
from tile import Tile, TileManager
from window import Window


class Level:
    levels: dict[str, dict[str, ...]] = {}  # all existing levels
    """
    Level file structure:

    level folder (random value):
        tiles.json
        level_data.json:
            level name                (string)
            level music name          (string)
            level music start pos     (float)
            is level original         (boolean)
            max progress              (int)
            death count               (int)
            editor scroll             (tuple[int, int])
            bg color                  (string)
    """

    def __init__(self) -> None:
        self.path: str = ""
        self.name: str = ""
        self.music_name: str = ""
        self.music_start_pos: float = 0
        self.__MUSIC_START_POS: float = 0
        self.max_progress: float = 0
        self.death_count: int = 0
        self.bg_color: str = ""
        self.ground_color: str = ""
        self.__original_bg_color: str = ""
        self.__original_ground_color: str = ""

        self.tiles: list[Tile] = list()
        self.__static_tiles: tuple[Tile, ...] = tuple()
        self.ground_tile: Tile | None = None
        self.ceil_tile: Tile | None = None
        self.__start_pos: pygame.Vector2 = pygame.Vector2(-Tile.SIZE, 0)
        self.__finish_x_pos: float = 0
        self.current_progress: float = 0

        self.triggers: list[Trigger] = list()
        self.__working_triggers: list[Trigger] = list()

        self.collider: Collider | None = None
        self.__player: Player | None = None

    @classmethod
    def load_levels(cls) -> None:
        """
        Loads level_data for every level that's in '../resources/data/level/' folder.
        return => {
            "level_path_1": {level_data.json},
            ...
            "level_path_N": {level_data.json},
        }
        """
        cls.levels.clear()
        path: pathlib.Path = pathlib.Path("../resources/data/levels/")
        obj: pathlib.Path | None = None
        try:
            for obj in path.iterdir():
                if not obj.is_dir():
                    continue

                with open(f"{str(obj)}/level_data.json", "r") as file:
                    cls.levels.setdefault(str(obj), json.load(file))  # path, data

        except FileNotFoundError:
            print(f"Level with path: '{str(obj)}' has no level_data file.")

        except json.decoder.JSONDecodeError:
            raise json.JSONDecodeError(f"Failed to read level_data from '{str(obj)}\\level_data.json'.", "", 0)

    @classmethod
    def __decompress_tiles(cls, compressed_tiles: list[dict[str, int | dict[str, ...]]]) -> list[Tile]:
        tiles: list[Tile] = list()
        for compressed_tile_row in compressed_tiles:
            tile_row: list[Tile] = list()
            for i in range(compressed_tile_row.get("c", compressed_tile_row.get("count", 1))):
                json_tile = compressed_tile_row.get("t", compressed_tile_row.get("tile"))
                tile_row.append(TileManager.from_json(json_tile))
                json_tile.get("xy", json_tile.get("position"))[0] += Tile.SIZE

            tiles.extend(tile_row)

        return tiles

    @classmethod
    def get_objects(cls, path: pathlib.Path | str) -> dict[str, list]:
        try:
            with open(path + "/objects.json", "r") as file:
                return json.load(file)

        except FileNotFoundError:
            return dict()

    @classmethod
    def get_tiles(cls, path: pathlib.Path | str) -> list[Tile]:
        return cls.__decompress_tiles(cls.get_objects(path).get("tiles", list()))

    @classmethod
    def get_triggers(cls, path: pathlib.Path | str) -> list[Trigger]:
        triggers: list[Trigger] = list()
        for json_trigger in cls.get_objects(path).get("triggers", []):
            triggers.append(TriggerManager.create_trigger(json_trigger))

        return triggers

    def __load_level_data_file(self) -> None:
        try:
            with open(self.path + "/level_data.json", "r") as level_data_file:
                content: dict[str, ...] = json.load(level_data_file)
                self.name = content.get("name")
                self.music_name = content.get("music_name", "")
                self.__MUSIC_START_POS = content.get("music_start_pos", 0)
                self.max_progress = content.get("max_progress", 0)
                self.death_count = content.get("death_count", 0)
                self.__original_bg_color = content.get("bg_color", "#0000ff")
                self.__original_ground_color = content.get("ground_color", "#000000")
                self.bg_color = self.__original_bg_color
                self.ground_color = self.__original_ground_color

        except FileNotFoundError:
            print(f"Could not find file '{self.path}/level_data.json'.")

    def load(self, path: str, player: Player) -> None:
        self.path = path

        self.tiles.clear()
        self.triggers.clear()
        self.__working_triggers.clear()

        self.__load_level_data_file()

        self.__static_tiles = tuple(self.get_tiles(self.path))
        self.tiles = [TileManager.clone_tile(tile) for tile in self.__static_tiles]

        self.ground_tile = TileManager.create_tile(Tile.FOLLOW_TILE, [-Tile.SIZE, Tile.SIZE])
        self.ceil_tile = TileManager.create_tile(Tile.FOLLOW_TILE, [-Tile.SIZE, -Tile.SIZE * 64])
        self.tiles.append(self.ground_tile)
        self.tiles.append(self.ceil_tile)

        self.triggers = self.get_triggers(self.path)
        start_pos_trigger: StartPosTrigger = self.get_start_pos(self.triggers)
        self.__finish_x_pos = self.get_finish_pos(self.tiles).x

        self.__player = player
        self.__player.rect.topleft = self.__start_pos
        self.collider = Collider(self.__player, self)
        self.update_passed_triggers()

        if start_pos_trigger is not None:
            self.__player.rect.topleft = start_pos_trigger.position
            self.__player.gravity_multiplier = -1 if start_pos_trigger.data.get("flip_gravity", False) else 1
            self.__player.current_game_mode = Player.get_game_mode_type(start_pos_trigger.data.get("game_mode"))
            self.__player.move_speed = TileManager.TILE_DATA.get(
                f"x{start_pos_trigger.data.get("speed")}_speed_buster"
            ).get("properties").get("speed")

        self.music_start_pos = MusicManager.get_time_from_x_pos(self.__start_pos.x, self.tiles) + self.__MUSIC_START_POS
        MusicManager.load(self.music_name)

    @classmethod
    def get_finish_pos(cls, tiles: list[Tile]) -> pygame.Vector2:
        extra_tiles: float = 12
        if not tiles:
            return pygame.Vector2(Tile.SIZE * extra_tiles, 0)

        return pygame.Vector2(max(tiles, key=lambda tile: tile.rect.x).rect.topleft) + (Tile.SIZE * extra_tiles, 0)

    @classmethod
    def get_start_pos(cls, triggers: list[Trigger]) -> StartPosTrigger | None:
        start_pos_triggers = list(filter(lambda trigger: isinstance(trigger, StartPosTrigger), triggers))
        if not start_pos_triggers:
            return None

        return max(start_pos_triggers, key=lambda trigger: trigger.position.x)

    @classmethod
    def get_sorted_tiles(cls, tiles: list[Tile]) -> list[Tile]:
        # group tiles by Y coordinate
        tile_groups: dict[float, list[Tile]] = dict()
        for tile in tiles:
            if tile_groups.get(tile.rect.y, None) is None:
                tile_groups.setdefault(tile.rect.y, list())
            tile_groups.get(tile.rect.y).append(tile)

        # sorts tiles by X coordinate
        sorted_tiles: list[Tile] = list()
        for tile_group in tile_groups.values():
            sorted_tiles.extend(sorted(tile_group, key=lambda t: t.rect.x))

        return sorted_tiles

    @classmethod
    def __compress_tiles(cls, sorted_tiles: list[Tile]) -> list[dict[str, int | dict[str, ...]]]:
        if not sorted_tiles:
            return list()

        if len(sorted_tiles) == 1:
            return [{"t": TileManager.to_json(sorted_tiles[0])}]

        compressed_tiles: list[dict[str, int | dict[str, ...]]] = list()
        count = 1  # how many tiles in a row
        first_tile: Tile | None = None  # first tile in a row
        last_tile: Tile | None = None  # last tile in level
        for i in range(len(sorted_tiles) - 1):
            tile = sorted_tiles[i]
            next_tile = sorted_tiles[i + 1]

            if i + 1 == len(sorted_tiles) - 1:
                last_tile = next_tile

            # if tile in a row has next identical neighbor
            if tile.rect.y == next_tile.rect.y and tile.rect.right == next_tile.rect.x and tile.is_equal_to(next_tile):
                count += 1
                if first_tile is None:
                    first_tile = tile
                continue

            # if tile has no identical neighbors
            if first_tile is None:
                json_tile = {"t": TileManager.to_json(tile)}
                if count > 1:
                    json_tile.setdefault("c", count)
                compressed_tiles.append(json_tile)
                continue

            # if tile last in a row of identical neighbors
            json_tile = {"t": TileManager.to_json(first_tile)}
            if count > 1:
                json_tile.setdefault("c", count)
            compressed_tiles.append(json_tile)
            count = 1
            first_tile = None

        # if level ends with tiles in a row
        if first_tile is not None:
            json_tile = {"t": TileManager.to_json(first_tile)}
            if count > 1:
                json_tile.setdefault("c", count)
            compressed_tiles.append(json_tile)
        else:
            compressed_tiles.append({"t": TileManager.to_json(last_tile)})

        return compressed_tiles

    @classmethod
    def save_objects(cls, path: str, tiles: list[Tile], triggers: list[Trigger]) -> None:
        sorted_tiles = cls.get_sorted_tiles(tiles)
        compressed_tiles = cls.__compress_tiles(sorted_tiles)

        json_triggers = [trigger.to_json() for trigger in triggers]

        data = {
            "tiles": compressed_tiles,
            "triggers": json_triggers
        }

        with open(f"{path}/objects.json", "w") as file:
            json.dump(data, file)

    @classmethod
    def save_data(
            cls, path: str, level_name: str = None, is_original: bool = None, max_progress: float = None,
            death_count: int = None, editor_scroll: pygame.Vector2 = None, music_name: str = None,
            music_start_pos: float = None, bg_color: str = None, ground_color: str = None
    ) -> None:

        level: tuple = tuple(filter(lambda lvl: lvl[0] == path, cls.levels.items()))
        if not level:
            raise ValueError(f"Level with path '{path}' does not exist.")
        level_data: dict[str, ...] = level[0][1]

        if level_name:
            level_data["level_name"] = level_name

        if is_original:
            level_data["is_original"] = is_original

        if max_progress:
            level_data["max_progress"] = max_progress

        if death_count:
            level_data["death_count"] = death_count

        if editor_scroll:
            level_data["editor_scroll"] = (editor_scroll.x, editor_scroll.y)

        if music_name:
            level_data["music_name"] = music_name

        if music_start_pos:
            level_data["music_start_pos"] = music_start_pos

        if bg_color:
            level_data["bg_color"] = bg_color

        if ground_color:
            level_data["ground_color"] = ground_color

        with open(path + "/level_data.json", "w") as level_data_file:
            json.dump(level_data, level_data_file, indent=4)

    @classmethod
    def create(cls) -> tuple[str, dict[str, str | bool | int]]:
        characters = "qwertyuiopasdfghjkllzxcvbnm1234567890="

        folder_name = "".join([random.choice(characters) for _ in range(18)])
        path = pathlib.Path(f"../resources/data/levels/{folder_name}")
        while path.exists():
            folder_name = "".join([random.choice(characters) for _ in range(18)])
            path = pathlib.Path(f"../resources/data/levels/{folder_name}")

        path.mkdir()
        with open(path / "level_data.json", "w") as level_data_file:
            level_data = {
                "level_name": "New Level",
                "music_name": MusicManager.music[0],
                "music_start_pos": 0,
                "is_original": False,
                "max_progress": 0,
                "death_count": 0,
                "editor_scroll": [0, 0],
                "bg_color": "#0000ff",
                "ground_color": "#000000"
            }
            json.dump(level_data, level_data_file, indent=4)

        cls.load_levels()

        return str(path), level_data

    @classmethod
    def delete(cls, path: str) -> None:
        shutil.rmtree(path)
        cls.load_levels()

    def reset(self) -> None:
        self.__player.rect.topleft = self.__start_pos
        self.bg_color = self.__original_bg_color
        self.ground_color = self.__original_ground_color

        self.tiles = [TileManager.clone_tile(tile) for tile in self.__static_tiles]
        self.ground_tile.rect.y = Tile.SIZE
        self.ceil_tile.rect.y = -Tile.SIZE * 64
        self.tiles.append(self.ground_tile)
        self.tiles.append(self.ceil_tile)

        self.__working_triggers.clear()
        for trigger in self.triggers:
            trigger.reset()

    def update_passed_triggers(self) -> None:
        speed_busters = filter(lambda tile: hasattr(tile, "speed"), self.tiles)
        speed_busters = list(sorted(speed_busters, key=lambda tile: tile.rect.x))

        player_right = 0
        while player_right < self.__player.rect.right:
            player_right = MusicManager.step_music_line(player_right, speed_busters)
            self.update_triggers(player_right)

    def update_triggers(self, player_right: float) -> None:
        for trigger in self.triggers:
            if player_right >= trigger.position.x and trigger.remaining_time > 0 and trigger not in self.__working_triggers:
                self.__working_triggers.append(trigger)

        for trigger in self.__working_triggers:
            trigger.remaining_time -= Window.DELTA
            trigger.remaining_time = round(trigger.remaining_time, 4)

            if trigger.group_id < 0:
                trigger.update(level=self)
                continue

            for tile in self.tiles:
                if not tile.group_ids:
                    continue

                if trigger.group_id in tile.group_ids:
                    trigger.update(tile=tile, level=self)

        self.__working_triggers = list(filter(lambda t: t.remaining_time > 0, self.__working_triggers))

    def update(self, camera_offset: pygame.Vector2) -> None:
        self.__player.update()

        for tile in self.tiles:
            tile.update(player=self.__player, level=self)

        self.update_triggers(self.__player.rect.right)

        self.collider.update_collision(camera_offset)

        self.current_progress = round((self.__player.rect.x / self.__finish_x_pos) * 100, 1)
        if self.current_progress < 0:
            self.current_progress = 0

        if self.ground_tile.rect.y >= Tile.SIZE:
            self.ceil_tile.rect.y -= self.ground_tile.rect.y - Tile.SIZE
            self.ground_tile.rect.y = Tile.SIZE

    def get_finish_screen_x(self, surface_width: int, camera_offset: pygame.Vector2) -> float:
        return self.__finish_x_pos + surface_width / 2.5 - camera_offset.x

    def draw(self, surface: pygame.Surface, camera_offset: pygame.Vector2,
             show_triggers: bool = False, show_hitboxes: bool = False) -> None:
        surface.fill(self.bg_color)
        # player
        self.__player.draw(surface, camera_offset)

        # tiles
        for tile in self.tiles:
            TileManager.draw_tile(tile, surface, camera_offset)
            if show_hitboxes:
                TileManager.draw_tile_hitbox(tile, surface, camera_offset)

        # finish
        finish_screen_x = self.get_finish_screen_x(surface.width, camera_offset)
        if finish_screen_x < surface.width:
            pygame.draw.rect(surface, "#ffffff", [finish_screen_x, 0, finish_screen_x * 2, surface.height])

        # ground
        if self.ground_tile.rect.y - camera_offset.y < surface.height:
            pygame.draw.rect(surface,
                             self.ground_color,
                             [
                                 [0, self.ground_tile.rect.y - camera_offset.y],
                                 [surface.width, self.ground_tile.rect.y - camera_offset.y]
                             ])
        # ceiling
        if self.ceil_tile.rect.bottom - camera_offset.y > 0:
            pygame.draw.rect(surface, self.ground_color, [0, 0, surface.width, self.ceil_tile.rect.bottom - camera_offset.y])

        # triggers
        if show_triggers:
            for trigger in self.triggers:
                TriggerManager.draw(surface, trigger, camera_offset, hide_line=isinstance(trigger, StartPosTrigger))
