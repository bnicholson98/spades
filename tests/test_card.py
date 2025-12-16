import pytest
from src.card import Card, Suit


class TestCard:
    """Unit tests for Card class."""

    def test_card_creation(self):
        # Valid card creation
        card = Card(14, Suit.SPADES)
        assert card.rank == 14
        assert card.suit == Suit.SPADES

    def test_card_invalid_rank_low(self):
        # Rank below minimum raises ValueError
        with pytest.raises(ValueError):
            Card(1, Suit.HEARTS)

    def test_card_invalid_rank_high(self):
        # Rank above maximum raises ValueError
        with pytest.raises(ValueError):
            Card(15, Suit.CLUBS)

    def test_get_display_rank_number(self):
        # Number cards display their rank
        card = Card(5, Suit.DIAMONDS)
        assert card.get_display_rank() == "5"

    def test_get_display_rank_face_cards(self):
        # Face cards display correct symbols
        jack = Card(11, Suit.HEARTS)
        queen = Card(12, Suit.HEARTS)
        king = Card(13, Suit.HEARTS)
        ace = Card(14, Suit.HEARTS)

        assert jack.get_display_rank() == "J"
        assert queen.get_display_rank() == "Q"
        assert king.get_display_rank() == "K"
        assert ace.get_display_rank() == "A"

    def test_card_string_representation(self):
        # String representation shows rank and suit
        card = Card(14, Suit.SPADES)
        assert str(card) == "A♠"

    def test_card_equality(self):
        # Cards with same rank and suit are equal
        card1 = Card(10, Suit.HEARTS)
        card2 = Card(10, Suit.HEARTS)
        assert card1 == card2

    def test_card_inequality_rank(self):
        # Cards with different ranks are not equal
        card1 = Card(10, Suit.HEARTS)
        card2 = Card(11, Suit.HEARTS)
        assert card1 != card2

    def test_card_inequality_suit(self):
        # Cards with different suits are not equal
        card1 = Card(10, Suit.HEARTS)
        card2 = Card(10, Suit.DIAMONDS)
        assert card1 != card2

    def test_card_equality_with_non_card(self):
        # Card is not equal to non-Card object
        card = Card(10, Suit.HEARTS)
        assert card != "10♥"
        assert card != 10

    def test_card_comparison_same_suit(self):
        # Higher rank is greater within same suit
        card1 = Card(5, Suit.HEARTS)
        card2 = Card(10, Suit.HEARTS)
        assert card1 < card2

    def test_card_comparison_different_suits(self):
        # Comparison based on suit value when suits differ
        clubs = Card(10, Suit.CLUBS)
        diamonds = Card(10, Suit.DIAMONDS)
        assert clubs < diamonds

    def test_card_hash(self):
        # Cards can be hashed for use in sets/dicts
        card1 = Card(10, Suit.HEARTS)
        card2 = Card(10, Suit.HEARTS)
        card3 = Card(11, Suit.HEARTS)

        card_set = {card1, card2, card3}
        assert len(card_set) == 2

    def test_all_suits(self):
        # All suits can be used to create cards
        for suit in Suit:
            card = Card(10, suit)
            assert card.suit == suit

    def test_all_ranks(self):
        # All valid ranks can be used to create cards
        for rank in range(2, 15):
            card = Card(rank, Suit.HEARTS)
            assert card.rank == rank
