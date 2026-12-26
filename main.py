"""
main.py
Entry point for FLAPPY BIRD - SKY ADVENTURE.

Run normally:
    python main.py

Optional CLI flags:
    python main.py --no-audio            Launch with audio disabled
    python main.py --generate-assets     Regenerate synthesized audio & icon assets
    python main.py --capture-screenshots Capture genuine screenshots of all screens
"""

import sys


def run_cli() -> None:
    """Parse optional command-line flags and launch the game cleanly."""
    args = set(sys.argv[1:])

    if "--generate-assets" in args:
        from assets_generator import generate_app_icon, generate_sounds

        sounds = generate_sounds()
        icon = generate_app_icon()
        print(f"Generated {len(sounds)} sound files and icon: {icon}")
        return

    if "--capture-screenshots" in args:
        from capture_screenshots import capture_all_screenshots

        saved = capture_all_screenshots()
        print(f"Captured {len(saved)} screenshots:")
        for path in saved:
            print(f"  - {path}")
        return

    from game import FlappyBirdGame

    disable_audio = "--no-audio" in args
    print("Starting FLAPPY BIRD - SKY ADVENTURE...")
    print("Controls: SPACE / UP / W / Click to flap | P / ESC pause | R restart | M mute")
    game = FlappyBirdGame(disable_audio=disable_audio)
    game.run()


if __name__ == "__main__":
    run_cli()
