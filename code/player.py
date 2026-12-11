import pygame

from tile import Tile, TileManager
from game_mode import GameMode, CubeMode, ShipMode, BallMode, WaveMode, UfoMode


class Player:
    CUBE_MODE: type[GameMode] = CubeMode
    SHIP_MODE: type[ShipMode] = ShipMode
    UFO_MODE: type[UfoMode] = UfoMode
    BALL_MODE: type[BallMode] = BallMode
    WAVE_MODE: type[WaveMode] = WaveMode

    def __init__(self, first_color: str, second_color: str, icons: dict[str, int]) -> None:
        self.rect: pygame.FRect = pygame.FRect(-Tile.SIZE, 0, Tile.SIZE, Tile.SIZE)
        self.velocity: pygame.Vector2 = pygame.Vector2(0, 0)
        self.move_speed: float = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")
        self.collision: dict[str, bool] = {
            "top": False, "left": False, "bottom": False, "right": False
        }
        self.first_color = first_color
        self.second_color = second_color
        self.icons = icons
        self.alive: bool = True
        self.platformer_mode: bool = False
        self.gravity_multiplier: float = 1
        self.dash_direction: pygame.Vector2 = pygame.Vector2(0, 0)

        self.game_modes: dict[type[GameMode], GameMode] = {
            self.CUBE_MODE: CubeMode(self),
            self.SHIP_MODE: ShipMode(self),
            self.UFO_MODE: UfoMode(self),
            self.BALL_MODE: BallMode(self),
            self.WAVE_MODE: WaveMode(self)
        }
        self.current_game_mode: type[GameMode] = self.CUBE_MODE

        self.jump_action: bool = False
        self.just_jump_action: bool = False

    def reset(self) -> None:
        self.rect = pygame.FRect(0, 0, Tile.SIZE, Tile.SIZE)
        self.velocity = pygame.Vector2(0, 0)
        self.move_speed = TileManager.TILE_DATA.get("x2_speed_buster").get("properties").get("speed")
        self.collision = {"top": False, "left": False, "bottom": False, "right": False}
        self.current_game_mode = self.CUBE_MODE
        self.alive = True
        self.gravity_multiplier = 1
        self.dash_direction = pygame.Vector2(0, 0)
        self.jump_action = False
        self.just_jump_action = False

    @classmethod
    def get_game_mode_type(cls, game_mode_name: str) -> type[GameMode]:
        match game_mode_name:
            case "cube":
                return CubeMode
            case "ship":
                return ShipMode
            case "ufo":
                return UfoMode
            case "ball":
                return BallMode
            case "wave":
                return WaveMode
            case _:
                return GameMode

    def update(self) -> None:
        pressed_keys = pygame.key.get_pressed()
        just_pressed_keys = pygame.key.get_just_pressed()
        pressed_mouse = pygame.mouse.get_pressed()
        just_pressed_mouse = pygame.mouse.get_just_pressed()

        self.jump_action = pressed_keys[pygame.K_SPACE] or pressed_mouse[0]
        self.just_jump_action = just_pressed_keys[pygame.K_SPACE] or just_pressed_mouse[0]

        self.velocity.x = self.move_speed
        if self.platformer_mode:
            if pressed_keys[pygame.K_d]:
                self.velocity.x = self.move_speed
            elif pressed_keys[pygame.K_a]:
                self.velocity.x = -self.move_speed
            else:
                self.velocity.x = 0

        if self.dash_direction.length():
            self.game_modes.get(self.current_game_mode).dash()

            if not self.jump_action:
                self.dash_direction = pygame.Vector2(0, 0)
        else:
            self.game_modes.get(self.current_game_mode).update()

        if self.collision["right"]:
            self.alive = False

    def draw_hitbox(self, surface: pygame.Surface, camera_offset: pygame.Vector2) -> None:
        game_mode_hitbox = self.game_modes.get(self.current_game_mode).hitbox
        hitbox = pygame.FRect(self.rect.topleft - camera_offset + game_mode_hitbox.topleft, game_mode_hitbox.size)
        pygame.draw.rect(surface, "#00ff00", hitbox, width=1)

    def draw(self, surface: pygame.Surface, camera_offset: pygame.Vector2) -> None:
        self.game_modes.get(self.current_game_mode).draw(surface, camera_offset)
