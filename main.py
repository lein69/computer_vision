"""
Holy Knight vs Vampires - Hand Gesture Controlled Game
Computer Vision Course Project

Main entry point for the game.
Run this file to start the game.

Story:
You are a Holy Knight on a sacred mission to destroy the vampire horde.
Armored in blessed steel and wielding a consecrated blade,
stand against the darkness that threatens the realm!

Controls:
- Hand gestures for movement and actions
- P: Pause/Resume
- C: Toggle camera preview
- ESC: Quit
- R: Restart (when game over)

Hand Gestures:
- Open palm (4-5 fingers): Move knight
- Point (1 finger): Aim/shoot direction
- Fist (0 fingers): Activate holy shield
- Peace sign (2 fingers): Pause game
"""

import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.game import Game


def main():
    """Main function to start the game."""
    print("=" * 60)
    print("VAMPIRE SURVIVORS - Hand Gesture Control")
    print("Computer Vision Course Project")
    print("=" * 60)
    print("\nStarting game...")
    print("\nControls:")
    print("  - Open palm (4-5 fingers): Move")
    print("  - Point (1 finger): Aim direction")
    print("  - Fist (0 fingers): Shield")
    print("  - Peace sign (2 fingers): Pause game")
    print("\nKeyboard:")
    print("  - P: Pause/Resume")
    print("  - C: Toggle camera preview")
    print("  - ESC: Quit")
    print("  - R: Restart (when game over)")
    print("\n" + "=" * 60)

    try:
        # Create and run game
        game = Game(screen_width=1280, screen_height=720)
        game.run()

    except Exception as e:
        print(f"\nError occurred: {e}")
        print("Make sure you have installed all requirements:")
        print("  pip install -r requirements.txt")
        print("\nAlso ensure your webcam is connected and working.")

    finally:
        print("\nBattle ended. Thanks for playing!")


if __name__ == "__main__":
    main()
