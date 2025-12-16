import random
from typing import List
from card import Card, Suit


class Deck:
    """
    Represents a standard 52-card deck.
    """

    def __init__(self):
        """Initialize a new deck with all 52 cards."""
        self.cards: List[Card] = []
        self.reset()

    def reset(self) -> None:
        """
        Reset the deck to contain all 52 cards.

        Returns:
            None
        """
        self.cards = []
        for suit in Suit:
            for rank in range(2, 15):
                self.cards.append(Card(rank, suit))

    def shuffle(self) -> None:
        """
        Shuffle the deck randomly.

        Returns:
            None
        """
        random.shuffle(self.cards)

    def deal(self, num_cards: int = 1) -> List[Card]:
        """
        Deal cards from the top of the deck.

        Args:
            num_cards: Number of cards to deal.

        Returns:
            List of dealt cards.

        Raises:
            ValueError: If not enough cards in deck.
        """
        if num_cards > len(self.cards):
            raise ValueError(f"Not enough cards in deck. Requested {num_cards}, have {len(self.cards)}")

        dealt = self.cards[:num_cards]
        self.cards = self.cards[num_cards:]
        return dealt

    def __len__(self) -> int:
        """
        Get the number of cards remaining in the deck.

        Returns:
            Number of cards in deck.
        """
        return len(self.cards)
