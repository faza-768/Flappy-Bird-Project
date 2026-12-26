"""
assets_generator.py
Generates original synthesized .wav audio assets (using NumPy vectorized math)
and an original cartoon bird app icon PNG inside assets/.

Running this once creates all optional audio/image files so the project ships
as a self-contained runnable package with zero copyright issues.
"""

import wave
from pathlib import Path

import numpy as np

from settings import ICON_FILE, IMAGES_DIR, SOUNDS_DIR

SAMPLE_RATE = 44100


def _save_wav(path: Path, samples: np.ndarray) -> None:
    """Clip float samples in [-1, 1] and write a 16-bit mono PCM .wav file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm.tobytes())


def _envelope(length: int, attack: float = 0.01, release: float = 0.08) -> np.ndarray:
    """Create a smooth attack/release amplitude envelope array."""
    env = np.ones(length, dtype=np.float64)
    a_samples = min(length, max(1, int(SAMPLE_RATE * attack)))
    r_samples = min(length, max(1, int(SAMPLE_RATE * release)))
    env[:a_samples] = np.linspace(0.0, 1.0, a_samples)
    env[-r_samples:] *= np.linspace(1.0, 0.0, r_samples)
    return env


def _tone(freq: float, duration: float, wave_type: str = "sine", volume: float = 0.4) -> np.ndarray:
    t = np.linspace(0.0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    if wave_type == "square":
        sig = np.sign(np.sin(2.0 * np.pi * freq * t)) * 0.55
    elif wave_type == "triangle":
        sig = (2.0 / np.pi) * np.arcsin(np.sin(2.0 * np.pi * freq * t))
    else:
        sig = np.sin(2.0 * np.pi * freq * t)
    return sig * _envelope(len(t), attack=0.008, release=min(0.06, duration * 0.45)) * volume


def generate_sounds(sounds_dir: Path = SOUNDS_DIR) -> list[Path]:
    """Generate all original game SFX and looping sky theme music."""
    sounds_dir.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    # 1. Jump / Flap: cheerful upward pitch chirp + subtle air puff
    dur = 0.14
    t = np.linspace(0.0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    freq_sweep = np.linspace(300.0, 690.0, len(t))
    phase = 2.0 * np.pi * np.cumsum(freq_sweep) / SAMPLE_RATE
    rng = np.random.default_rng(42)
    puff = rng.uniform(-1.0, 1.0, len(t)) * np.exp(-t * 28.0) * 0.12
    flap = (np.sin(phase) * 0.42 + puff) * _envelope(len(t), 0.006, 0.06)
    p = sounds_dir / "jump.wav"
    _save_wav(p, flap)
    created.append(p)

    # 2. Score: crisp arcade double-ding chime
    ding1 = _tone(880.0, 0.08, "triangle", 0.42)
    ding2 = _tone(1318.5, 0.18, "sine", 0.48)
    score_sfx = np.concatenate([ding1, ding2])
    p = sounds_dir / "score.wav"
    _save_wav(p, score_sfx)
    created.append(p)

    # 3. Star pickup: sparkling rising arpeggio
    notes = [784.0, 987.8, 1174.7, 1568.0]
    star_sfx = np.concatenate([_tone(n, 0.075, "triangle", 0.36) for n in notes])
    p = sounds_dir / "star.wav"
    _save_wav(p, star_sfx)
    created.append(p)

    # 4. Level Up fanfare
    fanfare = np.concatenate(
        [
            _tone(523.25, 0.09, "triangle", 0.38),
            _tone(659.25, 0.09, "triangle", 0.38),
            _tone(783.99, 0.09, "triangle", 0.40),
            _tone(1046.50, 0.28, "triangle", 0.44),
        ]
    )
    p = sounds_dir / "levelup.wav"
    _save_wav(p, fanfare)
    created.append(p)

    # 5. Hit / Collision: punchy descending thump + soft noise crunch
    dur = 0.26
    t = np.linspace(0.0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    sweep = np.linspace(210.0, 52.0, len(t))
    phase = 2.0 * np.pi * np.cumsum(sweep) / SAMPLE_RATE
    crunch = rng.uniform(-1.0, 1.0, len(t)) * np.exp(-t * 16.0) * 0.35
    hit = (np.sin(phase) * 0.55 * np.exp(-t * 10.0) + crunch) * _envelope(len(t), 0.004, 0.08)
    p = sounds_dir / "hit.wav"
    _save_wav(p, hit)
    created.append(p)

    # 6. Game Over jingle: playful descending cartoon cadence
    go_notes = [(523.25, 0.14), (466.16, 0.14), (415.30, 0.16), (329.63, 0.36)]
    gameover = np.concatenate([_tone(f, d, "triangle", 0.34) for f, d in go_notes])
    p = sounds_dir / "gameover.wav"
    _save_wav(p, gameover)
    created.append(p)

    # 7. UI Click: crisp short woodblock pop
    click = _tone(740.0, 0.045, "sine", 0.32)
    p = sounds_dir / "click.wav"
    _save_wav(p, click)
    created.append(p)

    # 8. Background Music (loopable cheerful 8-second sky marimba melody)
    bpm = 128.0
    beat = 60.0 / bpm
    melody = [
        # Bar 1 (C major)
        (523.25, 0.5), (659.25, 0.5), (783.99, 0.5), (659.25, 0.5),
        (880.00, 0.5), (783.99, 0.5), (659.25, 1.0),
        # Bar 2 (G major)
        (587.33, 0.5), (783.99, 0.5), (987.77, 0.5), (783.99, 0.5),
        (880.00, 0.5), (698.46, 0.5), (587.33, 1.0),
        # Bar 3 (A minor -> F major)
        (523.25, 0.5), (659.25, 0.5), (880.00, 0.5), (659.25, 0.5),
        (698.46, 0.5), (880.00, 0.5), (1046.50, 1.0),
        # Bar 4 (G7 -> C resolution)
        (987.77, 0.5), (880.00, 0.5), (783.99, 0.5), (659.25, 0.5),
        (587.33, 0.5), (659.25, 0.5), (523.25, 1.0),
    ]
    bass_notes = [
        (130.81, 4.0),
        (196.00, 4.0),
        (220.00, 2.0), (174.61, 2.0),
        (196.00, 2.0), (130.81, 2.0),
    ]
    lead_track = np.concatenate(
        [_tone(freq, beats * beat, "triangle", 0.20) for freq, beats in melody]
    )
    bass_track = np.concatenate(
        [_tone(freq, beats * beat, "sine", 0.14) for freq, beats in bass_notes]
    )
    total_len = min(len(lead_track), len(bass_track))
    bgm = lead_track[:total_len] + bass_track[:total_len]
    # Gentle fade in/out at loop boundary to avoid clicks
    bgm *= _envelope(total_len, attack=0.04, release=0.05)
    p = sounds_dir / "sky_theme.wav"
    _save_wav(p, bgm)
    created.append(p)

    return created


def generate_app_icon(icon_path: Path = ICON_FILE) -> Path:
    """Create a charming cartoon bird window icon PNG using Pygame primitives."""
    import pygame

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    size = 128
    surf = pygame.Surface((size, size), pygame.SRCALPHA)

    # Rounded sky badge background
    pygame.draw.rect(surf, (46, 152, 240), (4, 4, 120, 120), border_radius=28)
    pygame.draw.rect(surf, (255, 255, 255), (4, 4, 120, 120), 6, border_radius=28)
    # Soft clouds at bottom
    pygame.draw.circle(surf, (238, 248, 255), (34, 102), 20)
    pygame.draw.circle(surf, (238, 248, 255), (66, 106), 24)
    pygame.draw.circle(surf, (238, 248, 255), (96, 102), 18)

    # Cute Sunny Gold bird
    cx, cy = 62, 62
    pygame.draw.ellipse(surf, (106, 62, 12), (cx - 34, cy - 28, 68, 56))
    pygame.draw.ellipse(surf, (255, 208, 48), (cx - 30, cy - 24, 60, 48))
    pygame.draw.ellipse(surf, (255, 244, 184), (cx - 18, cy + 2, 40, 20))
    pygame.draw.ellipse(surf, (244, 158, 24), (cx - 26, cy - 2, 34, 22))
    pygame.draw.ellipse(surf, (106, 62, 12), (cx - 26, cy - 2, 34, 22), 3)
    # Beak
    pygame.draw.polygon(surf, (255, 148, 32), [(cx + 22, cy - 4), (cx + 46, cy + 4), (cx + 22, cy + 12)])
    pygame.draw.polygon(surf, (106, 62, 12), [(cx + 22, cy - 4), (cx + 46, cy + 4), (cx + 22, cy + 12)], 3)
    # Eye
    pygame.draw.circle(surf, (255, 255, 255), (cx + 12, cy - 8), 11)
    pygame.draw.circle(surf, (106, 62, 12), (cx + 12, cy - 8), 11, 3)
    pygame.draw.circle(surf, (24, 30, 42), (cx + 15, cy - 8), 5)
    pygame.draw.circle(surf, (255, 255, 255), (cx + 17, cy - 10), 2)

    pygame.image.save(surf, str(icon_path))
    return icon_path


def ensure_assets() -> None:
    """Create any missing generated audio/icon assets cleanly."""
    required_wavs = (
        "jump.wav",
        "score.wav",
        "star.wav",
        "levelup.wav",
        "hit.wav",
        "gameover.wav",
        "click.wav",
        "sky_theme.wav",
    )
    if any(not (SOUNDS_DIR / name).exists() for name in required_wavs):
        generate_sounds()
    if not ICON_FILE.exists():
        generate_app_icon()


if __name__ == "__main__":
    sound_files = generate_sounds()
    icon = generate_app_icon()
    print(f"Generated {len(sound_files)} audio files and icon at {icon}")
