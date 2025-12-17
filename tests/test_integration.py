import pytest
from src.game import SpadesGame
from src.player import BotPlayer, Difficulty
from src.card import Suit


class TestIntegration:
    """Integration tests for complete game flow."""

    def test_full_game_run(self):
        # Complete game runs from start to finish
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.MEDIUM),
            BotPlayer("Bot3", 2, Difficulty.HARD),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players, winning_score=100)

        rounds_played = 0
        max_rounds = 50

        while game.get_winner() is None and rounds_played < max_rounds:
            game.start_new_round()

            for player in players:
                assert len(player.hand) == 13

            game.collect_bids()

            for player in players:
                assert player.bid is not None
                assert 0 <= player.bid <= 13

            lead_position = (game.dealer_position + 1) % 4

            for trick_num in range(13):
                lead_position = game.play_trick(lead_position)

                assert 0 <= lead_position < 4
                assert len(game.current_trick) == 4

            total_tricks = sum(p.tricks_won for p in players)
            assert total_tricks == 13

            game.apply_round_score()
            game.advance_dealer()

            rounds_played += 1

        assert game.get_winner() is not None
        assert rounds_played < max_rounds

    def test_multiple_complete_rounds(self):
        # Multiple rounds can be played successfully
        players = [
            BotPlayer("Bot1", 0, Difficulty.MEDIUM),
            BotPlayer("Bot2", 1, Difficulty.MEDIUM),
            BotPlayer("Bot3", 2, Difficulty.MEDIUM),
            BotPlayer("Bot4", 3, Difficulty.MEDIUM)
        ]

        game = SpadesGame(players, winning_score=500)

        for _ in range(5):
            game.start_new_round()
            game.collect_bids()

            lead_position = (game.dealer_position + 1) % 4
            for _ in range(13):
                lead_position = game.play_trick(lead_position)

            game.apply_round_score()
            game.advance_dealer()

        assert game.round_number == 5

    def test_spades_break_during_game(self):
        # Spades break flag works correctly during game
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.EASY),
            BotPlayer("Bot3", 2, Difficulty.EASY),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players)
        game.start_new_round()

        assert game.spades_broken is False

        lead_position = 0
        for trick_num in range(13):
            lead_position = game.play_trick(lead_position)

            if any(card.suit == Suit.SPADES for _, card in game.current_trick):
                assert game.spades_broken is True
                break

    def test_scoring_accumulates_correctly(self):
        # Scores accumulate correctly over multiple rounds
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.EASY),
            BotPlayer("Bot3", 2, Difficulty.EASY),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players, winning_score=500)

        initial_team1_score = game.team1_score
        initial_team2_score = game.team2_score

        for _ in range(3):
            game.start_new_round()
            game.collect_bids()

            lead_position = (game.dealer_position + 1) % 4
            for _ in range(13):
                lead_position = game.play_trick(lead_position)

            game.apply_round_score()
            game.advance_dealer()

        assert game.team1_score != initial_team1_score or game.team2_score != initial_team2_score

    def test_all_difficulty_levels_playable(self):
        # All bot difficulties can play together
        players = [
            BotPlayer("Easy", 0, Difficulty.EASY),
            BotPlayer("Medium", 1, Difficulty.MEDIUM),
            BotPlayer("Hard", 2, Difficulty.HARD),
            BotPlayer("Easy2", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players, winning_score=100)

        game.start_new_round()
        game.collect_bids()

        lead_position = 0
        for _ in range(13):
            lead_position = game.play_trick(lead_position)

        game.apply_round_score()

        assert True

    def test_bags_accumulate_and_penalize(self):
        # Bags accumulate and cause penalties
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.EASY),
            BotPlayer("Bot3", 2, Difficulty.EASY),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players, winning_score=1000)

        for i in range(20):
            game.start_new_round()
            game.collect_bids()

            lead_position = (game.dealer_position + 1) % 4
            for _ in range(13):
                lead_position = game.play_trick(lead_position)

            old_team1_bags = game.team1_bags
            old_team2_bags = game.team2_bags

            game.apply_round_score()

            if old_team1_bags >= 10:
                assert game.team1_bags < 10

            if old_team2_bags >= 10:
                assert game.team2_bags < 10

            game.advance_dealer()

    def test_dealer_rotates_correctly(self):
        # Dealer position rotates through all players
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.EASY),
            BotPlayer("Bot3", 2, Difficulty.EASY),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players)

        dealers = []
        for _ in range(5):
            dealers.append(game.dealer_position)
            game.advance_dealer()

        assert dealers == [0, 1, 2, 3, 0]

    def test_team_info_stays_consistent(self):
        # Team info remains consistent throughout game
        players = [
            BotPlayer("Bot1", 0, Difficulty.EASY),
            BotPlayer("Bot2", 1, Difficulty.EASY),
            BotPlayer("Bot3", 2, Difficulty.EASY),
            BotPlayer("Bot4", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players)

        team_info = game.get_team_info()

        assert team_info[1]['players'][0].position == 0
        assert team_info[1]['players'][1].position == 2
        assert team_info[2]['players'][0].position == 1
        assert team_info[2]['players'][1].position == 3

        game.start_new_round()
        game.collect_bids()

        team_info = game.get_team_info()

        assert team_info[1]['players'][0].position == 0
        assert team_info[1]['players'][1].position == 2


class TestBotDifficulty:
    """Tests to verify bot difficulty strategies."""

    def test_hard_bots_beat_medium_bots(self):
        # Hard bots should generally beat medium bots over multiple rounds
        total_rounds = 20
        team1_score = 0
        team2_score = 0

        players = [
            BotPlayer("Hard1", 0, Difficulty.HARD),
            BotPlayer("Med1", 1, Difficulty.MEDIUM),
            BotPlayer("Hard2", 2, Difficulty.HARD),
            BotPlayer("Med2", 3, Difficulty.MEDIUM)
        ]

        game = SpadesGame(players)

        for _ in range(total_rounds):
            game.start_new_round()
            game.collect_bids()

            lead_position = (game.dealer_position + 1) % 4
            for _ in range(13):
                lead_position = game.play_trick(lead_position)

            game.apply_round_score()
            game.advance_dealer()

        assert game.team1_score > game.team2_score

    def test_medium_bots_beat_easy_bots(self):
        # Medium bots should generally beat easy bots over multiple rounds
        total_rounds = 20

        players = [
            BotPlayer("Med1", 0, Difficulty.MEDIUM),
            BotPlayer("Easy1", 1, Difficulty.EASY),
            BotPlayer("Med2", 2, Difficulty.MEDIUM),
            BotPlayer("Easy2", 3, Difficulty.EASY)
        ]

        game = SpadesGame(players)

        for _ in range(total_rounds):
            game.start_new_round()
            game.collect_bids()

            lead_position = (game.dealer_position + 1) % 4
            for _ in range(13):
                lead_position = game.play_trick(lead_position)

            game.apply_round_score()
            game.advance_dealer()

        assert game.team1_score > game.team2_score
