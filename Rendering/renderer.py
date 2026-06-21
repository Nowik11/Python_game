import pygame


def render(game):
    render_background(game.screen)
    render_terrain(game.screen, game.level.terrain)
    render_enemies(game.enemies, game.screen)
    render_player(game.player, game.screen)
    render_projectiles(game.projectiles, game.screen)
    render_coin(game.collectables, game.screen)


    pygame.display.flip()

def render_background(screen):
    screen.fill((135, 206, 235))  # Sky ( !!!temp!!! )
    # Draw other background elements here

def render_terrain(screen, loaded_tiles):

    for tile in loaded_tiles:
        screen.blit(tile.image, tile.rect)



def render_player(player, screen):
    screen.blit(player.image, player.rect)

def render_coin(coins, screen):
    for coin in coins:
        screen.blit(coin.image, coin.rect)

def render_enemies(enemies, screen):
    for enemy in enemies:
        screen.blit(enemy.image, enemy.rect)

def render_projectiles(projectiles, screen):
    for projectile in projectiles:
        screen.blit(projectile.image, projectile.rect)