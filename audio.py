"""
audio.py
Safe audio & background music controller with graceful fallback if
audio hardware or optional sound files are missing.

Demonstrates:
- Dictionaries (sound effect registry mapping logical names to Sound objects)
- File Handling (loading .wav assets from assets/sounds/)
- Conditional Statements & Exception Handling (never crashes without audio)
"""

from pathlib import Path

import pygame

from settings import SOUNDS_DIR


class AudioManager:
    """Loads and plays sound effects and background music safely."""

    SOUND_FILES: dict[str, str] = {
        "jump": "jump.wav",
        "score": "score.wav",
        "star": "star.wav",
        "levelup": "levelup.wav",
        "hit": "hit.wav",
        "gameover": "gameover.wav",
        "click": "click.wav",
    }
    MUSIC_FILE: str = "sky_theme.wav"

    def __init__(
        self,
        sound_enabled: bool = True,
        music_enabled: bool = True,
        volume: float = 0.70,
        disable_audio: bool = False,
        sounds_dir: Path = SOUNDS_DIR,
    ) -> None:
        self.sounds_dir = sounds_dir
        self.sound_enabled = sound_enabled
        self.music_enabled = music_enabled
        self.volume = max(0.0, min(1.0, float(volume)))
        self.available = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_loaded = False

        if disable_audio:
            return

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.available = True
            self._load_all()
        except pygame.error:
            self.available = False

    def _load_all(self) -> None:
        for key, filename in self.SOUND_FILES.items():
            path = self.sounds_dir / filename
            if path.exists():
                try:
                    snd = pygame.mixer.Sound(str(path))
                    snd.set_volume(self.volume)
                    self.sounds[key] = snd
                except pygame.error:
                    pass

        music_path = self.sounds_dir / self.MUSIC_FILE
        if music_path.exists():
            try:
                pygame.mixer.music.load(str(music_path))
                pygame.mixer.music.set_volume(self.volume * 0.42)
                self._music_loaded = True
            except pygame.error:
                self._music_loaded = False

    def play(self, sound_name: str) -> None:
        """Play a named sound effect if enabled and available."""
        if not self.available or not self.sound_enabled:
            return
        snd = self.sounds.get(sound_name)
        if snd is not None:
            try:
                snd.play()
            except pygame.error:
                pass

    def apply_settings(self, sound_enabled: bool, music_enabled: bool, volume: float) -> None:
        self.sound_enabled = sound_enabled
        self.music_enabled = music_enabled
        self.volume = max(0.0, min(1.0, float(volume)))
        if not self.available:
            return
        for snd in self.sounds.values():
            snd.set_volume(self.volume)
        if self._music_loaded:
            try:
                pygame.mixer.music.set_volume(self.volume * 0.42)
                if self.music_enabled:
                    if not pygame.mixer.music.get_busy():
                        pygame.mixer.music.play(loops=-1)
                    else:
                        pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.pause()
            except pygame.error:
                pass

    def start_music(self) -> None:
        if not self.available or not self._music_loaded or not self.music_enabled:
            return
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.set_volume(self.volume * 0.42)
                pygame.mixer.music.play(loops=-1)
        except pygame.error:
            pass

    def pause_music(self) -> None:
        if not self.available or not self._music_loaded:
            return
        try:
            pygame.mixer.music.pause()
        except pygame.error:
            pass

    def resume_music(self) -> None:
        if not self.available or not self._music_loaded or not self.music_enabled:
            return
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play(loops=-1)
        except pygame.error:
            pass
