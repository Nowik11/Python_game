import pygame
import os
import json

from dataclasses import dataclass
from pymunk import Space, space

from Levels.level import Level

from Map.Entities.player import Player
from Map.Projectiles.projectile import Projectile
from Map.collision_types import CollisionTypes
from Rendering import renderer
from Rendering.camera import Camera
from Settings.settings import Settings

from Menus.pause_menu import create_pause_menu
from Menus.main_menu import create_main_menu
from Menus.death_menu import create_death_menu

from enum import Enum, auto

class GameState(Enum):
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    DEAD = auto()

@dataclass
class InputState:
    move_left: bool = False
    move_right: bool = False
    look_up: bool = False
    look_down: bool = False
    jump: bool = False
    attack: bool = False
    interact: bool = False
    inventory: bool = False
    change_weapon_slot_up: bool = False
    change_weapon_slot_down: bool = False


@dataclass
class Game:

    #game parameters
    screen = None
    clock = pygame.time.Clock()
    is_running = False
    is_paused = False
    camera = None
    settings = Settings()
    space = Space()
    space.gravity = (0, 400)
    dt = 0
    state : InputState = None
    game_pads = []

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
    alpha = 0
    step_time = 1/240

    #menus handling
    game_state: GameState = None
    main_menu = None
    pause_menu = None
    death_menu = None
    frozen_frame = None
    pause_overlay = None

    change_level_stats = None

    ### COLLISION HANDLING SECTION ###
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

        self.space.on_collision(
            CollisionTypes.PROJECTILE.value,
            CollisionTypes.LEVEL_SWITCH.value,
            begin=self.destroy_projectile

        )

        #Player interaction with interactables
        self.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.INTERACTABLE.value,
            pre_solve = self.interact

        )

        #Player interaction with level switch
        self.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.LEVEL_SWITCH.value,
            begin= self.switch_level
        )

    def switch_level(self, arbiter, space, data):

        level_switch = arbiter.shapes[1].sprite

        self.change_level_stats = (level_switch.destination_level, level_switch.player_spawn_position)

        arbiter.process_collision = False

    def interact(self, arbiter, space, data):
        player_shape = arbiter.shapes[0]
        interactable_shape = arbiter.shapes[1]
        player = player_shape.sprite
        interactable = interactable_shape.sprite

        if player.interacted :
            interactable.interact(self)

        arbiter.process_collision = False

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

    ### SETUP SECTION ###

    def setup_main_menu(self):
        self.main_menu = create_main_menu(
            self.screen, self.settings,
            self.initialize_settings, self.load_game
        )

    def setup_pause_menu(self):
        self.pause_menu = create_pause_menu(
            self.screen, self.settings, self.initialize_settings,
            lambda: self.set_game_state(GameState.MAIN_MENU),
            lambda: self.set_game_state(GameState.PLAYING)
        )

    def setup_death_menu(self):
        self.death_menu = create_death_menu(
            self.screen,
            lambda: self.set_game_state(GameState.MAIN_MENU),
            lambda: self.load_game(self.save_file_path) )

    def die(self):
        self.set_game_state(GameState.DEAD)

    def set_game_state(self, state : GameState) -> None:
        if state == GameState.PAUSED:
            pygame.key.set_repeat(0)
            self.frozen_frame = self.screen.copy()
            self.pause_overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            self.pause_overlay.fill((0,0,0,120))
            self.setup_pause_menu()

        elif state == GameState.MAIN_MENU:
            pygame.key.set_repeat(0)
            self.frozen_frame = None
            self.setup_main_menu()

        elif state == GameState.PLAYING:
            pygame.key.set_repeat(int(1000 / self.settings.fps))

        elif state == GameState.DEAD:
            pygame.key.set_repeat(0)
            self.setup_death_menu()

        self.game_state = state

    def initialize_game_pads(self):
        self.game_pads = []
        for i in range(pygame.joystick.get_count()):
            pad = pygame.joystick.Joystick(i)
            pad.init()
            self.game_pads.append(pad)

    def initialize_settings(self):
        if self.settings.is_fullscreen:
            self.screen = pygame.display.set_mode(
                (0,0),
                pygame.FULLSCREEN
            )
            #self.screen = pygame.display.set_mode(
            #    (self.settings.screen_width, self.settings.screen_height),
            #    pygame.FULLSCREEN | pygame.SCALED
            #)
        else:
            self.screen = pygame.display.set_mode(
                (self.settings.screen_width, self.settings.screen_height)
            )
        self.setup_main_menu()
        self.setup_pause_menu()

    def initialize(self):

        pygame.init()
        pygame.joystick.init()
        self.initialize_game_pads()

        self.settings = Settings.load_settings()

        self.initialize_settings()
        pygame.display.set_caption("Dungeon Crawler")

        self.camera = Camera((self.settings.screen_width, self.settings.screen_height))

        self.setup_collision_handlers()

        #self.setup_menus()
        self.set_game_state(GameState.MAIN_MENU)
        self.main_loop()

    ### Level loading
    def change_level(self, name, player_pos):
        # Clean up previous level bodies and lists first
        self._cleanup_current_level()

        try:
            self.level = Level(name, self)
            self.player.body.position = (player_pos[0] * self.level.block_size, player_pos[1] * self.level.block_size)
            self.space.add(self.player.body, self.player.shape)
            self.save_game()
        except ValueError:
            print("error")

    def _cleanup_current_level(self):
        # Clear containers
        self.collectables = []
        self.collectables_to_remove = []

        self.enemies = []

        self.projectiles = []
        self.projectiles_to_remove = []

        # Remove all bodies/shapes/constraints from the physics space
        try:
            if hasattr(self.space, 'bodies') and len(self.space.bodies) > 0:
                self.space.remove(*self.space.bodies)
            if hasattr(self.space, 'shapes') and len(self.space.shapes) > 0:
                self.space.remove(*self.space.shapes)
            if hasattr(self.space, 'constraints') and len(self.space.constraints) > 0:
                self.space.remove(*self.space.constraints)
        except Exception:
            try:
                self.space.remove(*self.space.bodies, *self.space.shapes, *self.space.constraints)
            except Exception:
                print("Warning: failed to fully clear physics space during cleanup.")


    ### GAME LOOP ###
    def main_loop(self):

        self.is_running = True
        while self.is_running:

            self.dt = self.clock.tick(self.settings.fps) / 1000  # Delta time in seconds.

            events = pygame.event.get()

            if self.is_paused: #Not sure if it's safe to delete
                continue

            for event in events:
                #print(event)
                if event.type == pygame.QUIT:
                    self.is_running = False
                elif ((event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (event.type == pygame.JOYBUTTONDOWN and event.button == 7) ) and self.game_state == GameState.PLAYING:
                    self.set_game_state(GameState.PAUSED)
                elif event.type == pygame.JOYDEVICEADDED or event.type == pygame.JOYDEVICEREMOVED:
                    self.initialize_game_pads()

            if self.game_state == GameState.PLAYING:
                self.game_update()

            elif self.game_state == GameState.PAUSED:
                self.menu_update(self.pause_menu, events)

            elif self.game_state == GameState.MAIN_MENU:
                self.menu_update(self.main_menu, events)

            elif self.game_state == GameState.DEAD:
                self.menu_update(self.death_menu, events)

            pygame.display.flip()

    def filter_events(self, events):
        safe_events = []
        for e in events:
            if e.type == pygame.JOYAXISMOTION:
                continue

            elif e.type == pygame.JOYHATMOTION:
                x, y = e.value
                if x == 1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_RIGHT, mod = 65536, scancode=79, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_RIGHT, mod=65536, scancode=79,
                                           window=None))
                elif x == -1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_LEFT, mod = 65536, scancode=80, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_LEFT, mod=65536, scancode=80,
                                           window=None))
                if y == 1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_UP, mod = 65536, scancode=82, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_UP, mod=65536, scancode=82,
                                           window=None))
                elif y == -1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_DOWN, mod = 65536, scancode=81, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_DOWN, mod=65536, scancode=81,
                                           window=None))

            elif e.type == pygame.JOYBUTTONDOWN:
                if e.button == 0:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='\r', mod = 65536, key = 13, scancode=40, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='\r', mod=65536, key=13, scancode=40, window=None))
            else:
                safe_events.append(e)

        for e in safe_events:
            print(e)
        return safe_events


    def menu_update(self, menu, events):
        if menu.is_enabled():
            if self.frozen_frame is not None:
                self.screen.blit(self.frozen_frame, (0, 0))
                self.screen.blit(self.pause_overlay, (0, 0))

            menu.get_current().update(self.filter_events(events) )
            #menu.get_current().update(events)
            menu.draw(self.screen)

    def game_update(self):

        self.accumulator += self.dt
        while self.accumulator >= self.step_time:
            self._snapshot_positions()      # remember state before this step for interpolation
            self.space.step(self.step_time)
            self.accumulator -= self.step_time

        # fraction into the next physics step; used to interpolate rendered positions
        self.alpha = self.accumulator / self.step_time

        self.gather_input()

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

        self.collectables_to_remove.clear()

        # Move camera (follow the interpolated render position so it matches what is drawn)
        self.camera.follow(self.player.render_position, self.level.size_px)

        # Render
        renderer.render(self)

        if self.change_level_stats is not None:
            self.change_level(self.change_level_stats[0], self.change_level_stats[1])
            self.change_level_stats = None

    def gather_input(self):
        state = InputState()
        keys = pygame.key.get_pressed()
        m = self.settings.keymap

        state.move_left = keys[m.move_left]
        state.move_right = keys[m.move_right]
        state.look_up = keys[m.look_up]
        state.look_down = keys[m.look_down]
        state.jump = keys[m.jump]
        state.attack = keys[m.attack]
        state.interact = keys[m.interact]
        state.inventory = keys[m.inventory]
        state.change_weapon_slot_up = keys[m.change_weapon_slot_up]
        state.change_weapon_slot_down = keys[m.change_weapon_slot_down]

        for pad in self.game_pads:
            axis_x = pad.get_axis(0)
            if axis_x < -0.5:
                state.move_left = True
            elif axis_x > 0.5:
                state.move_right = True

            axis_y = pad.get_axis(1)
            if axis_y < -0.5:
                state.look_down = True
            elif axis_y > 0.5:
                state.look_up = True

            r_trigger = pad.get_axis(5)
            if r_trigger > 0.5:
                state.attack = True

            hat = pad.get_hat(0)  # d-pad
            if hat[1] == 1: state.change_weapon_slot_up = True
            if hat[1] == -1: state.change_weapon_slot_down = True

            if pad.get_button(0):
                state.jump = True
            if pad.get_button(2):
                state.interact = True
        self.state = state

    def _snapshot_positions(self):
        # store the pre-step position of every moving sprite for render interpolation
        self.player.prev_position = self.player.body.position
        for enemy in self.enemies:
            enemy.prev_position = enemy.body.position
        for projectile in self.projectiles:
            projectile.prev_position = projectile.body.position
        for collectable in self.collectables:
            collectable.prev_position = collectable.body.position

    def add_collectable(self, collectable):
        self.collectables.append(collectable)

    def add_enemy(self, enemy):
        self.enemies.append(enemy)

    def add_projectile(self, projectile):
        self.projectiles.append(projectile)

    def check_distance_to_player (self, enemy) -> float:
        return ((self.player.body.position.x - enemy.body.position.x)**2 + (self.player.body.position.y-enemy.body.position.y)**2)**0.5

    ### SAVING GAME ###

    def load_game(self, path):
        self.save_file_path = path
        # Ensure previous level state is cleaned up before loading the save
        self._cleanup_current_level()

        if os.path.isfile(path):
            try:
                with open(path, 'r') as f:
                    save_file_data = json.load(f)
                    self.level = Level(save_file_data.get('level_name', 'start'), self)
                    self.player = Player.from_dict(save_file_data.get('player_data'), self)
            except Exception as e:
                print(e)
                self.player = Player((100, 100), self)
                self.level = Level("start", self)
        else:
            self.player = Player((100, 100), self)
            self.level = Level("start", self)

        self.set_game_state(GameState.PLAYING)

    def save_game(self):
        save_file_data = {
            "level_name" : self.level.name,
            "player_data" : self.player.to_dict()
        }

        with open(self.save_file_path, 'w') as f:
            json.dump(save_file_data, f, indent=4)