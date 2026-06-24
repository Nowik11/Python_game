
import pygame

from Map.Objects.Interactables.pedestal import Pedestal
from Rendering import camera
from Settings.settings import Settings
from paths import resource_path

_coin_image = None
_coin_font = None
_small_coin_image = None
_small_coin_font = None
_background = None

def _get_coin_image():

    global _coin_image
    if _coin_image is None:
        img = pygame.image.load(resource_path("Map/Textures/coins/coin_gold.png")).convert_alpha()
        _coin_image = pygame.transform.scale(img, (img.get_width() * 4, img.get_height() * 4))
    return _coin_image


def _get_coin_font():
    global _coin_font
    if _coin_font is None:
        if not pygame.font.get_init():
            pygame.font.init()
        _coin_font = pygame.font.SysFont(None, _get_coin_image().get_height())
    return _coin_font

def _get_small_coin_font():
    global _small_coin_font
    if _small_coin_font is None:
        if not pygame.font.get_init():
            pygame.font.init()
        _small_coin_font = pygame.font.SysFont(None, _get_coin_image().get_height())
    return _small_coin_font

def _get_small_coin_image():
    global _small_coin_image
    if _small_coin_image is None:
        img = pygame.image.load(resource_path("Map/Textures/coins/coin_gold.png")).convert_alpha()
        _small_coin_image = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))

    return _small_coin_image

def _get_background_image(screen_size):
    global _background
    if _background is None:
        _background = pygame.image.load(resource_path("Map/Textures/backgrounds/background.png")).convert_alpha()
    if _background.get_size() != screen_size:
        _background = pygame.transform.scale(_background, screen_size)
    return _background

def render(game):
    camera = game.camera
    render_background(game.screen, game.screen.get_size())
    render_terrain(game.screen, game.level.terrain, camera)
    render_interactables(game.level.interactables, game.screen, camera)
    render_decorations(game.level.decorations, game.screen, camera)
    render_level_switches(game.level.level_switches, game.screen, camera)
    render_enemies(game.enemies, game.screen, camera)
    render_player(game.player, game.screen, camera)
    render_projectiles(game.projectiles, game.screen, camera)
    render_coin(game.collectables, game.screen, camera)
    render_player_hud(game, game.screen)


def render_background(screen, size):
    b = _get_background_image(size)
    screen.blit(b,b.get_rect())


def render_terrain(screen, loaded_tiles, cam):

    for tile in loaded_tiles:
        screen.blit(tile.image, cam.apply(tile.rect))



def render_player(player, screen, cam):
    img = player.render_image()
    screen.blit(img, img.get_rect(center=cam.apply_point(player.render_position)))

def render_coin(coins, screen,cam):
    for coin in coins:
        screen.blit(coin.image, coin.image.get_rect(center=cam.apply_point(coin.render_position)))

def render_enemies(enemies, screen, cam):
    for enemy in enemies:
        img = enemy.render_image()
        screen.blit(img, img.get_rect(center=cam.apply_point(enemy.render_position)))

def render_projectiles(projectiles, screen,cam):
    for projectile in projectiles:
        screen.blit(projectile.image, projectile.image.get_rect(center=cam.apply_point(projectile.render_position)))

def render_decorations(decorations, screen, cam):
    for decoration in decorations:
        screen.blit(decoration.image, cam.apply(decoration.rect))

def render_interactables(interactables, screen,cam):
    for interactable in interactables:
        screen.blit(interactable.image, cam.apply(interactable.rect))
        if interactable.active:

            if isinstance(interactable, Pedestal):
                coin = _get_small_coin_image()
                rect = coin.get_rect(center=(interactable.rect.centerx, interactable.rect.centery - 24))
                screen.blit(coin, cam.apply(rect))

                text = _get_small_coin_font().render(str(interactable.cost), True, (0, 0, 0))
                screen.blit(text, cam.apply(text.get_rect(center=rect.center)))


def render_player_hud(game, screen):
    render_health(game.player.health,game.player.health_max, screen)
    render_coinage(game.player.coinage, screen)

def render_health(health,max_health, screen):

    border = 2
    height = 20

    # whole bar including the 2 px black border (border is part of these dims)
    pygame.draw.rect(screen, (0, 0, 0), pygame.Rect(50, 50, max_health, height))

    # fillable interior, inset by the border on every side
    inner_x = 50 + border
    inner_y = 50 + border
    inner_h = height - 2 * border
    inner_w = max_health - 2 * border

    # red = current hp, grey = the rest; both kept strictly inside the border
    fill_w = max(0, min(int(round(health)), inner_w))
    empty_w = inner_w - fill_w

    if fill_w > 0:
        pygame.draw.rect(screen, (200, 40, 40),
                         pygame.Rect(inner_x, inner_y, fill_w, inner_h))
    if empty_w > 0:
        pygame.draw.rect(screen, (105, 105, 105),
                         pygame.Rect(inner_x + fill_w, inner_y, empty_w, inner_h))

def render_coinage(coinage, screen):
    coin = _get_coin_image()
    rect = coin.get_rect(center=(screen.get_width() - 50, 50))
    screen.blit(coin, rect)

    text = _get_coin_font().render(str(coinage), True, (0, 0, 0))
    screen.blit(text, text.get_rect(center=rect.center))

def render_level_switches(level_switches, screen,cam):
    for level_switch in level_switches:
        screen.blit(level_switch.image, cam.apply(level_switch.rect))