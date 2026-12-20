import pygame

from .config import UIConfig
from .ui_element import UIElement


class Slider(UIElement):
    def __init__(self, rect: pygame.Rect, min_value: float, max_value: float,
                 font: pygame.Font | None = None, text: str = "", f_color: str = "#ffffff", *args, **kwargs) -> None:
        super().__init__(rect, *args, **kwargs)
        self.min_value = min_value
        self.max_value = max_value
        self.progress: float = 0
        self.value: float | int = self.min_value + self.max_value * self.progress
        self.is_collided: bool = False

        self.font = font
        self.text = text
        self.f_color = f_color
        self.__label: pygame.Surface | None = None
        if self.text:
            self.__label = font.render(self.text, True, self.f_color)

        if self.rect.height == 0:
            self.rect.height = 16

    def set_value(self, value: float | int) -> None:
        self.value = round(value, 1)
        self.progress = round((self.value - self.min_value) / (self.max_value - self.min_value), 2)

    def update(self) -> None:
        self.is_collided = False
        if not pygame.mouse.get_pressed()[0]:
            return

        if not self.rect.collidepoint(pygame.mouse.get_pos()):
            return

        self.is_collided = True
        position = pygame.Vector2(pygame.mouse.get_pos()) - pygame.Vector2(self.rect.x, 0)
        self.progress = round(position.x / self.rect.width, 2)
        self.value = round(self.min_value + (self.max_value - self.min_value) * self.progress, 1)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, "#4e4e4e", self.rect, border_radius=4)
        pygame.draw.circle(surface, "#ff0000",
                           (self.rect.x + self.rect.width * self.progress, self.rect.centery),
                           self.rect.height / 2 + 2)

        value_label = UIConfig.render_text("jetbrains_16l", str(self.value))
        surface.blit(value_label, (self.rect.centerx - value_label.get_width() / 2, self.rect.bottom))

        if self.__label:
            surface.blit(
                self.__label,
                [self.rect.centerx - self.__label.get_width() / 2, self.rect.y - self.__label.get_height()]
            )
