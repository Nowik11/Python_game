import pygame

_coin_image = None
_coin_font = None


def _get_coin_image():

    global _coin_image
    if _coin_image is None:
        img = pygame.image.load("Map/Textures/coins/coin_gold.png").convert_alpha()
        _coin_image = pygame.transform.scale(img, (img.get_width() * 4, img.get_height() * 4))
    return _coin_image


def _get_coin_font():
    global _coin_font
    if _coin_font is None:
        if not pygame.font.get_init():
            pygame.font.init()
        _coin_font = pygame.font.SysFont(None, _get_coin_image().get_height())
    return _coin_font


def render(game):
    render_background(game.screen)
    render_terrain(game.screen, game.level.terrain)
    render_decorations(game.level.decorations, game.screen)
    render_enemies(game.enemies, game.screen)
    render_player(game.player, game.screen)
    render_projectiles(game.projectiles, game.screen)
    render_coin(game.collectables, game.screen)
    render_player_gui(game, game.screen)


    pygame.display.flip()

def render_background(screen):
    screen.fill((135, 206, 235))  # Sky ( !!!temp!!! )


def render_terrain(screen, loaded_tiles):

    for tile in loaded_tiles:
        screen.blit(tile.image, tile.rect)



def render_player(player, screen):
    screen.blit(player.render_image(), player.rect)

def render_coin(coins, screen):
    for coin in coins:
        screen.blit(coin.image, coin.rect)

def render_enemies(enemies, screen):
    for enemy in enemies:
        screen.blit(enemy.render_image(), enemy.rect)

def render_projectiles(projectiles, screen):
    for projectile in projectiles:
        screen.blit(projectile.image, projectile.rect)

def render_decorations(decorations, screen):
    for decoration in decorations:
        screen.blit(decoration.image, decoration.rect)

def render_player_gui(game, screen):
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
    rect = coin.get_rect(center=(screen.width - 50, 50))
    screen.blit(coin, rect)

    text = _get_coin_font().render(str(coinage), True, (0, 0, 0))
    screen.blit(text, text.get_rect(center=rect.center))
   