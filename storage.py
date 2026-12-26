"""
storage.py
Safe JSON file-handling module for persistent settings and high-score data.

Demonstrates:
- File Handling (creating directories, reading/writing JSON safely, recovery)
- Strings (sanitizing player names, validating string values)
- Dictionaries (default schemas and validated output dicts)
- Conditional Statements & Loops (validating every loaded field)
- Sets (membership checks against allowed options)
"""

import copy
import json

from settings import (
    DATA_DIR,
    DEFAULT_HIGHSCORE_DATA,
    DEFAULT_PLAYER_NAME,
    DEFAULT_SETTINGS,
    HIGHSCORE_FILE,
    MAX_HISTORY_LENGTH,
    MAX_LEADERBOARD_ENTRIES,
    SETTINGS_FILE,
    VALID_BIRD_SKINS,
    VALID_DIFFICULTIES,
)


def ensure_data_directory(directory=DATA_DIR):
    """Create the persistent data directory if it does not already exist."""
    directory.mkdir(parents=True, exist_ok=True)


def sanitize_player_name(raw_name):
    """Clean and format a player name string safely."""
    if not isinstance(raw_name, str):
        return DEFAULT_PLAYER_NAME
    # Keep printable alphanumeric characters, spaces, hyphens, and underscores
    cleaned_chars = [
        ch for ch in raw_name.strip() if ch.isalnum() or ch in {" ", "-", "_"}
    ]
    cleaned = "".join(cleaned_chars).strip()
    # Collapse repeated internal spaces
    cleaned = " ".join(cleaned.split())
    if not cleaned:
        return DEFAULT_PLAYER_NAME
    return cleaned[:18]


def _read_json_file(file_path):
    """Read a JSON file and return its dict content, or None on error."""
    if not file_path.exists():
        return None
    try:
        with file_path.open("r", encoding="utf-8") as file_obj:
            loaded = json.load(file_obj)
        return loaded if isinstance(loaded, dict) else None
    except (OSError, json.JSONDecodeError, ValueError, TypeError):
        return None


def _write_json_file(file_path, data):
    """Write a dictionary cleanly to a JSON file using a safe temp file swap."""
    ensure_data_directory(file_path.parent)
    temp_path = file_path.with_suffix(file_path.suffix + ".tmp")
    try:
        with temp_path.open("w", encoding="utf-8") as file_obj:
            json.dump(data, file_obj, indent=4, ensure_ascii=False)
        temp_path.replace(file_path)
        return True
    except (OSError, TypeError, ValueError):
        if temp_path.exists():
            try:
                temp_path.unlink()
            except OSError:
                pass
        return False


def validate_settings(raw):
    """Return a clean settings dictionary, repairing any invalid/missing keys."""
    validated = copy.deepcopy(DEFAULT_SETTINGS)
    if not isinstance(raw, dict):
        return validated

    if isinstance(raw.get("sound_enabled"), bool):
        validated["sound_enabled"] = raw["sound_enabled"]
    if isinstance(raw.get("music_enabled"), bool):
        validated["music_enabled"] = raw["music_enabled"]
    if isinstance(raw.get("show_particles"), bool):
        validated["show_particles"] = raw["show_particles"]

    volume = raw.get("volume")
    if isinstance(volume, (int, float)) and not isinstance(volume, bool):
        validated["volume"] = round(max(0.0, min(1.0, float(volume))), 2)

    difficulty = raw.get("difficulty")
    if isinstance(difficulty, str) and difficulty in VALID_DIFFICULTIES:
        validated["difficulty"] = difficulty

    bird_skin = raw.get("bird_skin")
    if isinstance(bird_skin, str) and bird_skin in VALID_BIRD_SKINS:
        validated["bird_skin"] = bird_skin

    validated["player_name"] = sanitize_player_name(raw.get("player_name"))
    return validated


def load_settings(file_path=SETTINGS_FILE):
    """Load settings from JSON, creating a clean file if missing or corrupted."""
    raw = _read_json_file(file_path)
    validated = validate_settings(raw)
    if raw is None or raw != validated:
        save_settings(validated, file_path)
    return validated


def save_settings(settings_data, file_path=SETTINGS_FILE):
    """Validate and save settings to disk."""
    validated = validate_settings(settings_data)
    return _write_json_file(file_path, validated)


def _safe_non_negative_int(value, default=0):
    """Convert a JSON value to a non-negative integer safely."""
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)) and value >= 0:
        return int(value)
    return default


def validate_highscore_data(raw):
    """Validate loaded high-score JSON data and repair corrupted entries."""
    validated = copy.deepcopy(DEFAULT_HIGHSCORE_DATA)
    if not isinstance(raw, dict):
        return validated

    validated["best_score"] = _safe_non_negative_int(raw.get("best_score"))
    validated["best_player"] = sanitize_player_name(raw.get("best_player"))
    validated["total_games"] = _safe_non_negative_int(raw.get("total_games"))
    validated["total_pipes"] = _safe_non_negative_int(raw.get("total_pipes"))
    validated["total_stars"] = _safe_non_negative_int(raw.get("total_stars"))

    raw_history = raw.get("score_history", [])
    clean_history = []
    if isinstance(raw_history, list):
        for item in raw_history:
            if isinstance(item, (int, float)) and not isinstance(item, bool) and item >= 0:
                clean_history.append(int(item))
    validated["score_history"] = clean_history[-MAX_HISTORY_LENGTH:]

    raw_board = raw.get("leaderboard", [])
    clean_board = []
    if isinstance(raw_board, list):
        for entry in raw_board:
            if isinstance(entry, dict):
                score_val = _safe_non_negative_int(entry.get("score"), -1)
                if score_val >= 0:
                    clean_board.append(
                        {
                            "player": sanitize_player_name(entry.get("player")),
                            "score": score_val,
                            "stars": _safe_non_negative_int(entry.get("stars")),
                            "difficulty": (
                                entry["difficulty"]
                                if entry.get("difficulty") in VALID_DIFFICULTIES
                                else "Normal"
                            ),
                            "date": str(entry.get("date", ""))[:19],
                        }
                    )
    validated["leaderboard"] = clean_board[:MAX_LEADERBOARD_ENTRIES]

    raw_achievements = raw.get("unlocked_achievements", [])
    if isinstance(raw_achievements, list):
        unique_sorted = sorted({str(a) for a in raw_achievements if isinstance(a, str)})
        validated["unlocked_achievements"] = unique_sorted

    last_played = raw.get("last_played", "")
    validated["last_played"] = str(last_played)[:19] if isinstance(last_played, str) else ""

    # Ensure best_score matches history/leaderboard maxima if file was partially edited
    if validated["score_history"]:
        validated["best_score"] = max(validated["best_score"], max(validated["score_history"]))
    if validated["leaderboard"]:
        board_max = max(entry["score"] for entry in validated["leaderboard"])
        validated["best_score"] = max(validated["best_score"], board_max)

    return validated


def load_highscore_data(file_path=HIGHSCORE_FILE):
    """Load high-score JSON data, creating a fresh valid file when missing/corrupt."""
    raw = _read_json_file(file_path)
    validated = validate_highscore_data(raw)
    if raw is None or raw != validated:
        save_highscore_data(validated, file_path)
    return validated


def save_highscore_data(data, file_path=HIGHSCORE_FILE):
    """Validate and persist high-score data to disk."""
    validated = validate_highscore_data(data)
    return _write_json_file(file_path, validated)
