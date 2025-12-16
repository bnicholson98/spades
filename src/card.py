from enum import Enum
from typing import Any


class Suit(Enum):
    """Enum representing card suits."""
    CLUBS = "♣"
    DIAMONDS = "♦"
    HEARTS = "♥"
    SPADES = "♠"


class Card:
    """
    Represents a playing card with rank and suit.

    Args:
        rank: Card rank (2-14, where 11=Jack, 12=Queen, 13=King, 14=Ace).
        suit: Card suit from Suit enum.
    """

    RANK_NAMES = {
        11: "J",
        12: "Q",
        13: "K",
        14: "A"
    }

    def __init__(self, rank: int, suit: Suit):
        """
        Initialize a Card.

        Args:
            rank: Card rank (2-14).
            suit: Card suit.

        Raises:
            ValueError: If rank is not between 2 and 14.
        """
        if not 2 <= rank <= 14:
            raise ValueError(f"Rank must be between 2 and 14, got {rank}")
        self.rank = rank
        self.suit = suit

    def get_display_rank(self) -> str:
        """
        Get the display string for the card rank.

        Returns:
            String representation of the rank (e.g., "A", "K", "10").
        """
        return self.RANK_NAMES.get(self.rank, str(self.rank))

    def __str__(self) -> str:
        """
        Get string representation of the card.

        Returns:
            Card as string (e.g., "A♠", "10♥").
        """
        return f"{self.get_display_rank()}{self.suit.value}"

    def __repr__(self) -> str:
        """
        Get detailed representation of the card.

        Returns:
            Detailed card representation.
        """
        return f"Card({self.rank}, {self.suit.name})"

    def __eq__(self, other: Any) -> bool:
        """
        Check if two cards are equal.

        Args:
            other: Another object to compare.

        Returns:
            True if cards have same rank and suit.
        """
        if not isinstance(other, Card):
            return False
        return self.rank == other.rank and self.suit == other.suit

    def __lt__(self, other: "Card") -> bool:
        """
        Compare cards for sorting.

        Args:
            other: Another card to compare.

        Returns:
            True if this card is less than other.
        """
        if self.suit != other.suit:
            return self.suit.value < other.suit.value
        return self.rank < other.rank

    def __hash__(self) -> int:
        """
        Get hash of the card.

        Returns:
            Hash value based on rank and suit.
        """
        return hash((self.rank, self.suit))
