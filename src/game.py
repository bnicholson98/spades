from typing import List, Optional, Tuple, Dict
from src.card import Card, Suit
from src.deck import Deck
from src.player import Player


class SpadesGame:
    """
    Main game logic for Spades.

    Args:
        players: List of 4 Player objects.
        winning_score: Score needed to win (default 500).
    """

    def __init__(self, players: List[Player], winning_score: int = 500):
        """
        Initialize a Spades game.

        Args:
            players: List of exactly 4 players.
            winning_score: Score required to win.

        Raises:
            ValueError: If not exactly 4 players provided.
        """
        if len(players) != 4:
            raise ValueError("Spades requires exactly 4 players")

        self.players = players
        self.winning_score = winning_score
        self.deck = Deck()

        self.team1_score = 0
        self.team2_score = 0
        self.team1_bags = 0
        self.team2_bags = 0

        self.spades_broken = False
        self.current_trick: List[Tuple[int, Card]] = []
        self.dealer_position = 0
        self.round_number = 0

    def start_new_round(self) -> None:
        """
        Start a new round of Spades.
        """
        self.round_number += 1
        self.spades_broken = False
        self.current_trick = []

        for player in self.players:
            player.reset_for_round()

        self.deck.reset()
        self.deck.shuffle()

        for i in range(13):
            for player in self.players:
                cards = self.deck.deal(1)
                player.receive_cards(cards)

    def collect_bids(self) -> None:
        """
        Collect bids from all players.
        """
        current_bids = [None, None, None, None]

        start_position = (self.dealer_position + 1) % 4
        for i in range(4):
            position = (start_position + i) % 4
            player = self.players[position]
            bid = player.make_bid(current_bids)
            player.bid = bid
            current_bids[position] = bid

    def play_trick(self, start_position: int) -> int:
        """
        Play a single trick.

        Args:
            start_position: Position of player who leads.

        Returns:
            Position of player who won the trick.
        """
        self.current_trick = []
        led_suit: Optional[Suit] = None

        for i in range(4):
            position = (start_position + i) % 4
            player = self.players[position]

            card = player.play_card(led_suit, self.current_trick.copy(), self.spades_broken)

            if led_suit is None:
                led_suit = card.suit

            if card.suit == Suit.SPADES and led_suit != Suit.SPADES:
                self.spades_broken = True

            self.current_trick.append((position, card))
            player.remove_card(card)

        winner_position = self._determine_trick_winner(led_suit)
        self.players[winner_position].tricks_won += 1

        return winner_position

    def _determine_trick_winner(self, led_suit: Suit) -> int:
        """
        Determine which player won the trick.

        Args:
            led_suit: The suit that was led.

        Returns:
            Position of winning player.
        """
        best_position = self.current_trick[0][0]
        best_card = self.current_trick[0][1]

        for position, card in self.current_trick[1:]:
            if self._card_beats(card, best_card, led_suit):
                best_position = position
                best_card = card

        return best_position

    def _card_beats(self, card1: Card, card2: Card, led_suit: Suit) -> bool:
        """
        Determine if card1 beats card2.

        Args:
            card1: First card.
            card2: Second card.
            led_suit: Suit that was led.

        Returns:
            True if card1 beats card2.
        """
        if card1.suit == Suit.SPADES and card2.suit != Suit.SPADES:
            return True
        if card2.suit == Suit.SPADES and card1.suit != Suit.SPADES:
            return False

        if card1.suit == led_suit and card2.suit != led_suit:
            return True
        if card2.suit == led_suit and card1.suit != led_suit:
            return False

        return card1.rank > card2.rank

    def calculate_round_score(self) -> Tuple[int, int, int, int]:
        """
        Calculate score changes for the round.

        Returns:
            Tuple of (team1_points, team2_points, team1_new_bags, team2_new_bags).
        """
        team1_points = 0
        team2_points = 0
        team1_new_bags = 0
        team2_new_bags = 0

        team1_nil_bids = []
        team1_regular_bid = 0
        for pos in [0, 2]:
            if self.players[pos].bid == 0:
                team1_nil_bids.append(pos)
            else:
                team1_regular_bid += self.players[pos].bid

        team2_nil_bids = []
        team2_regular_bid = 0
        for pos in [1, 3]:
            if self.players[pos].bid == 0:
                team2_nil_bids.append(pos)
            else:
                team2_regular_bid += self.players[pos].bid

        for pos in team1_nil_bids:
            if self.players[pos].tricks_won == 0:
                team1_points += 100
            else:
                team1_points -= 100

        for pos in team2_nil_bids:
            if self.players[pos].tricks_won == 0:
                team2_points += 100
            else:
                team2_points -= 100

        team1_regular_tricks = sum(self.players[pos].tricks_won for pos in [0, 2] if pos not in team1_nil_bids)
        team2_regular_tricks = sum(self.players[pos].tricks_won for pos in [1, 3] if pos not in team2_nil_bids)

        if team1_regular_bid > 0:
            if team1_regular_tricks >= team1_regular_bid:
                team1_points += team1_regular_bid * 10
                team1_new_bags = team1_regular_tricks - team1_regular_bid
                team1_points += team1_new_bags
            else:
                team1_points -= team1_regular_bid * 10

        if team2_regular_bid > 0:
            if team2_regular_tricks >= team2_regular_bid:
                team2_points += team2_regular_bid * 10
                team2_new_bags = team2_regular_tricks - team2_regular_bid
                team2_points += team2_new_bags
            else:
                team2_points -= team2_regular_bid * 10

        return team1_points, team2_points, team1_new_bags, team2_new_bags

    def apply_round_score(self) -> None:
        """
        Apply the round score to game totals.
        """
        team1_points, team2_points, team1_new_bags, team2_new_bags = self.calculate_round_score()

        self.team1_score += team1_points
        self.team2_score += team2_points

        self.team1_bags += team1_new_bags
        self.team2_bags += team2_new_bags

        if self.team1_bags >= 10:
            self.team1_score -= 100
            self.team1_bags -= 10

        if self.team2_bags >= 10:
            self.team2_score -= 100
            self.team2_bags -= 10

    def get_winner(self) -> Optional[int]:
        """
        Check if there's a winner.

        Returns:
            1 if team 1 wins, 2 if team 2 wins, None if no winner yet.
        """
        if self.team1_score >= self.winning_score and self.team1_score > self.team2_score:
            return 1
        if self.team2_score >= self.winning_score and self.team2_score > self.team1_score:
            return 2
        if self.team1_score >= self.winning_score and self.team2_score >= self.winning_score:
            return 1 if self.team1_score > self.team2_score else 2
        return None

    def get_team_info(self) -> Dict[int, Dict[str, any]]:
        """
        Get information about both teams.

        Returns:
            Dictionary with team information.
        """
        return {
            1: {
                "players": [self.players[0], self.players[2]],
                "score": self.team1_score,
                "bags": self.team1_bags,
                "bid": (self.players[0].bid or 0) + (self.players[2].bid or 0),
                "tricks": self.players[0].tricks_won + self.players[2].tricks_won
            },
            2: {
                "players": [self.players[1], self.players[3]],
                "score": self.team2_score,
                "bags": self.team2_bags,
                "bid": (self.players[1].bid or 0) + (self.players[3].bid or 0),
                "tricks": self.players[1].tricks_won + self.players[3].tricks_won
            }
        }

    def advance_dealer(self) -> None:
        """
        Move dealer position to next player.
        """
        self.dealer_position = (self.dealer_position + 1) % 4
