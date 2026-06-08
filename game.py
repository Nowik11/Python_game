import pygame
from Map.Characters.player import Player
from Map.Objects.map_tile import MapTile, TileType
from Rendering import renderer

pygame.init()

screen = pygame.display.set_mode((1600,900))

clock = pygame.time.Clock()

is_running = True

level_blueprint = [
    "XXXXXXXXXXXXXXXXXXXXXXXXX",
    "X.......................X",
    "X.......................X",
    "X.......................X",
    "X.......XXXX............X",
    "X.......................X",
    "X.......................X",
    "X...XXXX................X",
    "X.......................X",
    "X.........XXXX..........X",
    "X.....................X.X",
    "X.......................X",
    "X....XX.........XXXXX...X",
    "X.......................X",
    "XXXXXXXXXXXXXXXXXXXXXXXXX"
]

TILE_SIZE = 32
loaded_tiles = []

# Dynamiczne generowanie obiektów na podstawie matrycy znaków
for row_index, row_data in enumerate(level_blueprint):
    for col_index, char in enumerate(row_data):
        if char == 'X':
            pos_x = col_index * TILE_SIZE
            pos_y = row_index * TILE_SIZE
            # Dodawanie instancji kafelka do głównej listy
            loaded_tiles.append(MapTile(pos_x, pos_y, TileType.GRASS))

top_left_position = pygame.Vector2(0, 0)

player = Player(100,100)

while is_running:

    dt = clock.tick(60) / 1000  # Delta time in seconds.

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False
    player.update(dt, loaded_tiles)

    renderer.render(loaded_tiles, player, top_left_position, screen)







