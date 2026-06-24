import pygame

from paths import user_data_path, resource_path

sounds_path = resource_path('Sounds/Sounds_data')
sounds_file_format = '.wav'
music_file_format = '.ogg'

sounds_list = ['attack', 'coin_pickup', 'take_damage', 'death']

class SoundManager:
    """
    Holds sound files for easy access and playing
    """
    def __init__(self, music_volume: float = 0.5, sfx_volume: float = 0.5):
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_volume: float = music_volume
        self._sfx_volume: float = sfx_volume

        for name in sounds_list:
            try:
                self._sounds[name] = pygame.mixer.Sound(f'{sounds_path}/{name}{sounds_file_format}')
            except FileNotFoundError as e:
                print(f'Sound {name} not found:\n{e}')

    def change_music(self, name: str):
        """
        changes currently playing music
        :param name:
        :return:
        """
        try:
            pygame.mixer.music.load(f'{sounds_path}/{name}{music_file_format}')
        except FileNotFoundError as e:
            print(f'Music {name} not found:\n{e}')
        pygame.mixer.music.play(-1)
        pygame.mixer.music.pause()


    def play_music(self):
        """
        unpauses currently playing music
        :return:
        """
        pygame.mixer.music.unpause()

    def pause_music(self):
        """
        pauses currently playing music
        :return:
        """
        pygame.mixer.music.pause()

    def play_sound(self, name: str):
        """
        plays a sound file
        :param name:
        :return:
        """
        if name in self._sounds:
            self._sounds[name].play()

    def set_volume(self, sfx_volume: float, music_volume: float):
        """
        sets volume of played sound files
        :param sfx_volume:
        :param music_volume:
        :return:
        """
        self._music_volume = music_volume
        self._sfx_volume = sfx_volume

        pygame.mixer.music.set_volume(music_volume)
        for sound in self._sounds.values():
            sound.set_volume(sfx_volume)