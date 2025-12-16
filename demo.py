#!/usr/bin/env python3

from player import BotPlayer, Difficulty
from game import SpadesGame
from ui import GameUI


def run_demo_game():
    """
    Run a quick demo game with all bots.

    Returns:
        None
    """
    players = [
        BotPlayer("Bot North", 0, Difficulty.HARD),
        BotPlayer("Bot East", 1, Difficulty.MEDIUM),
        BotPlayer("Bot South", 2, Difficulty.HARD),
        BotPlayer("Bot West", 3, Difficulty.EASY)
    ]

    game = SpadesGame(players, winning_score=100)
    ui = GameUI(game)

    ui.show_title()
    ui.show_message("Starting demo game with 4 bots...", "green")
    ui.pause(2)

    rounds_played = 0
    while game.get_winner() is None and rounds_played < 10:
        game.start_new_round()
        game.collect_bids()

        ui.display_game_state()
        ui.show_message(f"Round {game.round_number} - Bids collected", "yellow")
        ui.pause(1)

        lead_position = (game.dealer_position + 1) % 4

        for trick_num in range(13):
            lead_position = game.play_trick(lead_position)

        game.apply_round_score()
        ui.show_round_results()
        game.advance_dealer()

        rounds_played += 1

    winner = game.get_winner()
    if winner:
        ui.show_game_over(winner)


if __name__ == "__main__":
    run_demo_game()
