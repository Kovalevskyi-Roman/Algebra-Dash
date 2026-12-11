import pygame

from window import Window
from tile import Tile


class Camera:
    def __init__(self, target: pygame.Vector2 | pygame.typing.SequenceLike[int | float]) -> None:
        self.target = pygame.Vector2(target)
        self.zoom: float = 1.75
        self.offset: pygame.Vector2 = pygame.Vector2(0, 0)
        self.smoothness: float = 0.1
        # the closer value to 0 than smoother camera will be
        self.boundary_box: pygame.Vector2 = pygame.Vector2(0, Tile.SIZE * 2)

        self.set_offset()

    def set_offset(self, offset: pygame.Vector2 | None = None) -> None:
        """Sets target at the center of the screen if offset is None."""
        if offset is None:
            self.offset.x += round(self.target.x - (Window.SIZE[0] // 2) - self.offset.x)
            self.offset.y += round(self.target.y - (Window.SIZE[1] // 2) - self.offset.y - Tile.SIZE)
            return

        self.offset = offset

    def update(self, target: pygame.Vector2 | pygame.typing.SequenceLike[int | float]) -> None:
        self.target = pygame.Vector2(target)
        distance: pygame.Vector2 = pygame.Vector2(
            round(self.target.x - (Window.SIZE[0] // 2) - self.offset.x),
            round(self.target.y - (Window.SIZE[1] // 2) - self.offset.y - Tile.SIZE)
        )

        if abs(distance.x) >= self.boundary_box.x:
            self.offset.x += distance.x * self.smoothness

        if abs(distance.y) >= self.boundary_box.y:
            self.offset.y += distance.y * self.smoothness * 0.25

    def draw(self, window: pygame.Surface) -> None:
        viewport = window
        if self.zoom != 1:
            viewport = pygame.transform.scale_by(window, self.zoom)

        window.blit(
            viewport,
            [Window.SIZE[0] / 2 - viewport.width / 2, Window.SIZE[1] / 2 - viewport.height / 2]
        )
