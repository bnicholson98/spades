#!/usr/bin/env python3

from typing import List
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box

from player import Player, HumanPlayer, BotPlayer, Difficulty
from game import SpadesGame
from ui import GameUI


def setup_players(console: Console) -> List[Player]:
    """
    Set up the 4 players for the game.

    Args:
        console: Rich console for display.

    Returns:
        List of 4 configured players.
    """
    console.clear()

    title = Text("Player Setup", style="bold cyan")
    panel = Panel(title, box=box.DOUBLE, style="cyan")
    console.print("\n")
    console.print(Align.center(panel))
    console.print("\n")

    players: List[Player] = []
    positions = ["North (Team 1)", "East (Team 2)", "South (Team 1)", "West (Team 2)"]

    for i in range(4):
        console.print(f"\n[bold yellow]Player {i + 1} - {positions[i]}[/bold yellow]")

        player_type = Prompt.ask(
            "Type",
            choices=["human", "bot"],
            default="bot",
            console=console
        )

        name = Prompt.ask("Name", default=f"Player {i + 1}", console=console)

        if player_type == "human":
            players.append(HumanPlayer(name, i))
        else:
            difficulty = Prompt.ask(
                "Difficulty",
                choices=["easy", "medium", "hard"],
                default="medium",
                console=console
            )
            players.append(BotPlayer(name, i, Difficulty(difficulty)))

    return players


def play_round(game: SpadesGame, ui: GameUI) -> None:
    """
    Play a single round of Spades.

    Args:
        game: SpadesGame instance.
        ui: GameUI instance.

    Returns:
        None
    """
    game.start_new_round()

    ui.display_game_state()
    ui.pause(1)

    collect_bids_with_ui(game, ui)

    lead_position = (game.dealer_position + 1) % 4

    for trick_num in range(13):
        lead_position = play_trick_with_ui(game, ui, lead_position)
        ui.show_trick_result(game.players[lead_position])

    game.apply_round_score()
    ui.show_round_results()
    game.advance_dealer()


def collect_bids_with_ui(game: SpadesGame, ui: GameUI) -> None:
    """
    Collect bids from all players with UI.

    Args:
        game: SpadesGame instance.
        ui: GameUI instance.

    Returns:
        None
    """
    current_bids = [None, None, None, None]
    start_position = (game.dealer_position + 1) % 4

    for i in range(4):
        position = (start_position + i) % 4
        player = game.players[position]

        if isinstance(player, HumanPlayer):
            ui.display_game_state(player)
            bid = ui.prompt_bid(player, current_bids)
        else:
            bid = player.make_bid(current_bids)
            ui.display_game_state()
            ui.show_message(f"{player.name} bids {bid}", "yellow")
            ui.pause(1)

        player.bid = bid
        current_bids[position] = bid


def play_trick_with_ui(game: SpadesGame, ui: GameUI, lead_position: int) -> int:
    """
    Play a single trick with UI interaction.

    Args:
        game: SpadesGame instance.
        ui: GameUI instance.
        lead_position: Position of player leading the trick.

    Returns:
        Position of trick winner.
    """
    game.current_trick = []
    led_suit = None

    for i in range(4):
        position = (lead_position + i) % 4
        player = game.players[position]

        valid_cards = player.get_valid_cards(led_suit, game.spades_broken)

        if isinstance(player, HumanPlayer):
            ui.display_game_state(player, show_trick=True)
            card = ui.prompt_card(player, valid_cards)
        else:
            card = player.play_card(led_suit, game.current_trick.copy(), game.spades_broken)

        if led_suit is None:
            led_suit = card.suit

        if card.suit.name == "SPADES":
            game.spades_broken = True

        game.current_trick.append((position, card))
        player.remove_card(card)

        if not isinstance(player, HumanPlayer):
            ui.display_game_state(show_trick=True)
            ui.show_message(f"{player.name} plays {card}", "cyan")
            ui.pause(1)

    winner_position = game._determine_trick_winner(led_suit)
    game.players[winner_position].tricks_won += 1

    return winner_position


def main() -> None:
    """
    Main entry point for the Spades game.

    Returns:
        None
    """
    console = Console()

    ui = GameUI(None)
    ui.show_title()

    console.print("[bold white]Welcome to Spades![/bold white]\n")
    console.print("Setting up game...\n")

    players = setup_players(console)

    winning_score_input = IntPrompt.ask(
        "\nWinning score",
        default=500,
        console=console
    )

    game = SpadesGame(players, winning_score_input)
    ui.game = game

    ui.show_message("Starting game...", "green")
    ui.pause(2)

    try:
        while True:
            play_round(game, ui)

            winner = game.get_winner()
            if winner:
                ui.show_game_over(winner)
                break

    except KeyboardInterrupt:
        console.print("\n\n[yellow]Game interrupted. Thanks for playing![/yellow]\n")
    except Exception as e:
        console.print(f"\n\n[red]An error occurred: {e}[/red]\n")
        raise


if __name__ == "__main__":
    main()
