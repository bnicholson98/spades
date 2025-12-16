import pytest
from src.player import Player, HumanPlayer, BotPlayer, Difficulty
from src.card import Card, Suit


class TestPlayer:
    """Unit tests for Player base class."""

    def test_player_initialization(self):
        # Player initializes with name and position
        player = HumanPlayer("Alice", 0)
        assert player.name == "Alice"
        assert player.position == 0
        assert player.hand == []
        assert player.bid is None
        assert player.tricks_won == 0

    def test_receive_cards(self):
        # Player can receive cards
        player = HumanPlayer("Bob", 1)
        cards = [Card(10, Suit.HEARTS), Card(11, Suit.SPADES)]
        player.receive_cards(cards)

        assert len(player.hand) == 2
        assert cards[0] in player.hand
        assert cards[1] in player.hand

    def test_receive_cards_sorts_hand(self):
        # Receiving cards sorts the hand
        player = HumanPlayer("Carol", 2)
        cards = [Card(14, Suit.HEARTS), Card(2, Suit.CLUBS), Card(10, Suit.SPADES)]
        player.receive_cards(cards)

        assert player.hand == sorted(cards)

    def test_remove_card(self):
        # Player can remove card from hand
        player = HumanPlayer("Dave", 3)
        card = Card(10, Suit.HEARTS)
        player.hand = [card, Card(11, Suit.SPADES)]

        player.remove_card(card)
        assert card not in player.hand
        assert len(player.hand) == 1

    def test_remove_card_not_in_hand(self):
        # Removing non-existent card raises ValueError
        player = HumanPlayer("Eve", 0)
        player.hand = [Card(10, Suit.HEARTS)]

        with pytest.raises(ValueError):
            player.remove_card(Card(11, Suit.SPADES))

    def test_reset_for_round(self):
        # Reset clears hand, bid, and tricks
        player = HumanPlayer("Frank", 1)
        player.hand = [Card(10, Suit.HEARTS)]
        player.bid = 5
        player.tricks_won = 3

        player.reset_for_round()

        assert player.hand == []
        assert player.bid is None
        assert player.tricks_won == 0

    def test_get_valid_cards_no_led_suit_spades_broken(self):
        # All cards valid when no led suit and spades broken
        player = HumanPlayer("Grace", 0)
        player.hand = [Card(10, Suit.HEARTS), Card(11, Suit.SPADES)]

        valid = player.get_valid_cards(None, True)
        assert len(valid) == 2

    def test_get_valid_cards_no_led_suit_spades_not_broken(self):
        # Non-spades valid when spades not broken
        player = HumanPlayer("Hank", 1)
        player.hand = [Card(10, Suit.HEARTS), Card(11, Suit.SPADES)]

        valid = player.get_valid_cards(None, False)
        assert len(valid) == 1
        assert valid[0].suit != Suit.SPADES

    def test_get_valid_cards_only_spades_not_broken(self):
        # Can play spades if only option
        player = HumanPlayer("Ivy", 2)
        player.hand = [Card(10, Suit.SPADES), Card(11, Suit.SPADES)]

        valid = player.get_valid_cards(None, False)
        assert len(valid) == 2

    def test_get_valid_cards_must_follow_suit(self):
        # Must follow led suit if possible
        player = HumanPlayer("Jack", 3)
        player.hand = [
            Card(10, Suit.HEARTS),
            Card(11, Suit.HEARTS),
            Card(5, Suit.SPADES)
        ]

        valid = player.get_valid_cards(Suit.HEARTS, True)
        assert len(valid) == 2
        assert all(c.suit == Suit.HEARTS for c in valid)

    def test_get_valid_cards_cannot_follow_suit(self):
        # Can play any card if cannot follow suit
        player = HumanPlayer("Kate", 0)
        player.hand = [Card(10, Suit.DIAMONDS), Card(11, Suit.SPADES)]

        valid = player.get_valid_cards(Suit.HEARTS, True)
        assert len(valid) == 2


class TestBotPlayer:
    """Unit tests for BotPlayer class."""

    def test_bot_initialization(self):
        # Bot initializes with difficulty
        bot = BotPlayer("Bot1", 0, Difficulty.EASY)
        assert bot.name == "Bot1"
        assert bot.position == 0
        assert bot.difficulty == Difficulty.EASY

    def test_easy_bot_bid(self):
        # Easy bot bids based on high cards
        bot = BotPlayer("EasyBot", 0, Difficulty.EASY)
        bot.hand = [
            Card(14, Suit.SPADES),
            Card(13, Suit.SPADES),
            Card(14, Suit.HEARTS),
            Card(2, Suit.CLUBS)
        ]

        bid = bot.make_bid([None, None, None, None])
        assert 0 <= bid <= 13
        assert bid >= 2

    def test_medium_bot_bid(self):
        # Medium bot considers suit distribution
        bot = BotPlayer("MediumBot", 1, Difficulty.MEDIUM)
        bot.hand = [
            Card(14, Suit.SPADES),
            Card(13, Suit.SPADES),
            Card(2, Suit.HEARTS)
        ]

        bid = bot.make_bid([None, None, None, None])
        assert 0 <= bid <= 13

    def test_hard_bot_bid(self):
        # Hard bot performs advanced evaluation
        bot = BotPlayer("HardBot", 2, Difficulty.HARD)
        bot.hand = [
            Card(14, Suit.SPADES),
            Card(13, Suit.SPADES),
            Card(12, Suit.SPADES),
            Card(14, Suit.HEARTS)
        ]

        bid = bot.make_bid([None, None, None, None])
        assert 0 <= bid <= 13
        assert bid >= 3

    def test_easy_bot_plays_valid_card(self):
        # Easy bot plays random valid card
        bot = BotPlayer("EasyBot", 0, Difficulty.EASY)
        bot.hand = [Card(10, Suit.HEARTS), Card(11, Suit.SPADES)]

        card = bot.play_card(None, [], True)
        assert card in [Card(10, Suit.HEARTS), Card(11, Suit.SPADES)]

    def test_medium_bot_plays_valid_card(self):
        # Medium bot plays strategically
        bot = BotPlayer("MediumBot", 1, Difficulty.MEDIUM)
        bot.hand = [Card(10, Suit.HEARTS), Card(11, Suit.HEARTS)]

        card = bot.play_card(Suit.HEARTS, [], True)
        assert card.suit == Suit.HEARTS

    def test_hard_bot_plays_valid_card(self):
        # Hard bot considers partner position
        bot = BotPlayer("HardBot", 2, Difficulty.HARD)
        bot.hand = [Card(10, Suit.HEARTS), Card(11, Suit.HEARTS)]

        card = bot.play_card(Suit.HEARTS, [(0, Card(12, Suit.HEARTS))], True)
        assert card.suit == Suit.HEARTS

    def test_bot_follows_suit_rules(self):
        # Bot follows suit when required
        bot = BotPlayer("TestBot", 0, Difficulty.MEDIUM)
        bot.hand = [
            Card(10, Suit.HEARTS),
            Card(11, Suit.HEARTS),
            Card(5, Suit.SPADES)
        ]

        card = bot.play_card(Suit.HEARTS, [], True)
        assert card.suit == Suit.HEARTS

    def test_bot_bid_range_valid(self):
        # Bot bids are always in valid range
        for difficulty in Difficulty:
            bot = BotPlayer("TestBot", 0, difficulty)
            bot.hand = [Card(i, Suit.HEARTS) for i in range(2, 15)]

            bid = bot.make_bid([None, None, None, None])
            assert 0 <= bid <= 13
