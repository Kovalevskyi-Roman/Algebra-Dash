import pygame

from .ui_element import UIElement


class Label(UIElement):
    def __init__(self, rect: pygame.Rect | list | tuple, text: str, font: pygame.Font,
                 antialias: bool = True, f_color: str = "#ffffff", bg_color: str | None = None, *args, **kwargs) -> None:
        super().__init__(rect, *args, **kwargs)
        self.text = text
        self.font = font
        self.antialias = antialias
        self.f_color = f_color
        self.bg_color = bg_color

        self.render: pygame.Surface | None = None
        self.render_text()
        self.rect.size = self.render.get_size()

    def render_text(self) -> None:
        if not self.font:
            raise ValueError("Unable to render text because font is None")

        self.render = self.font.render(self.text, self.antialias, self.f_color, self.bg_color)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.render, self.rect)
