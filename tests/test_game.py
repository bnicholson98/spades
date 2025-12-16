import pytest
from src.game import SpadesGame
from src.player import HumanPlayer, BotPlayer, Difficulty
from src.card import Card, Suit


class TestSpadesGame:
    """Unit tests for SpadesGame class."""

    def test_game_initialization(self):
        # Game initializes with 4 players
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        assert len(game.players) == 4
        assert game.winning_score == 500
        assert game.team1_score == 0
        assert game.team2_score == 0

    def test_game_requires_four_players(self):
        # Game raises error without exactly 4 players
        players = [HumanPlayer(f"Player{i}", i) for i in range(3)]

        with pytest.raises(ValueError):
            SpadesGame(players)

    def test_game_custom_winning_score(self):
        # Game can have custom winning score
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players, winning_score=300)

        assert game.winning_score == 300

    def test_start_new_round_resets_players(self):
        # Starting new round resets player states
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 5
        players[0].tricks_won = 3

        game.start_new_round()

        assert players[0].bid is None
        assert players[0].tricks_won == 0

    def test_start_new_round_deals_cards(self):
        # Starting new round deals 13 cards to each player
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.start_new_round()

        for player in players:
            assert len(player.hand) == 13

    def test_start_new_round_increments_round_number(self):
        # Round number increments each round
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        assert game.round_number == 0
        game.start_new_round()
        assert game.round_number == 1
        game.start_new_round()
        assert game.round_number == 2

    def test_collect_bids(self):
        # Collect bids from all players
        players = [BotPlayer(f"Bot{i}", i, Difficulty.EASY) for i in range(4)]
        game = SpadesGame(players)
        game.start_new_round()

        game.collect_bids()

        for player in players:
            assert player.bid is not None
            assert 0 <= player.bid <= 13

    def test_play_trick_returns_winner(self):
        # Play trick returns position of winner
        players = [BotPlayer(f"Bot{i}", i, Difficulty.EASY) for i in range(4)]
        game = SpadesGame(players)
        game.start_new_round()

        winner = game.play_trick(0)

        assert 0 <= winner < 4
        assert len(game.current_trick) == 4

    def test_play_trick_increments_winner_tricks(self):
        # Trick winner gets trick counted
        players = [BotPlayer(f"Bot{i}", i, Difficulty.EASY) for i in range(4)]
        game = SpadesGame(players)
        game.start_new_round()

        winner = game.play_trick(0)

        assert game.players[winner].tricks_won == 1

    def test_play_trick_breaks_spades(self):
        # Playing spade as discard breaks spades
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.players[0].hand = [Card(2, Suit.HEARTS)]
        game.players[1].hand = [Card(3, Suit.SPADES)]
        game.players[2].hand = [Card(4, Suit.HEARTS)]
        game.players[3].hand = [Card(5, Suit.HEARTS)]

        assert game.spades_broken is False
        game.play_trick(0)
        assert game.spades_broken is True

    def test_determine_trick_winner_highest_led_suit(self):
        # Highest card of led suit wins
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.current_trick = [
            (0, Card(10, Suit.HEARTS)),
            (1, Card(12, Suit.HEARTS)),
            (2, Card(5, Suit.HEARTS)),
            (3, Card(8, Suit.HEARTS))
        ]

        winner = game._determine_trick_winner(Suit.HEARTS)
        assert winner == 1

    def test_determine_trick_winner_spade_trumps(self):
        # Spade beats any other suit
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.current_trick = [
            (0, Card(14, Suit.HEARTS)),
            (1, Card(2, Suit.SPADES)),
            (2, Card(10, Suit.HEARTS)),
            (3, Card(13, Suit.HEARTS))
        ]

        winner = game._determine_trick_winner(Suit.HEARTS)
        assert winner == 1

    def test_card_beats_spade_vs_non_spade(self):
        # Spade beats non-spade
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        result = game._card_beats(
            Card(2, Suit.SPADES),
            Card(14, Suit.HEARTS),
            Suit.HEARTS
        )
        assert result is True

    def test_card_beats_led_suit(self):
        # Led suit beats non-led non-spade
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        result = game._card_beats(
            Card(2, Suit.HEARTS),
            Card(14, Suit.DIAMONDS),
            Suit.HEARTS
        )
        assert result is True

    def test_calculate_round_score_made_bid(self):
        # Team making bid gets points
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 3
        players[2].bid = 2
        players[0].tricks_won = 3
        players[2].tricks_won = 2

        players[1].bid = 4
        players[3].bid = 3
        players[1].tricks_won = 4
        players[3].tricks_won = 3

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == 50
        assert team2_points == 70
        assert team1_bags == 0
        assert team2_bags == 0

    def test_calculate_round_score_with_bags(self):
        # Overtricks count as bags
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 3
        players[2].bid = 2
        players[0].tricks_won = 4
        players[2].tricks_won = 3

        players[1].bid = 3
        players[3].bid = 3
        players[1].tricks_won = 3
        players[3].tricks_won = 0

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == 52
        assert team1_bags == 2

    def test_calculate_round_score_missed_bid(self):
        # Missing bid gives negative points
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 5
        players[2].bid = 3
        players[0].tricks_won = 3
        players[2].tricks_won = 2

        players[1].bid = 3
        players[3].bid = 2
        players[1].tricks_won = 5
        players[3].tricks_won = 3

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == -80

    def test_apply_round_score(self):
        # Score is applied to team totals
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 5
        players[2].bid = 3
        players[0].tricks_won = 5
        players[2].tricks_won = 3

        players[1].bid = 2
        players[3].bid = 3
        players[1].tricks_won = 2
        players[3].tricks_won = 3

        game.apply_round_score()

        assert game.team1_score == 80
        assert game.team2_score == 50

    def test_apply_round_score_bag_penalty(self):
        # 10 bags gives 100 point penalty
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.team1_bags = 8

        players[0].bid = 2
        players[2].bid = 2
        players[0].tricks_won = 4
        players[2].tricks_won = 3

        players[1].bid = 3
        players[3].bid = 3
        players[1].tricks_won = 3
        players[3].tricks_won = 0

        game.apply_round_score()

        assert game.team1_bags == 1
        assert game.team1_score == -57

    def test_get_winner_no_winner(self):
        # No winner when scores below winning score
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players, winning_score=500)

        game.team1_score = 300
        game.team2_score = 250

        assert game.get_winner() is None

    def test_get_winner_team1_wins(self):
        # Team 1 wins when reaching score first
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players, winning_score=500)

        game.team1_score = 510
        game.team2_score = 450

        assert game.get_winner() == 1

    def test_get_winner_team2_wins(self):
        # Team 2 wins when reaching score first
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players, winning_score=500)

        game.team1_score = 450
        game.team2_score = 520

        assert game.get_winner() == 2

    def test_get_winner_both_over_higher_wins(self):
        # Higher score wins when both over target
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players, winning_score=500)

        game.team1_score = 510
        game.team2_score = 520

        assert game.get_winner() == 2

    def test_get_team_info(self):
        # Team info contains correct information
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 3
        players[2].bid = 2
        game.team1_score = 100
        game.team1_bags = 3

        info = game.get_team_info()

        assert info[1]['score'] == 100
        assert info[1]['bags'] == 3
        assert info[1]['bid'] == 5
        assert len(info[1]['players']) == 2

    def test_advance_dealer(self):
        # Dealer position advances
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        assert game.dealer_position == 0
        game.advance_dealer()
        assert game.dealer_position == 1
        game.advance_dealer()
        assert game.dealer_position == 2

    def test_advance_dealer_wraps_around(self):
        # Dealer position wraps to 0 after 3
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        game.dealer_position = 3
        game.advance_dealer()
        assert game.dealer_position == 0

    def test_nil_bid_successful(self):
        # Successful nil bid awards 100 points per player
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 0
        players[2].bid = 0
        players[0].tricks_won = 0
        players[2].tricks_won = 0

        players[1].bid = 5
        players[3].bid = 5
        players[1].tricks_won = 7
        players[3].tricks_won = 6

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == 200
        assert team1_bags == 0

    def test_nil_bid_failed(self):
        # Failed nil bid penalizes 100 points per player
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 0
        players[2].bid = 0
        players[0].tricks_won = 1
        players[2].tricks_won = 2

        players[1].bid = 5
        players[3].bid = 5
        players[1].tricks_won = 5
        players[3].tricks_won = 5

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == -200
        assert team1_bags == 0

    def test_nil_bid_mixed_successful(self):
        # One nil bid and one regular bid both successful
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 0
        players[2].bid = 5
        players[0].tricks_won = 0
        players[2].tricks_won = 6

        players[1].bid = 6
        players[3].bid = 0
        players[1].tricks_won = 7
        players[3].tricks_won = 0

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == 151
        assert team1_bags == 1
        assert team2_points == 161
        assert team2_bags == 1

    def test_nil_bid_mixed_failed_nil(self):
        # Nil fails but team makes regular bid with nil tricks
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].bid = 0
        players[2].bid = 5
        players[0].tricks_won = 2
        players[2].tricks_won = 4

        players[1].bid = 6
        players[3].bid = 0
        players[1].tricks_won = 6
        players[3].tricks_won = 1

        team1_points, team2_points, team1_bags, team2_bags = game.calculate_round_score()

        assert team1_points == -49
        assert team1_bags == 1
        assert team2_points == -39
        assert team2_bags == 1

    def test_spades_broken_when_discarded(self):
        # Spades break when played as discard
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)

        players[0].hand = [Card(2, Suit.HEARTS)]
        players[1].hand = [Card(3, Suit.SPADES)]
        players[2].hand = [Card(4, Suit.HEARTS)]
        players[3].hand = [Card(5, Suit.HEARTS)]

        assert game.spades_broken is False
        game.play_trick(0)
        assert game.spades_broken is True

    def test_spades_not_broken_when_led(self):
        # Spades don't break when led (already broken or forced)
        players = [HumanPlayer(f"Player{i}", i) for i in range(4)]
        game = SpadesGame(players)
        game.spades_broken = True

        players[0].hand = [Card(2, Suit.SPADES)]
        players[1].hand = [Card(3, Suit.SPADES)]
        players[2].hand = [Card(4, Suit.SPADES)]
        players[3].hand = [Card(5, Suit.SPADES)]

        game.spades_broken = False
        game.play_trick(0)
        assert game.spades_broken is False
