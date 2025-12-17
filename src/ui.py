from typing import List, Optional, Tuple
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.text import Text
from rich.align import Align
from rich.prompt import Prompt, IntPrompt
from rich.live import Live
from rich import box
import time

from src.card import Card, Suit
from src.player import Player, HumanPlayer, Difficulty
from src.game import SpadesGame


class GameUI:
    """
    Terminal UI for Spades game using rich library.

    Args:
        game: SpadesGame instance.
    """

    SUIT_COLORS = {
        Suit.SPADES: "bright_white",
        Suit.HEARTS: "bright_red",
        Suit.DIAMONDS: "bright_red",
        Suit.CLUBS: "bright_white"
    }

    def __init__(self, game: SpadesGame):
        """
        Initialize the UI.

        Args:
            game: SpadesGame instance to display.
        """
        self.game = game
        self.console = Console()

    def clear_screen(self) -> None:
        """
        Clear the console screen.

        """
        self.console.clear()

    def show_title(self) -> None:
        """
        Display game title screen.

        """
        self.clear_screen()
        title = Text()
        title.append("♠ ", style="bold white")
        title.append("SPADES", style="bold cyan")
        title.append(" ♠", style="bold white")

        subtitle = Text("A Classic Card Game", style="italic bright_black")

        panel = Panel(
            Align.center(Text.assemble(title, "\n\n", subtitle)),
            box=box.DOUBLE,
            style="cyan",
            padding=(2, 4)
        )

        self.console.print("\n")
        self.console.print(Align.center(panel))
        self.console.print("\n")

    def display_game_state(self, human_player: Optional[Player] = None,
                          show_trick: bool = False) -> None:
        """
        Display the current game state.

        Args:
            human_player: The human player to show detailed hand for.
            show_trick: Whether to show the current trick.

        """
        self.clear_screen()

        layout = Layout()
        layout.split_column(
            Layout(name="header", size=7),
            Layout(name="main"),
            Layout(name="footer", size=3)
        )

        layout["header"].update(self._create_header())
        layout["main"].update(self._create_main_view(human_player, show_trick))
        layout["footer"].update(self._create_footer())

        self.console.print(layout)

    def _create_header(self) -> Panel:
        """
        Create header with scores.

            Panel containing header information.
        """
        team_info = self.game.get_team_info()

        header_text = Text()
        header_text.append("Round ", style="bold white")
        header_text.append(f"{self.game.round_number}", style="bold yellow")
        header_text.append(" │ ", style="dim white")

        header_text.append("Team 1: ", style="bold cyan")
        header_text.append(f"{team_info[1]['score']}", style="bold white")
        header_text.append(f" ({team_info[1]['bags']} bags)", style="dim white")

        if team_info[1]['bid'] > 0:
            header_text.append(f" │ Bid: {team_info[1]['bid']}", style="yellow")
            header_text.append(f" Tricks: {team_info[1]['tricks']}/{team_info[1]['bid']}", style="green")

        header_text.append(" │ ", style="dim white")

        header_text.append("Team 2: ", style="bold magenta")
        header_text.append(f"{team_info[2]['score']}", style="bold white")
        header_text.append(f" ({team_info[2]['bags']} bags)", style="dim white")

        if team_info[2]['bid'] > 0:
            header_text.append(f" │ Bid: {team_info[2]['bid']}", style="yellow")
            header_text.append(f" Tricks: {team_info[2]['tricks']}/{team_info[2]['bid']}", style="green")

        return Panel(Align.center(header_text), box=box.ROUNDED, style="green")

    def _create_main_view(self, human_player: Optional[Player],
                         show_trick: bool) -> Panel:
        """
        Create main game view.

        Args:
            human_player: Human player to show hand for.
            show_trick: Whether to show trick.

            Panel with main view.
        """
        content = Text()

        if show_trick and self.game.current_trick:
            content.append(self._format_trick_display())
            content.append("\n\n")

        content.append(self._format_player_status())

        if human_player:
            content.append("\n\n")
            content.append(self._format_hand(human_player))

        return Panel(content, title="Game", box=box.ROUNDED, style="blue")

    def _create_footer(self) -> Panel:
        """
        Create footer with instructions.

            Panel containing footer.
        """
        footer_text = Text("Press Ctrl+C to quit", style="dim italic")
        return Panel(Align.center(footer_text), box=box.ROUNDED, style="dim")

    def _format_trick_display(self) -> Text:
        """
        Format the current trick for display.

            Formatted trick text.
        """
        text = Text("Current Trick:\n", style="bold yellow")

        positions = ["North", "East", "South", "West"]
        for position, card in self.game.current_trick:
            player = self.game.players[position]
            text.append(f"{positions[position]} ({player.name}): ", style="white")
            text.append(self._format_card(card))
            text.append("\n")

        return text

    def _format_player_status(self) -> Text:
        """
        Format player status information.

            Formatted status text.
        """
        text = Text()
        positions = ["North (P1)", "East (P2)", "South (P3)", "West (P4)"]
        team_colors = ["cyan", "magenta", "cyan", "magenta"]

        for i, player in enumerate(self.game.players):
            text.append(f"{positions[i]}: ", style=f"bold {team_colors[i]}")
            text.append(f"{player.name}", style="white")

            if player.bid is not None:
                text.append(f" │ Bid: {player.bid}", style="yellow")
                text.append(f" │ Tricks: {player.tricks_won}", style="green")

            text.append("\n")

        return text

    def _format_hand(self, player: Player) -> Text:
        """
        Format a player's hand.

        Args:
            player: Player whose hand to format.

            Formatted hand text.
        """
        text = Text(f"\n{player.name}'s Hand:\n", style="bold white")

        by_suit = {suit: [] for suit in Suit}
        for card in player.hand:
            by_suit[card.suit].append(card)

        for suit in [Suit.SPADES, Suit.HEARTS, Suit.DIAMONDS, Suit.CLUBS]:
            cards = sorted(by_suit[suit], key=lambda c: c.rank, reverse=True)
            if cards:
                text.append(f"{suit.value} ", style=self.SUIT_COLORS[suit])
                for i, card in enumerate(cards):
                    text.append(card.get_display_rank(), style=self.SUIT_COLORS[suit])
                    if i < len(cards) - 1:
                        text.append(" ", style="white")
                text.append("\n")

        return text

    def _format_card(self, card: Card) -> Text:
        """
        Format a single card with color.

        Args:
            card: Card to format.

            Formatted card text.
        """
        text = Text()
        color = self.SUIT_COLORS[card.suit]
        text.append(str(card), style=f"bold {color}")
        return text

    def prompt_bid(self, player: Player, current_bids: List[Optional[int]]) -> int:
        """
        Prompt human player for bid.

        Args:
            player: Player making the bid.
            current_bids: Current bids from other players.

            Bid amount (0-13).
        """
        self.console.print(f"\n[bold yellow]{player.name}, make your bid (0-13):[/bold yellow]")

        while True:
            try:
                bid = IntPrompt.ask("Enter bid", console=self.console)
                if 0 <= bid <= 13:
                    return bid
                self.console.print("[red]Bid must be between 0 and 13[/red]")
            except KeyboardInterrupt:
                raise
            except ValueError:
                self.console.print("[red]Invalid input. Please enter a number.[/red]")

    def prompt_card(self, player: Player, valid_cards: List[Card]) -> Card:
        """
        Prompt human player to select a card.

        Args:
            player: Player selecting card.
            valid_cards: Valid cards to choose from.

            Selected card.
        """
        self.console.print(f"\n[bold yellow]{player.name}, choose a card to play:[/bold yellow]\n")

        table = Table(show_header=True, header_style="bold cyan", box=box.SIMPLE)
        table.add_column("Number", style="yellow", justify="center")
        table.add_column("Card", style="white", justify="center")

        for i, card in enumerate(valid_cards, 1):
            card_text = Text()
            card_text.append(str(card), style=f"bold {self.SUIT_COLORS[card.suit]}")
            table.add_row(str(i), card_text)

        self.console.print(table)

        while True:
            try:
                choice = IntPrompt.ask(f"Enter card number (1-{len(valid_cards)})", console=self.console)
                if 1 <= choice <= len(valid_cards):
                    return valid_cards[choice - 1]
                self.console.print(f"[red]Please enter a number between 1 and {len(valid_cards)}[/red]")
            except KeyboardInterrupt:
                raise
            except ValueError:
                self.console.print("[red]Invalid input.[/red]")

    def show_trick_result(self, winner: Player) -> None:
        """
        Display trick winner.

        Args:
            winner: Player who won the trick.

        """
        self.console.print(f"\n[bold green]🏆 {winner.name} wins the trick![/bold green]\n")
        time.sleep(1.5)

    def show_round_results(self) -> None:
        """
        Display results at end of round.

        """
        self.clear_screen()

        team_info = self.game.get_team_info()
        team1_points, team2_points, team1_bags, team2_bags = self.game.calculate_round_score()

        panel_content = Text()
        panel_content.append("Round Results\n\n", style="bold yellow")

        panel_content.append("Team 1:\n", style="bold cyan")
        panel_content.append(f"  Bid: {team_info[1]['bid']} │ ", style="white")
        panel_content.append(f"Tricks: {team_info[1]['tricks']}\n", style="white")
        panel_content.append(f"  Points: ", style="white")

        if team1_points >= 0:
            panel_content.append(f"+{team1_points}", style="bold green")
        else:
            panel_content.append(f"{team1_points}", style="bold red")

        if team1_bags > 0:
            panel_content.append(f" ({team1_bags} bags)", style="yellow")

        panel_content.append(f"\n  Total Score: {self.game.team1_score}\n\n", style="bold white")

        panel_content.append("Team 2:\n", style="bold magenta")
        panel_content.append(f"  Bid: {team_info[2]['bid']} │ ", style="white")
        panel_content.append(f"Tricks: {team_info[2]['tricks']}\n", style="white")
        panel_content.append(f"  Points: ", style="white")

        if team2_points >= 0:
            panel_content.append(f"+{team2_points}", style="bold green")
        else:
            panel_content.append(f"{team2_points}", style="bold red")

        if team2_bags > 0:
            panel_content.append(f" ({team2_bags} bags)", style="yellow")

        panel_content.append(f"\n  Total Score: {self.game.team2_score}", style="bold white")

        panel = Panel(panel_content, title="Round Complete", box=box.DOUBLE, style="green")
        self.console.print("\n")
        self.console.print(Align.center(panel))
        self.console.print("\n")

        Prompt.ask("Press Enter to continue", console=self.console)

    def show_game_over(self, winner_team: int) -> None:
        """
        Display game over screen.

        Args:
            winner_team: Winning team number (1 or 2).

        """
        self.clear_screen()

        team_info = self.game.get_team_info()
        winning_team = team_info[winner_team]

        victory_text = Text()
        victory_text.append("🎉 GAME OVER 🎉\n\n", style="bold yellow")
        victory_text.append(f"Team {winner_team} Wins!\n\n", style="bold green")

        for player in winning_team['players']:
            victory_text.append(f"  {player.name}\n", style="cyan")

        victory_text.append(f"\nFinal Score: {winning_team['score']}", style="bold white")

        panel = Panel(
            Align.center(victory_text),
            box=box.DOUBLE,
            style="green",
            padding=(2, 4)
        )

        self.console.print("\n")
        self.console.print(Align.center(panel))
        self.console.print("\n")

    def show_message(self, message: str, style: str = "white") -> None:
        """
        Display a message to the user.

        Args:
            message: Message to display.
            style: Rich style string.

        """
        self.console.print(f"\n[{style}]{message}[/{style}]\n")

    def pause(self, seconds: float = 1.0) -> None:
        """
        Pause for specified seconds.

        Args:
            seconds: Time to pause.

        """
        time.sleep(seconds)
