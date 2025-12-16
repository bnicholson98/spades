#!/usr/bin/env python3

from rich.console import Console
from src.game_controller import GameController


def main():
    """
    Main entry point for the Spades game.
    """
    console = Console()
    controller = GameController(console)
    controller.run()


if __name__ == "__main__":
    main()
