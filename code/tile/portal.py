import pygame

from .tile import Tile


class Portal(Tile):
    def __init__(self, id_: str, position: pygame.typing.SequenceLike[int], size: pygame.typing.SequenceLike[int],
                 hitbox: pygame.typing.SequenceLike[int], *args, **kwargs) -> None:
        super().__init__(id_, position, size, hitbox, *args, **kwargs)
        self.__was_used: bool = False
        self.gravity: float = Tile.TILE_MANAGER.TILE_DATA.get(self.id, {}).get("properties", {}).get("gravity", 1)
        self.game_mode: str | None = Tile.TILE_MANAGER.TILE_DATA.get(self.id, {}).get("properties", {}).get("game_mode", None)

    def on_player_collide(self, *args, **kwargs) -> None:
        if self.__was_used:
            return

        self.__was_used = True
        player = kwargs.get("player")
        level = kwargs.get("level")

        player.gravity_multiplier = abs(player.gravity_multiplier) * self.gravity

        if self.game_mode is not None:
            player.current_game_mode = player.get_game_mode_type(self.game_mode)

            if self.game_mode == "cube":
                level.ground_tile.rect.y = player.current_game_mode.ground_level
                level.ceil_tile.rect.y = player.current_game_mode.ceil_level
                return

            level.ground_tile.rect.y = self.rect.centery // Tile.SIZE * Tile.SIZE + (player.current_game_mode.ground_level + 2) * Tile.SIZE
            level.ceil_tile.rect.y = level.ground_tile.rect.y - (
                    player.current_game_mode.ground_level + player.current_game_mode.ceil_level + 4) * Tile.SIZE
            # +4 is 3 tile of portal height and 1 for placing bottom of ceil_tile on ceil level

    def reset(self) -> None:
        super().reset()
        self.__was_used = False
