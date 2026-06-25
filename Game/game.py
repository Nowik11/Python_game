import pygame
import os
import json
import ctypes

from dataclasses import dataclass

import pymunk
from pymunk import Space, space

from Game.collision_handler import CollisionHandler
from Levels.level import Level


from Map.Entities.player import Player
from Map.collision_types import CollisionTypes
from Rendering import renderer
from Rendering.camera import Camera
from Settings.settings import Settings
from paths import resource_path

from Sounds.SoundManager import SoundManager

from Menus.pause_menu import create_pause_menu
from Menus.main_menu import create_main_menu
from Menus.death_menu import create_death_menu
from Menus.keybind_menu import gamepad_no_keybind_flag

from enum import Enum, auto


def set_system_cursor_visible(visible: bool):
    if visible:
        while ctypes.windll.user32.ShowCursor(True) < 0:
            pass
    else:
        while ctypes.windll.user32.ShowCursor(False) >= 0:
            pass

class GameState(Enum):
    """
    Class defining possible states the game can be in
    """
    MAIN_MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    DEAD = auto()

@dataclass
class InputState:
    """
    Class defining states of inputs for different player actions
    Used to combine keyboard and gamepad inputs
    """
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
    """
    Main game class responsible for connecting and storing data from other modules
    """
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
    mouse_last_active = 0
    mouse_timeout = 1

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
    step_time_mult = 0.125

    #menus handling
    game_state: GameState = None
    main_menu = None
    pause_menu = None
    death_menu = None
    frozen_frame = None
    pause_overlay = None

    change_level_stats = None

    collision_handler = None

    sound_manager = None

    ### SETUP SECTION ###

    def setup_main_menu(self):
        """
        creates new instance of main_menu in game
        :return:
        """
        self.main_menu = create_main_menu(
            self.screen, self.settings,
            self.apply_settings, self.load_game
        )

    def setup_pause_menu(self):
        """
        creates new instance of pause_menu in game
        :return:
        """
        self.pause_menu = create_pause_menu(
            self.screen, self.settings, self.apply_settings,
            self.set_main_menu_state,
            self.set_playing_state
        )

    def setup_death_menu(self):
        """
        creates new instance of death_menu in game
        :return:
        """
        self.death_menu = create_death_menu(
            self.screen,
            self.set_main_menu_state,
            lambda: self.load_game(self.save_file_path) )

    def set_paused_state(self):
        """
        sets the current state of the game to paused
        :return:
        """
        pygame.key.set_repeat(0)
        self.frozen_frame = self.screen.copy()
        self.pause_overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        self.pause_overlay.fill((0, 0, 0, 120))
        self.setup_pause_menu()

        self.sound_manager.pause_music()

        self.game_state = GameState.PAUSED

    def set_main_menu_state(self):
        """
        sets the current state of the game to main_menu
        :return:
        """
        pygame.key.set_repeat(0)
        self.frozen_frame = None
        self.setup_main_menu()

        self.sound_manager.pause_music()

        self.game_state = GameState.MAIN_MENU

    def play_sound(self, name):
        """
        Play a one-shot sound effect by name, if the sound manager is ready
        :param name:
        :return:
        """
        if self.sound_manager is not None:
            self.sound_manager.play_sound(name)

    def set_playing_state(self):
        """
        sets the current state of the game to playing
        :return:
        """
        pygame.key.set_repeat(int(1000 / self.settings.fps))

        self.sound_manager.play_music()

        self.game_state = GameState.PLAYING

    def set_dead_state(self):
        """
        sets the current state of the game to dead
        :return:
        """
        pygame.key.set_repeat(0)
        self.setup_death_menu()

        self.game_state = GameState.DEAD

    def setup_game_pads(self):
        """
        checks and sets up the game pads
        :return:
        """
        self.game_pads = []
        for i in range(pygame.joystick.get_count()):
            pad = pygame.joystick.Joystick(i)
            pad.init()
            self.game_pads.append(pad)

    def apply_settings(self):
        """
        applies current settings to the game
        :return:
        """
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

        if self.camera is not None:
            self.camera.screen_size = (self.screen.get_width(), self.screen.get_height())

        self.sound_manager.set_volume(self.settings.sfx_volume, self.settings.music_volume )

        self.setup_main_menu()
        self.setup_pause_menu()

    def set_window_icon(self):
        """
        Sets window icon for the game
        :return:
        """
        try:
            icon = pygame.image.load(resource_path("Map/Textures/icon.png"))
            pygame.display.set_icon(icon)
        except (pygame.error, FileNotFoundError) as e:
            print(f"Couldn't load window icon: {e}")

    def initialize(self):
        """
        Starts the game
        :return:
        """

        pygame.init()
        pygame.mixer.init()
        pygame.joystick.init()
        self.setup_game_pads()

        self.sound_manager = SoundManager()
        self.sound_manager.change_music("main_theme")

        self.settings = Settings.load_settings()
        self.apply_settings()

        self.set_window_icon()
        pygame.display.set_caption("Dungeon Crawler")

        self.camera = Camera((self.settings.screen_width, self.settings.screen_height))

        self.collision_handler = CollisionHandler(self)
        self.collision_handler.setup_collision_handlers()

        #self.setup_menus()
        self.set_main_menu_state()
        self.main_loop()

    ### Level loading
    def change_level(self, name, player_pos):
        """
        cleans current level then changes level to the level with provided name
        :param name:
        :param player_pos:
        :return:
        """
        self._cleanup_current_level()

        try:
            self.level = Level(name, self)
            self.player.body.position = (player_pos[0] * self.level.block_size, player_pos[1] * self.level.block_size)
            self.space.add(self.player.body, self.player.shape)
            self.save_game()
        except ValueError:
            print("error")

    def _cleanup_current_level(self):
        """
        Cleans everything from game storage and space to prepare to load new level
        :return:
        """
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
            except Exception as e:
                print(f"Warning: failed to fully clear physics space during cleanup.\n{e}")


    ### GAME LOOP ###
    def main_loop(self):
        """
        Main loop of the game, calls updates of game, measures time and calls menus based on game state
        :return:
        """

        self.is_running = True
        while self.is_running:

            self.dt = self.clock.tick(self.settings.fps) / 1000  # Delta time in seconds.

            events = pygame.event.get()


            for event in events:
                #print(event)
                if event.type == pygame.QUIT:
                    self.is_running = False
                elif ((event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (event.type == pygame.JOYBUTTONDOWN and event.button == 7) ) and self.game_state == GameState.PLAYING:
                    self.set_paused_state()
                elif event.type == pygame.JOYDEVICEADDED or event.type == pygame.JOYDEVICEREMOVED:
                    self.setup_game_pads()

            self.update_cursor_visibility(events)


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
        """
        takes pygame events and turns gamepad inputs into fake keyboard inputs to make gamepads work in menus
        :param events:
        :return:
        """
        safe_events = []
        for e in events:
            if e.type == pygame.JOYAXISMOTION:
                continue

            elif e.type == pygame.JOYHATMOTION:
                x, y = e.value
                if x == 1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_RIGHT, mod = gamepad_no_keybind_flag, scancode=79, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_RIGHT, mod=gamepad_no_keybind_flag, scancode=79,
                                           window=None))
                elif x == -1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_LEFT, mod = gamepad_no_keybind_flag, scancode=80, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_LEFT, mod=gamepad_no_keybind_flag, scancode=80,
                                           window=None))
                if y == 1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_UP, mod = gamepad_no_keybind_flag, scancode=82, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_UP, mod=gamepad_no_keybind_flag, scancode=82,
                                           window=None))
                elif y == -1:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='', key = pygame.K_DOWN, mod = gamepad_no_keybind_flag, scancode=81, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='', key=pygame.K_DOWN, mod=gamepad_no_keybind_flag, scancode=81,
                                           window=None))

            elif e.type == pygame.JOYBUTTONDOWN:
                if e.button == 0:
                    safe_events.append(pygame.event.Event(pygame.KEYDOWN, unicode='\r', mod = gamepad_no_keybind_flag, key = 13, scancode=40, window = None))
                    safe_events.append(
                        pygame.event.Event(pygame.KEYUP, unicode='\r', mod=gamepad_no_keybind_flag, key=13, scancode=40, window=None))
            else:
                safe_events.append(e)

        return safe_events


    def menu_update(self, menu, events):
        """
        performs update of the current opened menu
        :param menu:
        :param events:
        :return:
        """
        if menu.is_enabled():
            if self.frozen_frame is not None:
                self.screen.blit(self.frozen_frame, (0, 0))
                self.screen.blit(self.pause_overlay, (0, 0))

            menu.get_current().update(self.filter_events(events) )
            menu.draw(self.screen)

    def game_update(self):
        """
        Performs update for pymunk engine, calls for updates of all entities, updates camera and renders screen
        :return:
        """
        # run physics engine with higher number of reps / sec to prevent object phasing
        self.accumulator += self.dt
        step_time = self.step_time_mult / self.settings.fps
        while self.accumulator >= step_time:
            self._snapshot_positions()      # remember state before this step for interpolation
            self.space.step(step_time)
            self.accumulator -= step_time

        # fraction into the next physics step; used to interpolate rendered positions
        self.alpha = self.accumulator / step_time

        self.gather_input()

        # Update player
        self.player.update(self)

        if self.player.body.position.y >= self.level.size_px[1] + self.level.block_size:
            self.player.die()

        # Update collectables
        for shape in self.collectables_to_remove:
            shape.sprite.collect(self.player,self.space,self.collectables)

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

        #Perform level change
        if self.change_level_stats is not None:
            self.change_level(self.change_level_stats[0], self.change_level_stats[1])
            self.change_level_stats = None

    def gather_input(self):
        """
        gathers current input states for both keyboard and gamepads to create uniform InputState class for player behavior
        :return:
        """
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

    def update_cursor_visibility(self, events):
        mouse_active = any(e.type in (
            pygame.MOUSEMOTION,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP
        ) for e in events)

        if mouse_active:
            self.mouse_last_active = pygame.time.get_ticks() / 1000

        mouse_present = (pygame.time.get_ticks() / 1000 - self.mouse_last_active) < self.mouse_timeout
        set_system_cursor_visible(mouse_present)

    def _snapshot_positions(self):
        """
        stores the pre-step position of every moving sprite for render interpolation ( prevents jittering )
        """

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

    def has_line_of_sight(self, enemy) -> bool:
        wall_only = pymunk.ShapeFilter(mask=CollisionTypes.TILE.value)
        hit = self.space.segment_query_first(
            enemy.body.position, self.player.body.position, 0, wall_only
        )
        return hit is None

    ### SAVING GAME ###

    def load_game(self, path):
        """
        loads the last saved state of the current save file
        :param path:
        :return:
        """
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
                self.player = Player((32, 96), self)
                self.level = Level("level0", self)
        else:
            self.player = Player((32, 96), self)
            self.level = Level("level0", self)

        self.set_playing_state()

    def save_game(self):
        """
        saves the current state of the game into current save file
        :return:
        """
        save_file_data = {
            "level_name" : self.level.name,
            "player_data" : self.player.to_dict()
        }

        with open(self.save_file_path, 'w') as f:
            json.dump(save_file_data, f, indent=4)