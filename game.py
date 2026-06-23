import pygame
import os

from dataclasses import dataclass
from pymunk import Space

from Levels.level import Level


from Map.Entities.player import Player
from Map.Projectiles.projectile import Projectile
from Map.collision_types import CollisionTypes
from Rendering import renderer
from Settings.settings import Settings

from Menus.pause_menu import create_pause_menu
from Menus.main_menu import create_main_menu

from enum import Enum, auto

class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()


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

    save_file_path = None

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

    #menus handling
    game_state: GameState = None
    main_menu = None
    pause_menu = None
    frozen_frame = None
    pause_overlay = None
    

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

        # a projectile must not hit the entity that fired it
        if getattr(damager, "owner", None) is target:
            arbiter.process_collision = False
            return

        target.take_damage(damager.damage)
        arbiter.process_collision = False

        if isinstance(damager, Projectile):
            damager.destroy()

    def setup_menus(self):
        self.main_menu = create_main_menu(
            self.screen, self.settings,
            self.settings_update, self.load_game
            )

        self.pause_menu = create_pause_menu(
            self.screen, self.settings, self.settings_update,
            lambda: (
                self.set_game_state(GameState.MAIN_MENU)
                ),
            lambda:
                self.set_game_state(GameState.PLAYING)
            )

        self.set_game_state(GameState.MAIN_MENU)

    def set_game_state(self, state : GameState) -> None:
        if state == GameState.PAUSED:
            pygame.key.set_repeat(0)
            self.frozen_frame = self.screen.copy()
            self.pause_overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            self.pause_overlay.fill((0,0,0,120))

        elif state == GameState.MAIN_MENU:
            pygame.key.set_repeat(0)
            self.frozen_frame = None

        elif state == GameState.PLAYING:
            pygame.key.set_repeat(int(1000 / self.settings.fps))

        self.game_state = state

    def initialize(self):

        pygame.init()
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height)
        )
        pygame.display.set_caption("Dungeon Crawler")

        self.settings = Settings.load_settings()

        self.setup_collision_handlers()

        self.setup_menus()
        #self.load_game_data()
        self.main_loop()

    def main_loop(self):

        self.is_running = True
        while self.is_running:

            self.dt = self.clock.tick(self.settings.fps) / 1000  # Delta time in seconds.
            events = pygame.event.get()

            if self.is_paused: #Not sure if it's safe to delete
                continue

            for event in events:
                if event.type == pygame.QUIT:
                    self.is_running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.game_state == GameState.PLAYING:
                    self.set_game_state(GameState.PAUSED)


            if self.game_state == GameState.PLAYING:
                self.game_update()

            elif self.game_state == GameState.PAUSED:
                self.menu_update(self.pause_menu, events)

            elif self.game_state == GameState.MAIN_MENU:
                self.menu_update(self.main_menu, events)

            pygame.display.flip()

    def menu_update(self, menu, events):
        if menu.is_enabled():
            if self.frozen_frame is not None:
                self.screen.blit(self.frozen_frame, (0, 0))
                self.screen.blit(self.pause_overlay, (0, 0))
            menu.get_current().update(events)
            menu.draw(self.screen)

    def game_update(self):

        self.accumulator += self.dt
        while self.accumulator >= self.step_time:
            self.space.step(self.step_time)
            self.accumulator -= self.step_time

        self.keys = pygame.key.get_pressed()

        # Update player
        self.player.update(self)

        # Update collectables
        for shape in self.collectables_to_remove:
            shape.sprite.collect()

        for collectable in self.collectables:
            collectable.update(self)

        # Update enemies
        for enemy in self.enemies:
            enemy.update(self)

        # Update projectiles
        for projectile in self.projectiles:
            projectile.update(self)

            # if random.random() > 0.98:
            #     self.add_projectile(Arrow(game=self, position=(100,100), velocity= (300,-100), damage=25))
            #     self.add_projectile(Arrow(self,(700,100), velocity= (-300,-100), damage=25))




        self.collectables_to_remove.clear()

        # Render
        renderer.render(self)

    def add_collectable(self, collectable):
        self.collectables.append(collectable)

    def add_enemy(self, enemy):
        self.enemies.append(enemy)

    def add_projectile(self, projectile):
        self.projectiles.append(projectile)

    def check_distance_to_player (self, enemy) -> float:
        return ((self.player.body.position.x - enemy.body.position.x)**2 + (self.player.body.position.y-enemy.body.position.y)**2)**0.5


    def load_game(self, path):
        self.save_file_path = path
        
        if os.path.isfile(path):
            pass
        else:
            self.player = Player((100, 100), self)
            self.level = Level("start", self)

        self.set_game_state(GameState.PLAYING)

    def save_game(self):
        pass

    def settings_update(self):
        pass