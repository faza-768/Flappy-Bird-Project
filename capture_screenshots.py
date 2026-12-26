"""
capture_screenshots.py
Renders and saves genuine screenshots directly from the real FlappyBirdGame
Pygame engine (using an offscreen surface so it works cleanly on any machine,
including headless environments).

Note: best_score is set independently for every screenshot in memory only
(data/highscore.json on disk is NEVER modified).
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from settings import SCREENSHOTS_DIR


def capture_all_screenshots(output_dir=SCREENSHOTS_DIR):
    """Drive the real FlappyBirdGame renderer and save PNG screenshots."""
    from game import FlappyBirdGame

    output_dir.mkdir(parents=True, exist_ok=True)
    saved = []

    game = FlappyBirdGame(disable_audio=True, headless=True)

    # 1. Main Menu (Best Score shown independently as 14)
    game.set_state("MENU")
    game.background.set_level_theme(1)
    game.bird.reset()
    game.score_manager.data["best_score"] = 14
    game.update(0.25)
    game.render()
    p1 = output_dir / "01_main_menu.png"
    pygame.image.save(game.screen, str(p1))
    saved.append(p1)

    # 2. Active Gameplay (Morning Sky: Score 7, Best 14)
    game.start_new_run()
    game.effects.transition_alpha = 0.0
    game.set_state("PLAYING")
    game.pipes.pipes.clear()
    game.pipes.spawn_pipe(level=1, x=505, force_star=True)
    game.pipes.spawn_pipe(level=1, x=755, force_star=False)
    game.pipes.pipes[0].gap_center_y = 265
    game.pipes.pipes[1].gap_center_y = 225
    game.bird.x = 240
    game.bird.y = 250
    game.bird.vy = -165
    game.bird.angle = 14
    game.bird.wing_phase = 0.8
    game.score_manager.current_score = 7
    game.score_manager.data["best_score"] = 14
    game.score_manager.stars_collected = 2
    game.score_manager.level = 2
    game.effects.emit_flap(game.bird.x, game.bird.y)
    game.effects.emit_score(game.bird.x + 12, game.bird.y - 24, 7)
    game.update(0.05)
    game.effects.transition_alpha = 0.0
    game.render()
    p2 = output_dir / "02_gameplay.png"
    pygame.image.save(game.screen, str(p2))
    saved.append(p2)

    # 3. Gameplay - Golden Horizon sunset theme (Score 16, Best 16)
    game.background.set_level_theme(3)
    game.background.theme_blend_t = 1.0
    game.score_manager.current_score = 16
    game.score_manager.data["best_score"] = 16
    game.score_manager.level = 3
    game.score_manager.stars_collected = 4
    game.update(0.04)
    game.effects.transition_alpha = 0.0
    game.render()
    p3 = output_dir / "03_gameplay_sunset.png"
    pygame.image.save(game.screen, str(p3))
    saved.append(p3)

    # 4. Pause Menu (Score 7, Best 14)
    game.background.set_level_theme(1)
    game.background.theme_blend_t = 1.0
    game.score_manager.current_score = 7
    game.score_manager.data["best_score"] = 14
    game.score_manager.level = 2
    game.score_manager.stars_collected = 2
    game.set_state("PAUSED")
    game.effects.transition_alpha = 0.0
    game.update(0.05)
    game.render()
    p4 = output_dir / "04_pause_menu.png"
    pygame.image.save(game.screen, str(p4))
    saved.append(p4)

    # 5. Game Over screen (NEW BEST demo: Score 14, Best 14 explicitly!)
    game.score_manager.current_score = 14
    game.score_manager.data["best_score"] = 14
    game.score_manager.level = 3
    game.score_manager.stars_collected = 3
    game.score_manager.is_new_best = True
    game.score_manager.newly_unlocked = ["Cloud Surfer"]
    game.latest_stats = {
        "games": 6,
        "mean": 8.5,
        "median": 8.0,
        "std": 3.4,
        "best": 14,
        "minimum": 3,
        "recent_avg": 9.6,
        "percentile": 100.0,
        "trend_label": "Improving",
        "consistency": 60.0,
    }
    game.set_state("GAME_OVER")
    game.gameover_anim_t = 1.0
    game.effects.clear()
    game.render()
    p5 = output_dir / "05_game_over.png"
    pygame.image.save(game.screen, str(p5))
    saved.append(p5)

    # 6. Settings Screen
    game.set_state("SETTINGS")
    game.return_to_state = "MENU"
    game.effects.clear()
    game.background.set_level_theme(1)
    game.background.theme_blend_t = 1.0
    game.status_banner = ""
    game.update(0.1)
    game.render()
    p6 = output_dir / "06_settings.png"
    pygame.image.save(game.screen, str(p6))
    saved.append(p6)

    # 7. Instructions Screen
    game.set_state("INSTRUCTIONS")
    game.update(0.1)
    game.render()
    p7 = output_dir / "07_instructions.png"
    pygame.image.save(game.screen, str(p7))
    saved.append(p7)

    pygame.quit()
    return saved


if __name__ == "__main__":
    paths = capture_all_screenshots()
    print(f"Saved {len(paths)} screenshots.")
