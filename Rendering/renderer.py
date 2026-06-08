import pygame


def render(loaded_tiles, player, top_left_position, screen):
    screen.fill((135, 206, 235))  # Sky ( !!!temp!!! )

    for tile in loaded_tiles:
        screen.blit(tile.image, tile.rect)
    screen.blit(player.image, player.rect)

    pygame.display.flip()