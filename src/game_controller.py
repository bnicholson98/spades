from typing import List
import random
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box

from src.player import Player, HumanPlayer, BotPlayer, Difficulty
from src.game import SpadesGame
from src.ui import GameUI


BOT_NAMES = [
    "Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Hank",
    "Ivy", "Jack", "Kate", "Leo", "Maya", "Noah", "Olivia", "Paul",
    "Quinn", "Ruby", "Sam", "Tina", "Uma", "Victor", "Wendy", "Xander",
    "Yara", "Zoe"
]


class GameController:
    """
    Controls game flow and coordinates between game logic and UI.

    Args:
        console: Rich console for display.
    """

    def __init__(self, console: Console):
        """
        Initialize the game controller.

        Args:
            console: Rich console for display.
        """
        self.console = console
        self.game: SpadesGame = None
        self.ui: GameUI = None

    def setup_players(self) -> List[Player]:
        """
        Set up the 4 players for the game.

        Returns:
            List of 4 configured players.
        """
        self.console.clear()

        title = Text("Player Setup", style="bold cyan")
        panel = Panel(title, box=box.DOUBLE, style="cyan")
        self.console.print("\n")
        self.console.print(Align.center(panel))
        self.console.print("\n")

        players: List[Player] = []
        positions = ["North (Team 1)", "East (Team 2)", "South (Team 1)", "West (Team 2)"]
        used_bot_names = set()

        for i in range(4):
            self.console.print(f"\n[bold yellow]Player {i + 1} - {positions[i]}[/bold yellow]")

            try:
                if i == 0:
                    name = Prompt.ask("Your name", default="Player 1", console=self.console)
                    players.append(HumanPlayer(name, i))
                    self.console.print(f"[green]✓ {name} (Human)[/green]")
                else:
                    player_type = Prompt.ask(
                        "Type [h=human, b=bot]",
                        choices=["h", "human", "b", "bot"],
                        default="b",
                        console=self.console
                    )

                    if player_type in ["h", "human"]:
                        name = Prompt.ask("Name", default=f"Player {i + 1}", console=self.console)
                        players.append(HumanPlayer(name, i))
                        self.console.print(f"[green]✓ {name} (Human)[/green]")
                    else:
                        difficulty_input = Prompt.ask(
                            "Difficulty [e=easy, m=medium, h=hard]",
                            choices=["e", "easy", "m", "medium", "h", "hard"],
                            default="m",
                            console=self.console
                        )

                        difficulty_map = {
                            "e": "easy",
                            "easy": "easy",
                            "m": "medium",
                            "medium": "medium",
                            "h": "hard",
                            "hard": "hard"
                        }
                        difficulty_str = difficulty_map[difficulty_input]

                        available_names = [n for n in BOT_NAMES if n not in used_bot_names]
                        if not available_names:
                            available_names = [f"Bot{i + 1}"]
                        bot_name = random.choice(available_names)
                        used_bot_names.add(bot_name)

                        players.append(BotPlayer(bot_name, i, Difficulty(difficulty_str)))
                        self.console.print(f"[green]✓ {bot_name} (Bot - {difficulty_str.capitalize()})[/green]")

            except KeyboardInterrupt:
                raise

        return players

    def setup_game(self):
        """
        Initialize game with players and settings.
        """
        self.ui = GameUI(None)
        self.ui.show_title()

        self.console.print("[bold white]Welcome to Spades![/bold white]\n")
        self.console.print("Setting up game...\n")

        try:
            players = self.setup_players()

            winning_score_input = IntPrompt.ask(
                "\nWinning score",
                default=500,
                console=self.console
            )

            self.game = SpadesGame(players, winning_score_input)
            self.ui.game = self.game

        except KeyboardInterrupt:
            raise

    def collect_bids(self):
        """
        Collect bids from all players with UI.
        """
        current_bids = [None, None, None, None]
        start_position = (self.game.dealer_position + 1) % 4

        for i in range(4):
            position = (start_position + i) % 4
            player = self.game.players[position]

            try:
                if isinstance(player, HumanPlayer):
                    self.ui.display_game_state(player)
                    bid = self.ui.prompt_bid(player, current_bids)
                else:
                    bid = player.make_bid(current_bids)
                    self.ui.display_game_state()
                    self.ui.show_message(f"{player.name} bids {bid}", "yellow")
                    self.ui.pause(1)

                player.bid = bid
                current_bids[position] = bid

            except KeyboardInterrupt:
                raise

    def play_trick(self, lead_position: int) -> int:
        """
        Play a single trick with UI interaction.

        Args:
            lead_position: Position of player leading the trick.

        Returns:
            Position of trick winner.
        """
        self.game.current_trick = []
        led_suit = None

        for i in range(4):
            position = (lead_position + i) % 4
            player = self.game.players[position]

            valid_cards = player.get_valid_cards(led_suit, self.game.spades_broken)

            try:
                if isinstance(player, HumanPlayer):
                    self.ui.display_game_state(player, show_trick=True)
                    card = self.ui.prompt_card(player, valid_cards)
                else:
                    card = player.play_card(led_suit, self.game.current_trick.copy(), self.game.spades_broken)

                if led_suit is None:
                    led_suit = card.suit

                if card.suit.name == "SPADES" and led_suit.name != "SPADES":
                    self.game.spades_broken = True

                self.game.current_trick.append((position, card))
                player.remove_card(card)

                if not isinstance(player, HumanPlayer):
                    self.ui.display_game_state(show_trick=True)
                    self.ui.show_message(f"{player.name} plays {card}", "cyan")
                    self.ui.pause(1)

            except KeyboardInterrupt:
                raise

        winner_position = self.game._determine_trick_winner(led_suit)
        self.game.players[winner_position].tricks_won += 1

        return winner_position

    def play_round(self):
        """
        Play a single round of Spades.
        """
        self.game.start_new_round()

        self.ui.display_game_state()
        self.ui.pause(1)

        self.collect_bids()

        lead_position = (self.game.dealer_position + 1) % 4

        for trick_num in range(13):
            lead_position = self.play_trick(lead_position)
            self.ui.show_trick_result(self.game.players[lead_position])

        self.game.apply_round_score()
        self.ui.show_round_results()
        self.game.advance_dealer()

    def run(self):
        """
        Run the main game loop.
        """
        try:
            self.setup_game()

            self.ui.show_message("Starting game...", "green")
            self.ui.pause(2)

            while True:
                self.play_round()

                winner = self.game.get_winner()
                if winner:
                    self.ui.show_game_over(winner)
                    break

        except KeyboardInterrupt:
            self.console.print("\n\n[yellow]Game interrupted. Thanks for playing![/yellow]\n")
        except Exception as e:
            self.console.print(f"\n\n[red]An error occurred: {e}[/red]\n")
            raise
