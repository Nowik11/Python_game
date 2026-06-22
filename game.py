import random
from dataclasses import dataclass

import pygame
from pymunk import Space

from Levels.level import Level

from Map.Entities.coin import Coin
from Map.Entities.enemy import Enemy
from Map.Entities.player import Player
from Map.Entities.potion import Potion
from Map.Objects.terrain import Terrain
from Map.Projectiles.arrow import Arrow
from Map.Projectiles.projectile import Projectile
from Map.collision_types import CollisionTypes
from Rendering import renderer
from Settings.settings import Settings

from Menus.pause_menu import pause_menu
from Menus.main_menu import main_menu


@dataclass
class Game:

    #game parameters
    screen = None
    clock = pygame.time.Clock()
    is_running = False
    is_paused = False
    camera_position = pygame.Vector2(0, 0)
    settings = Settings()
    space = Space()
    space.gravity = (0, 400)
    dt = 0
    keys = None

    #containers for entities, objects etc

    player = None
    level = None

    collectables = []
    collectables_to_remove = []

    enemies = []

    projectiles = []
    projectiles_to_remove = []

    #technical section added to stop object phasing,
    accumulator = 0
    step_time = 1/240


    def setup_collision_handlers(self):

        # Collision handler for player and collectable.
        self.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.COLLECTABLE.value,
            begin=self.collect_collectable,
        )

        #Collision handler for player and enemy.
        self.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.ENEMY.value,
            begin = self.hit_target
        )

        #Collision handler for projectiles and players
        self.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.PROJECTILE.value,
            begin = self.hit_target
        )

        #Collision handler for projectiles and enemy
        self.space.on_collision(
            CollisionTypes.ENEMY.value,
            CollisionTypes.PROJECTILE.value,
            begin = self.hit_target
        )

        #Projectile hitting ground
        self.space.on_collision(
            CollisionTypes.PROJECTILE.value,
            CollisionTypes.TILE.value,
            begin = self.destroy_projectile

        )
    def destroy_projectile(self, arbiter, space, data):
        projectile_shape, _ = arbiter.shapes
        projectile = projectile_shape.sprite
        if projectile in self.projectiles:
            projectile.destroy()
        arbiter.process_collision = False

    def collect_collectable(self, arbiter, space, data):
        _, collectable = arbiter.shapes
        self.collectables_to_remove.append(collectable)
        arbiter.process_collision = False

    def hit_target(self, arbiter, space, data):
        target_shape, damager_shape = arbiter.shapes
        target = target_shape.sprite
        damager = damager_shape.sprite

        target.take_damage(damager.damage)
        arbiter.process_collision = False

        if isinstance(damager, Projectile):
            damager.destroy()

    def initialize(self):
        self.settings = Settings.load_settings()

        pygame.init()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))

        self.start_menu()

    def start_menu(self):
        main_menu(self.screen, self.settings)
        self.load_game_data()
        self.start()

    def start(self):

        pygame.display.set_caption("Dungeon Crawler")
        pygame.key.set_repeat(int(1000/self.settings.fps))

        self.setup_collision_handlers()

        self.is_running = True
        while self.is_running:

            self.dt = self.clock.tick(self.settings.fps) / 1000  # Delta time in seconds.

            self.accumulator += self.dt
            while self.accumulator >= self.step_time:
                self.space.step(self.step_time)
                self.accumulator -= self.step_time

            if self.is_paused:
                continue

            self.keys = pygame.key.get_pressed()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pause_menu(self.screen, self.settings, self)
                        self.clock.tick(self.settings.fps)
                        continue

            # Update player
            self.player.update(self)

            #Update collectables
            for shape in self.collectables_to_remove:
                shape.sprite.collect()

            for collectable in self.collectables:
                collectable.update(self)

            #Update enemies
            for enemy in self.enemies:
                enemy.update(self)

            #Update projectiles
            for projectile in self.projectiles:
                projectile.update(self)

            if random.random() > 0.98:
                self.add_projectile(Arrow(game=self, position=(100,100), velocity= (300,-100), damage=25))

            print(self.player.health)

            for enemy in self.enemies:
                enemy.take_damage(0.1)

            self.collectables_to_remove.clear()

            # Render
            renderer.render(self)

        self.save_game_data()
        self.start_menu()

    def add_collectable(self, collectable):
        self.collectables.append(collectable)

    def add_enemy(self, enemy):
        self.enemies.append(enemy)

    def add_projectile(self, projectile):
        self.projectiles.append(projectile)

    def load_game_data(self):
        self.player = Player((100, 100), self)
        self.level = Level("start", self)

    def save_game_data(self):
        pass