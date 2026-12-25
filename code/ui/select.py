import pygame

from window import Window
from .ui_element import UIElement


class Select(UIElement):
    def __init__(self, rect: pygame.Rect | list | tuple, font: pygame.Font, f_color: str,
                 bg_color: str, values: list | tuple | str, default: int = 0, *args, **kwargs) -> None:
        super().__init__(rect, *args, **kwargs)
        self.font = font
        self.f_color = f_color
        self.bg_color = bg_color
        self.values = values
        self.selected = default

        if isinstance(self.values, str):
            self.values = self.values[1:-1].replace("'", "").split(", ")

        self.active: bool = False
        self.value = None
        if self.values:
            self.value = self.values[self.selected]
        self.scroll: int = 0
        self.visible_values: int = 5
        self.__rendered_values: tuple[pygame.Surface, ...] = tuple()

        self.render_values()

    def render_values(self) -> None:
        rendered_values = list()
        for value in self.values:
            render = pygame.Surface(self.rect.size)
            render.fill(self.bg_color)
            render.blit(self.font.render(str(value), True, self.f_color, self.bg_color), [2, 0])
            rendered_values.append(render)

        self.__rendered_values = tuple(rendered_values)

    def set_values(self, values: list | tuple) -> None:
        self.values = values
        self.selected = 0
        self.value = self.values[self.selected]
        self.render_values()

    def set_value(self, value) -> None:
        if value not in self.values:
            return

        self.selected = self.values.index(value)
        self.value = self.values[self.selected]

    def update(self, *args, **kwargs) -> None:
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        mouse_press = pygame.mouse.get_just_pressed()
        mouse_scroll = tuple(filter(lambda e: e.type == pygame.MOUSEWHEEL, Window.events))

        if self.rect.collidepoint(mouse_pos) and mouse_press[0]:
            self.active = not self.active

        if not self.active:
            return

        if mouse_scroll:
            self.scroll -= mouse_scroll[0].y
            if self.scroll < 0:
                self.scroll = 0
            elif self.scroll + self.visible_values >= len(self.values):
                self.scroll = len(self.values) - self.visible_values

        index: int = 1
        for value in self.values[self.scroll:self.scroll + self.visible_values]:
            rect = pygame.Rect(self.rect.x, self.rect.y + index * self.rect.height + 2, self.rect.width, self.rect.height)
            if rect.collidepoint(mouse_pos) and mouse_press[0]:
                self.selected = self.values.index(value)
                self.active = False
                break
            index += 1

        self.value = self.values[self.selected]

        if not self.rect.collidepoint(mouse_pos) and mouse_press[0]:
            self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.__rendered_values[self.selected], self.rect)

        if not self.active:
            return

        index: int = 1
        for value in self.__rendered_values[self.scroll:self.scroll + self.visible_values]:
            surface.blit(value, [self.rect.x, self.rect.y + index * self.rect.height + 2])
            index += 1
