from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from enum import Enum
import random
from card import Card, Suit


class Difficulty(Enum):
    """Bot difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Player(ABC):
    """
    Abstract base class for all players.

    Args:
        name: Player's name.
        position: Player's position (0-3).
    """

    def __init__(self, name: str, position: int):
        """
        Initialize a player.

        Args:
            name: Player's name.
            position: Player's position (0-3).
        """
        self.name = name
        self.position = position
        self.hand: List[Card] = []
        self.bid: Optional[int] = None
        self.tricks_won = 0

    def receive_cards(self, cards: List[Card]) -> None:
        """
        Add cards to player's hand.

        Args:
            cards: Cards to add to hand.

        Returns:
            None
        """
        self.hand.extend(cards)
        self.hand.sort()

    def remove_card(self, card: Card) -> None:
        """
        Remove a card from the player's hand.

        Args:
            card: Card to remove.

        Returns:
            None

        Raises:
            ValueError: If card not in hand.
        """
        if card not in self.hand:
            raise ValueError(f"Card {card} not in hand")
        self.hand.remove(card)

    def reset_for_round(self) -> None:
        """
        Reset player state for a new round.

        Returns:
            None
        """
        self.hand = []
        self.bid = None
        self.tricks_won = 0

    @abstractmethod
    def make_bid(self, current_bids: List[Optional[int]]) -> int:
        """
        Make a bid for the round.

        Args:
            current_bids: List of bids from other players (None if not yet bid).

        Returns:
            Bid amount (0-13).
        """
        pass

    @abstractmethod
    def play_card(self, led_suit: Optional[Suit], cards_played: List[Tuple[int, Card]],
                  spades_broken: bool) -> Card:
        """
        Choose a card to play.

        Args:
            led_suit: Suit that was led (None if first to play).
            cards_played: List of (position, card) tuples played so far.
            spades_broken: Whether spades have been broken.

        Returns:
            Card to play.
        """
        pass

    def get_valid_cards(self, led_suit: Optional[Suit], spades_broken: bool) -> List[Card]:
        """
        Get list of valid cards that can be played.

        Args:
            led_suit: Suit that was led (None if first to play).
            spades_broken: Whether spades have been broken.

        Returns:
            List of valid cards.
        """
        if led_suit is None:
            if spades_broken:
                return self.hand.copy()
            non_spades = [c for c in self.hand if c.suit != Suit.SPADES]
            if non_spades:
                return non_spades
            return self.hand.copy()

        matching_suit = [c for c in self.hand if c.suit == led_suit]
        if matching_suit:
            return matching_suit

        return self.hand.copy()


class HumanPlayer(Player):
    """
    Human player that requires input for decisions.

    Args:
        name: Player's name.
        position: Player's position.
    """

    def make_bid(self, current_bids: List[Optional[int]]) -> int:
        """
        Make a bid (handled by UI).

        Args:
            current_bids: Current bids from other players.

        Returns:
            Bid amount.
        """
        return 0

    def play_card(self, led_suit: Optional[Suit], cards_played: List[Tuple[int, Card]],
                  spades_broken: bool) -> Card:
        """
        Play a card (handled by UI).

        Args:
            led_suit: Suit that was led.
            cards_played: Cards played so far.
            spades_broken: Whether spades are broken.

        Returns:
            Card to play.
        """
        return self.hand[0]


class BotPlayer(Player):
    """
    Bot player with configurable difficulty.

    Args:
        name: Player's name.
        position: Player's position.
        difficulty: Bot difficulty level.
    """

    def __init__(self, name: str, position: int, difficulty: Difficulty):
        """
        Initialize a bot player.

        Args:
            name: Player's name.
            position: Player's position.
            difficulty: Bot difficulty level.
        """
        super().__init__(name, position)
        self.difficulty = difficulty

    def make_bid(self, current_bids: List[Optional[int]]) -> int:
        """
        Make a bid based on hand strength and difficulty.

        Args:
            current_bids: Current bids from other players.

        Returns:
            Bid amount (0-13).
        """
        if self.difficulty == Difficulty.EASY:
            return self._easy_bid()
        elif self.difficulty == Difficulty.MEDIUM:
            return self._medium_bid()
        else:
            return self._hard_bid()

    def play_card(self, led_suit: Optional[Suit], cards_played: List[Tuple[int, Card]],
                  spades_broken: bool) -> Card:
        """
        Choose a card to play based on difficulty.

        Args:
            led_suit: Suit that was led.
            cards_played: Cards played so far.
            spades_broken: Whether spades are broken.

        Returns:
            Card to play.
        """
        valid_cards = self.get_valid_cards(led_suit, spades_broken)

        if self.difficulty == Difficulty.EASY:
            return random.choice(valid_cards)
        elif self.difficulty == Difficulty.MEDIUM:
            return self._medium_play(valid_cards, led_suit, cards_played)
        else:
            return self._hard_play(valid_cards, led_suit, cards_played)

    def _easy_bid(self) -> int:
        """
        Simple bid: count high cards.

        Returns:
            Bid amount.
        """
        count = 0
        for card in self.hand:
            if card.suit == Suit.SPADES and card.rank >= 11:
                count += 1
            elif card.rank == 14:
                count += 1
        return min(count, 13)

    def _medium_bid(self) -> int:
        """
        Medium bid: count high cards and long suits.

        Returns:
            Bid amount.
        """
        count = 0
        suit_counts = {suit: 0 for suit in Suit}

        for card in self.hand:
            suit_counts[card.suit] += 1
            if card.suit == Suit.SPADES and card.rank >= 10:
                count += 1
            elif card.rank >= 13:
                count += 1

        for suit, cnt in suit_counts.items():
            if suit != Suit.SPADES and cnt <= 2:
                count += 1

        return min(count, 13)

    def _hard_bid(self) -> int:
        """
        Advanced bid: comprehensive hand evaluation.

        Returns:
            Bid amount.
        """
        tricks = 0
        suit_counts = {suit: [] for suit in Suit}

        for card in self.hand:
            suit_counts[card.suit].append(card)

        for suit, cards in suit_counts.items():
            cards.sort(key=lambda c: c.rank, reverse=True)

            if suit == Suit.SPADES:
                for card in cards:
                    if card.rank >= 12:
                        tricks += 1
                    elif card.rank >= 10 and len(cards) >= 4:
                        tricks += 0.5
            else:
                if len(cards) == 0:
                    tricks += 0.5
                elif len(cards) == 1 and cards[0].rank >= 13:
                    tricks += 0.5
                elif len(cards) >= 1 and cards[0].rank == 14:
                    tricks += 1
                    if len(cards) >= 2 and cards[1].rank >= 13:
                        tricks += 0.5

        return min(int(round(tricks)), 13)

    def _medium_play(self, valid_cards: List[Card], led_suit: Optional[Suit],
                     cards_played: List[Tuple[int, Card]]) -> Card:
        """
        Medium strategy: try to win or dump low cards.

        Args:
            valid_cards: Cards that can be played.
            led_suit: Suit that was led.
            cards_played: Cards played so far.

        Returns:
            Card to play.
        """
        if not cards_played:
            non_spades = [c for c in valid_cards if c.suit != Suit.SPADES]
            if non_spades:
                return min(non_spades, key=lambda c: c.rank)
            return min(valid_cards, key=lambda c: c.rank)

        highest_card = max(cards_played, key=lambda x: self._card_value(x[1], led_suit))[1]

        winning_cards = [c for c in valid_cards if self._card_value(c, led_suit) >
                        self._card_value(highest_card, led_suit)]

        if winning_cards:
            return min(winning_cards, key=lambda c: c.rank)

        return min(valid_cards, key=lambda c: c.rank)

    def _hard_play(self, valid_cards: List[Card], led_suit: Optional[Suit],
                   cards_played: List[Tuple[int, Card]]) -> Card:
        """
        Advanced strategy: consider partner and opponents.

        Args:
            valid_cards: Cards that can be played.
            led_suit: Suit that was led.
            cards_played: Cards played so far.

        Returns:
            Card to play.
        """
        partner_position = (self.position + 2) % 4

        if not cards_played:
            non_spades = [c for c in valid_cards if c.suit != Suit.SPADES]
            if non_spades:
                suit_counts = {}
                for card in non_spades:
                    suit_counts[card.suit] = suit_counts.get(card.suit, 0) + 1

                for suit, count in suit_counts.items():
                    if count >= 4:
                        suit_cards = [c for c in non_spades if c.suit == suit]
                        return max(suit_cards, key=lambda c: c.rank)

                return min(non_spades, key=lambda c: c.rank)
            return min(valid_cards, key=lambda c: c.rank)

        highest_card_info = max(cards_played, key=lambda x: self._card_value(x[1], led_suit))
        highest_card = highest_card_info[1]
        highest_position = highest_card_info[0]

        if highest_position == partner_position:
            return min(valid_cards, key=lambda c: c.rank)

        winning_cards = [c for c in valid_cards if self._card_value(c, led_suit) >
                        self._card_value(highest_card, led_suit)]

        if winning_cards:
            return min(winning_cards, key=lambda c: c.rank)

        return min(valid_cards, key=lambda c: c.rank)

    def _card_value(self, card: Card, led_suit: Optional[Suit]) -> int:
        """
        Calculate card value for trick comparison.

        Args:
            card: Card to evaluate.
            led_suit: Suit that was led.

        Returns:
            Numeric value for comparison.
        """
        if card.suit == Suit.SPADES:
            return 100 + card.rank
        if led_suit and card.suit == led_suit:
            return card.rank
        return 0
