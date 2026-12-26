"""
settings.py
Central configuration module for FLAPPY BIRD - SKY ADVENTURE.

Demonstrates:
- Variables (constants for resolution, physics, timing, gameplay)
- Tuples (immutable screen size, RGB/RGBA color values, sky gradients, medals)
- Dictionaries (difficulty presets, bird skins, level themes, default configs)
- Sets (valid control keys and allowed configuration values)
- Strings (paths, titles, UI labels)
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths and Project Directories (Strings + pathlib)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
FONTS_DIR = ASSETS_DIR / "fonts"
DATA_DIR = BASE_DIR / "data"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

HIGHSCORE_FILE = DATA_DIR / "highscore.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
ICON_FILE = IMAGES_DIR / "app_icon.png"

GAME_TITLE = "Flappy Bird - Sky Adventure"
GAME_SUBTITLE = "SKY ADVENTURE"
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
WINDOW_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
FPS = 60
MAX_DT = 0.05  # Cap frame delta time (dt) so physics stay stable

# World layout constants
GROUND_HEIGHT: int = 86
PLAYABLE_HEIGHT: int = SCREEN_HEIGHT - GROUND_HEIGHT
BIRD_START_X: int = 230
BIRD_START_Y: int = PLAYABLE_HEIGHT // 2
BIRD_RADIUS: int = 18

# Pipe dimensions
PIPE_WIDTH: int = 78
PIPE_CAP_WIDTH: int = 90
PIPE_CAP_HEIGHT: int = 30
PIPE_MIN_GAP_Y: int = 100
PIPE_MIN_MARGIN_BOTTOM: int = 90

# Difficulty level cap (used by recursive level calculator)
MAX_LEVEL: int = 8
MAX_HISTORY_LENGTH: int = 100
MAX_LEADERBOARD_ENTRIES: int = 10

# ---------------------------------------------------------------------------
# Color Palette (Immutable RGB / RGBA Tuples)
# ---------------------------------------------------------------------------
WHITE: tuple[int, int, int] = (255, 255, 255)
OFF_WHITE: tuple[int, int, int] = (248, 251, 255)
BLACK: tuple[int, int, int] = (20, 26, 36)
CREAM: tuple[int, int, int] = (255, 248, 224)
NAVY: tuple[int, int, int] = (22, 42, 74)
NAVY_SOFT: tuple[int, int, int] = (44, 72, 114)
SHADOW_RGBA: tuple[int, int, int, int] = (15, 30, 55, 85)

# UI accent colors
GOLD: tuple[int, int, int] = (255, 206, 54)
GOLD_LIGHT: tuple[int, int, int] = (255, 238, 148)
GOLD_DARK: tuple[int, int, int] = (204, 138, 18)
ORANGE: tuple[int, int, int] = (255, 142, 48)
CORAL: tuple[int, int, int] = (240, 86, 86)
CORAL_DARK: tuple[int, int, int] = (182, 48, 52)
SKY_BTN: tuple[int, int, int] = (62, 174, 248)
SKY_BTN_DARK: tuple[int, int, int] = (32, 118, 190)
GREEN_BTN: tuple[int, int, int] = (86, 206, 98)
GREEN_BTN_DARK: tuple[int, int, int] = (44, 148, 60)
PURPLE_BTN: tuple[int, int, int] = (146, 114, 242)
PURPLE_BTN_DARK: tuple[int, int, int] = (98, 70, 186)
GRAY_BTN: tuple[int, int, int] = (168, 182, 198)
GRAY_BTN_DARK: tuple[int, int, int] = (108, 124, 142)

# World & pipe colors
PIPE_BODY: tuple[int, int, int] = (74, 196, 78)
PIPE_HIGHLIGHT: tuple[int, int, int] = (146, 234, 126)
PIPE_SHADE: tuple[int, int, int] = (42, 140, 52)
PIPE_OUTLINE: tuple[int, int, int] = (26, 76, 36)

GRASS_TOP: tuple[int, int, int] = (118, 212, 74)
GRASS_HIGHLIGHT: tuple[int, int, int] = (164, 238, 108)
GRASS_SHADOW: tuple[int, int, int] = (70, 152, 48)
SOIL_LIGHT: tuple[int, int, int] = (224, 194, 134)
SOIL_MID: tuple[int, int, int] = (202, 166, 106)
SOIL_DARK: tuple[int, int, int] = (164, 128, 76)

# ---------------------------------------------------------------------------
# Sky Time-of-Day Themes (List of Dictionaries with RGB Tuples)
# Smoothly cycles as the player advances through Sky Adventure levels.
# ---------------------------------------------------------------------------
SKY_THEMES = [
    {
        "name": "Morning Breeze",
        "sky_top": (64, 168, 246),
        "sky_mid": (132, 212, 255),
        "sky_bottom": (222, 245, 255),
        "mountain": (106, 166, 206),
        "hill_far": (88, 182, 114),
        "hill_near": (66, 162, 82),
        "stars": False,
    },
    {
        "name": "Sunlit Noon",
        "sky_top": (42, 144, 234),
        "sky_mid": (118, 198, 252),
        "sky_bottom": (244, 248, 224),
        "mountain": (98, 158, 198),
        "hill_far": (78, 178, 106),
        "hill_near": (58, 158, 76),
        "stars": False,
    },
    {
        "name": "Golden Horizon",
        "sky_top": (94, 118, 204),
        "sky_mid": (236, 156, 126),
        "sky_bottom": (255, 228, 164),
        "mountain": (118, 106, 152),
        "hill_far": (86, 142, 92),
        "hill_near": (62, 120, 68),
        "stars": False,
    },
    {
        "name": "Starlight Dusk",
        "sky_top": (32, 46, 108),
        "sky_mid": (74, 88, 164),
        "sky_bottom": (184, 138, 176),
        "mountain": (54, 60, 108),
        "hill_far": (46, 104, 92),
        "hill_near": (34, 82, 72),
        "stars": True,
    },
]

# ---------------------------------------------------------------------------
# Bird Color Skins (Dictionary of Dictionaries)
# ---------------------------------------------------------------------------
BIRD_SKINS = {
    "Sunny Gold": {
        "body": (255, 208, 48),
        "belly": (255, 244, 184),
        "wing": (244, 158, 24),
        "outline": (106, 62, 12),
        "cheek": (255, 134, 118),
    },
    "Sky Blue": {
        "body": (72, 186, 255),
        "belly": (212, 242, 255),
        "wing": (34, 128, 212),
        "outline": (20, 56, 98),
        "cheek": (255, 154, 166),
    },
    "Coral Red": {
        "body": (246, 94, 88),
        "belly": (255, 214, 202),
        "wing": (196, 52, 54),
        "outline": (96, 26, 28),
        "cheek": (255, 198, 124),
    },
    "Emerald Mint": {
        "body": (74, 214, 146),
        "belly": (214, 255, 232),
        "wing": (34, 158, 102),
        "outline": (20, 74, 48),
        "cheek": (255, 168, 148),
    },
}
BIRD_SKIN_ORDER: list[str] = list(BIRD_SKINS.keys())

# ---------------------------------------------------------------------------
# Difficulty Presets (Dictionary)
# ---------------------------------------------------------------------------
DIFFICULTY_PRESETS = {
    "Easy": {
        "gravity": 1020.0,
        "jump_velocity": -375.0,
        "pipe_speed": 185.0,
        "pipe_gap": 182,
        "spawn_interval": 1.85,
        "speed_step": 9.0,
        "gap_shrink": 3,
        "min_gap": 136,
        "max_speed": 290.0,
        "description": "Gentle speed and wide gaps",
    },
    "Normal": {
        "gravity": 1180.0,
        "jump_velocity": -410.0,
        "pipe_speed": 225.0,
        "pipe_gap": 160,
        "spawn_interval": 1.58,
        "speed_step": 12.0,
        "gap_shrink": 4,
        "min_gap": 118,
        "max_speed": 345.0,
        "description": "Balanced classic arcade feel",
    },
    "Hard": {
        "gravity": 1340.0,
        "jump_velocity": -438.0,
        "pipe_speed": 268.0,
        "pipe_gap": 142,
        "spawn_interval": 1.36,
        "speed_step": 15.0,
        "gap_shrink": 5,
        "min_gap": 104,
        "max_speed": 410.0,
        "description": "Fast pace for sky aces",
    },
}
DIFFICULTY_ORDER: list[str] = list(DIFFICULTY_PRESETS.keys())

# ---------------------------------------------------------------------------
# Medals & Achievements (Tuples + Dictionary)
# ---------------------------------------------------------------------------
MEDAL_TIERS = [
    (40, "Platinum", (190, 232, 255), (102, 162, 206)),
    (25, "Gold", (255, 214, 64), (196, 134, 18)),
    (12, "Silver", (222, 230, 240), (138, 152, 168)),
    (5, "Bronze", (224, 150, 88), (156, 86, 36)),
]

ACHIEVEMENT_DESCRIPTIONS = {
    "First Flight": "Score your very first point",
    "Sky Rookie": "Pass 5 pipes in a single run",
    "Cloud Surfer": "Pass 15 pipes in a single run",
    "Pipe Master": "Pass 30 pipes in a single run",
    "Star Hunter": "Collect 3 golden stars in one run",
    "Dedicated Pilot": "Play 5 complete games",
    "Night Flyer": "Reach Sky Level 4 (Starlight Dusk)",
}

# ---------------------------------------------------------------------------
# Valid Input Keys & Default Persistent Data (Sets + Dictionaries)
# ---------------------------------------------------------------------------
VALID_DIFFICULTIES = set(DIFFICULTY_ORDER)
VALID_BIRD_SKINS = set(BIRD_SKIN_ORDER)

DEFAULT_PLAYER_NAME = "Sky Pilot"

DEFAULT_SETTINGS = {
    "sound_enabled": True,
    "music_enabled": True,
    "volume": 0.70,
    "difficulty": "Normal",
    "bird_skin": "Sunny Gold",
    "show_particles": True,
    "player_name": DEFAULT_PLAYER_NAME,
}

DEFAULT_HIGHSCORE_DATA = {
    "best_score": 0,
    "best_player": DEFAULT_PLAYER_NAME,
    "total_games": 0,
    "total_pipes": 0,
    "total_stars": 0,
    "score_history": [],
    "leaderboard": [],
    "unlocked_achievements": [],
    "last_played": "",
}
