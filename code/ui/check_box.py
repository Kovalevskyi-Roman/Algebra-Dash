import pygame

from .button import Button


class CheckBox(Button):
    SIZE: tuple[int, int] = (32, 32)
    TEXTURE: pygame.Surface | None = None
    ACTIVE_TEXTURE: pygame.Surface | None = None

    def __init__(self, rect: pygame.Rect, text: str = "", font: pygame.Font | None = None,
                 antialias: bool = True, f_color: str = "#ffffff", *args, **kwargs):
        super().__init__(rect, self.TEXTURE, text, font, antialias, f_color)
        self.rect.size = self.SIZE
        self.value: bool = False

    @classmethod
    def load_texture(cls) -> None:
        cls.TEXTURE = pygame.image.load("../resources/textures/ui/checkbox.png").convert_alpha()
        cls.TEXTURE = pygame.transform.scale(cls.TEXTURE, cls.SIZE)

        cls.ACTIVE_TEXTURE = pygame.image.load("../resources/textures/ui/checkbox_active.png").convert_alpha()
        cls.ACTIVE_TEXTURE = pygame.transform.scale(cls.ACTIVE_TEXTURE, cls.SIZE)

    def update(self, *args, **kwargs) -> None:
        if self.is_just_pressed(kwargs.get("button", 0)):
            self.value = not self.value

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.texture, self.rect)
        self.draw_text(surface, [self.SIZE[0] + 8, -1])

        if self.value:
            surface.blit(self.ACTIVE_TEXTURE, self.rect)
