"""
stats.py
Simple NumPy module for analyzing the player's score history.

Demonstrates:
- NumPy arrays (np.array, np.mean, np.median, np.std, np.max, np.min, np.sum)
- Functions, Conditional Statements, Strings, and Dictionaries
"""

import numpy as np


def analyze_score_history(score_history, latest_score=None):
    """
    Calculate simple statistics from the player's saved score list using NumPy.

    Returns a dictionary used by the Game Over screen.
    """
    if not score_history:
        return {
            "games": 0,
            "mean": 0.0,
            "median": 0.0,
            "std": 0.0,
            "best": 0,
            "minimum": 0,
            "recent_avg": 0.0,
            "percentile": 0.0,
            "trend_label": "No Data",
            "consistency": 100.0,
        }

    # Convert the Python list into a NumPy array of numbers
    scores = np.array(score_history, dtype=float)
    count = int(scores.size)

    # Basic built-in NumPy statistics
    mean_val = float(np.mean(scores))
    median_val = float(np.median(scores))
    std_val = float(np.std(scores))
    best_val = int(np.max(scores))
    min_val = int(np.min(scores))

    # Average of the last 5 games (or fewer if less than 5 played)
    window = min(5, count)
    recent_avg = float(np.mean(scores[-window:]))

    # Percentile: what % of past games were <= target score
    target = float(latest_score if latest_score is not None else scores[-1])
    percentile = float(np.sum(scores <= target) / count * 100.0)

    # Simple trend check using averages (no empty slices!)
    # Fewer than 3 games -> always show "Warming Up"
    if count < 3:
        trend_label = "Warming Up"
    else:
        recent_scores = scores[-10:]
        mid = recent_scores.size // 2
        earlier_avg = float(np.mean(recent_scores[:mid]))
        later_avg = float(np.mean(recent_scores[mid:]))
        diff = later_avg - earlier_avg
        if diff >= 1.0:
            trend_label = "Improving"
        elif diff <= -1.0:
            trend_label = "Cooling Off"
        else:
            trend_label = "Steady"

    # Consistency score (higher % means runs stay close to your average)
    if mean_val > 0.0:
        variation = min(1.0, std_val / mean_val)
        consistency = round((1.0 - variation) * 100.0, 1)
    else:
        consistency = 100.0

    return {
        "games": count,
        "mean": round(mean_val, 2),
        "median": round(median_val, 2),
        "std": round(std_val, 2),
        "best": best_val,
        "minimum": min_val,
        "recent_avg": round(recent_avg, 2),
        "percentile": round(percentile, 1),
        "trend_label": trend_label,
        "consistency": consistency,
    }
