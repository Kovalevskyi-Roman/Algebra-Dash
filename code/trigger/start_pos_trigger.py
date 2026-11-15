import pygame

from .trigger import Trigger
from tile.tile import Tile


class StartPosTrigger(Trigger):
    def __init__(self, json_trigger: dict[str, ...]) -> None:
        super().__init__(json_trigger)
        self.texture_offset = pygame.Vector2(Tile.SIZE, Tile.SIZE) * 0.5

    # TODO: player speed selection
    # TODO: player game mode selection
    # TODO: player gravity selection
