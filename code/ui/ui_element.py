import pygame


class UIElement:
    def __init__(self, rect: pygame.Rect | list | tuple, *args, **kwargs) -> None:
        if not isinstance(rect, pygame.Rect):
            rect = [int(eval(str(val))) for val in rect]
            # this is very bad, but what do I do?

        self.rect = pygame.Rect(rect)

    def update(self, *args, **kwargs) -> None:
        ...

    def draw(self, surface: pygame.Surface) -> None:
        ...
