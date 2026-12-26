"""
score.py
Score tracking, medal assignment, achievement sets, recursive leaderboard
sorting, recursive level progression, and persistent high-score management.

Demonstrates:
- Sets (scored_pipe_ids prevents duplicate scoring; unlocked_achievements tracks milestones)
- Recursion (bounded recursive_merge_sort & calculate_level_recursive)
- Lists & Dictionaries (score history, leaderboard entries, stats summary)
- Tuples (medal tier records)
- Strings (formatted labels, timestamps, status messages)
- NumPy integration (delegates history analytics to stats.py)
- File Handling (persists data via storage.py)
"""

from datetime import datetime

from settings import (
    ACHIEVEMENT_DESCRIPTIONS,
    HIGHSCORE_FILE,
    MAX_HISTORY_LENGTH,
    MAX_LEADERBOARD_ENTRIES,
    MAX_LEVEL,
    MEDAL_TIERS,
)
from stats import analyze_score_history
from storage import load_highscore_data, sanitize_player_name, save_highscore_data


# ---------------------------------------------------------------------------
# Meaningful Bounded Recursive Functions (Syllabus Topic #10: Recursion)
# ---------------------------------------------------------------------------

def calculate_level_recursive(score, current_level=1, next_threshold=5, step_increase=2):
    """
    Recursively determine the player's Sky Adventure level from their score.

    Each level requires progressively more pipes:
      Level 1: 0-4   (threshold 5)
      Level 2: 5-11  (threshold 12 = 5 + 7)
      Level 3: 12-20 (threshold 21 = 12 + 9)
      ... up to MAX_LEVEL (base case stops recursion immediately).
    """
    if score < next_threshold or current_level >= MAX_LEVEL:
        return current_level
    increment = 5 + current_level * step_increase
    return calculate_level_recursive(
        score=score,
        current_level=current_level + 1,
        next_threshold=next_threshold + increment,
        step_increase=step_increase,
    )


def recursive_merge_sort(entries):
    """
    Recursively sort leaderboard dictionary entries in descending order
    by score (ties broken by stars collected).

    Base case: a list of 0 or 1 entries is already sorted.
    """
    if len(entries) <= 1:
        return list(entries)

    mid = len(entries) // 2
    left_sorted = recursive_merge_sort(entries[:mid])
    right_sorted = recursive_merge_sort(entries[mid:])
    return _merge_leaderboard_halves(left_sorted, right_sorted)


def _merge_leaderboard_halves(left, right):
    """Merge two descending-sorted leaderboard halves into one sorted list."""
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        left_key = (int(left[i].get("score", 0)), int(left[i].get("stars", 0)))
        right_key = (int(right[j].get("score", 0)), int(right[j].get("stars", 0)))
        if left_key >= right_key:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def get_medal_for_score(score):
    """Return (name, fill_color, rim_color) tuple for the earned medal, or None."""
    for threshold, name, fill_color, rim_color in MEDAL_TIERS:
        if score >= threshold:
            return (name, fill_color, rim_color)
    return None


