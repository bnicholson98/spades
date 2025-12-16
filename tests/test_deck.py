import pytest
from src.deck import Deck
from src.card import Card, Suit


class TestDeck:
    """Unit tests for Deck class."""

    def test_deck_initialization(self):
        # New deck has 52 cards
        deck = Deck()
        assert len(deck) == 52

    def test_deck_has_all_cards(self):
        # Deck contains all 52 unique cards
        deck = Deck()
        cards_set = set(deck.cards)
        assert len(cards_set) == 52

    def test_deck_has_all_suits(self):
        # Deck contains cards of all suits
        deck = Deck()
        suits = set(card.suit for card in deck.cards)
        assert len(suits) == 4
        assert suits == set(Suit)

    def test_deck_has_all_ranks(self):
        # Deck contains all ranks from 2 to 14
        deck = Deck()
        ranks = set(card.rank for card in deck.cards)
        assert ranks == set(range(2, 15))

    def test_deck_shuffle(self):
        # Shuffle changes card order
        deck1 = Deck()
        deck2 = Deck()

        original_order = [str(card) for card in deck1.cards]
        deck1.shuffle()
        shuffled_order = [str(card) for card in deck1.cards]

        assert original_order != shuffled_order
        assert len(deck1) == 52

    def test_deck_deal_one_card(self):
        # Dealing one card returns list with one card
        deck = Deck()
        cards = deck.deal(1)

        assert len(cards) == 1
        assert isinstance(cards[0], Card)
        assert len(deck) == 51

    def test_deck_deal_multiple_cards(self):
        # Dealing multiple cards returns correct number
        deck = Deck()
        cards = deck.deal(5)

        assert len(cards) == 5
        assert len(deck) == 47

    def test_deck_deal_all_cards(self):
        # Can deal all 52 cards
        deck = Deck()
        cards = deck.deal(52)

        assert len(cards) == 52
        assert len(deck) == 0

    def test_deck_deal_too_many_cards(self):
        # Dealing more than available raises ValueError
        deck = Deck()
        with pytest.raises(ValueError):
            deck.deal(53)

    def test_deck_deal_from_empty(self):
        # Dealing from empty deck raises ValueError
        deck = Deck()
        deck.deal(52)

        with pytest.raises(ValueError):
            deck.deal(1)

    def test_deck_reset(self):
        # Reset restores deck to 52 cards
        deck = Deck()
        deck.deal(20)
        assert len(deck) == 32

        deck.reset()
        assert len(deck) == 52

    def test_deck_reset_after_empty(self):
        # Reset works after deck is empty
        deck = Deck()
        deck.deal(52)
        assert len(deck) == 0

        deck.reset()
        assert len(deck) == 52

    def test_deck_deal_order(self):
        # Cards dealt in order from top of deck
        deck = Deck()
        top_cards = deck.cards[:3]
        dealt_cards = deck.deal(3)

        assert dealt_cards == top_cards

    def test_multiple_shuffles_different(self):
        # Multiple shuffles produce different orders
        deck = Deck()
        deck.shuffle()
        order1 = [str(card) for card in deck.cards]

        deck.shuffle()
        order2 = [str(card) for card in deck.cards]

        assert order1 != order2