class ScoreManager:
    """Keeps track of score, stars, level, achievements, and saved high scores."""

    def __init__(self, data_path=HIGHSCORE_FILE):
        self.data_path = data_path
        self.data = load_highscore_data(self.data_path)
        self.current_score = 0
        self.stars_collected = 0
        self.level = 1
        self.is_new_best = False
        # Set guarantees a single pipe can NEVER award points more than once
        self.scored_pipe_ids = set()
        # Persistent set of unlocked achievement names
        self.unlocked_achievements = set(self.data.get("unlocked_achievements", []))
        self.newly_unlocked = []

    def get_best_score(self):
        return int(self.data.get("best_score", 0))

    def get_best_player(self):
        return str(self.data.get("best_player", "Sky Pilot"))

    def get_total_games(self):
        return int(self.data.get("total_games", 0))

    def get_total_stars(self):
        return int(self.data.get("total_stars", 0))

    def get_score_history(self):
        return list(self.data.get("score_history", []))

    def get_leaderboard(self):
        return list(self.data.get("leaderboard", []))

    def reset_run(self) -> None:
        """Reset temporary state at the start of a new flight."""
        self.current_score = 0
        self.stars_collected = 0
        self.level = 1
        self.is_new_best = False
        self.scored_pipe_ids.clear()
        self.newly_unlocked.clear()

    def register_pipe_pass(self, pipe_id: int) -> tuple[bool, bool]:
        """
        Attempt to score passing a pipe.

        Returns:
            (scored, leveled_up) tuple of booleans.
        """
        if pipe_id in self.scored_pipe_ids:
            return (False, False)

        self.scored_pipe_ids.add(pipe_id)
        self.current_score += 1

        new_level = calculate_level_recursive(self.current_score)
        leveled_up = new_level > self.level
        self.level = new_level
        return (True, leveled_up)

    def collect_star(self) -> None:
        """Increment golden star counter for the current run."""
        self.stars_collected += 1

    def _evaluate_achievements(self) -> list[str]:
        """Check run milestones using Python set operations and return new unlocks."""
        earned_this_run: set[str] = set()
        if self.current_score >= 1:
            earned_this_run.add("First Flight")
        if self.current_score >= 5:
            earned_this_run.add("Sky Rookie")
        if self.current_score >= 15:
            earned_this_run.add("Cloud Surfer")
        if self.current_score >= 30:
            earned_this_run.add("Pipe Master")
        if self.stars_collected >= 3:
            earned_this_run.add("Star Hunter")
        if self.get_total_games() >= 5:
            earned_this_run.add("Dedicated Pilot")
        if self.level >= 4:
            earned_this_run.add("Night Flyer")

        # Set difference isolates only achievements never unlocked before
        freshly_unlocked = sorted(earned_this_run - self.unlocked_achievements)
        # Keep only recognized achievements
        valid_fresh = [name for name in freshly_unlocked if name in ACHIEVEMENT_DESCRIPTIONS]
        # Set union merges newly unlocked milestones into persistent set
        self.unlocked_achievements |= set(valid_fresh)
        return valid_fresh

    def finalize_run(self, player_name, difficulty):
        """Record the completed game, sort leaderboard recursively, and save to disk."""
        clean_name = sanitize_player_name(player_name)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        previous_best = self.get_best_score()
        self.is_new_best = self.current_score > previous_best and self.current_score > 0
        if self.current_score > previous_best:
            self.data["best_score"] = self.current_score
            self.data["best_player"] = clean_name

        self.data["total_games"] = self.get_total_games() + 1
        self.data["total_pipes"] = int(self.data.get("total_pipes", 0)) + self.current_score
        self.data["total_stars"] = self.get_total_stars() + self.stars_collected
        self.data["last_played"] = timestamp

        history = list(self.data.get("score_history", []))
        history.append(self.current_score)
        self.data["score_history"] = history[-MAX_HISTORY_LENGTH:]

        # Update leaderboard using our bounded recursive merge sort
        board = list(self.data.get("leaderboard", []))
        board.append(
            {
                "player": clean_name,
                "score": self.current_score,
                "stars": self.stars_collected,
                "difficulty": difficulty,
                "date": timestamp,
            }
        )
        self.data["leaderboard"] = recursive_merge_sort(board)[:MAX_LEADERBOARD_ENTRIES]

        self.newly_unlocked = self._evaluate_achievements()
        self.data["unlocked_achievements"] = sorted(self.unlocked_achievements)

        save_highscore_data(self.data, self.data_path)
        return self.get_statistics()

    def get_statistics(self):
        """Return NumPy-powered performance analytics for the player's history."""
        return analyze_score_history(self.get_score_history(), latest_score=self.current_score)

    def reset_all_data(self) -> None:
        """Clear saved high scores and history (used by Settings 'Reset Scores')."""
        self.data = {
            "best_score": 0,
            "best_player": "Sky Pilot",
            "total_games": 0,
            "total_pipes": 0,
            "total_stars": 0,
            "score_history": [],
            "leaderboard": [],
            "unlocked_achievements": [],
            "last_played": "",
        }
        self.unlocked_achievements.clear()
        self.reset_run()
        save_highscore_data(self.data, self.data_path)
