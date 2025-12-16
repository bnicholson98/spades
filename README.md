# Spades - Terminal Card Game

A feature-rich Python terminal implementation of the classic card game Spades with advanced UI using the Rich library.

## Features

- **4-Player Game**: Always 4 players (2 teams of 2)
- **Flexible Players**: Any combination of human and bot players
- **Bot Difficulty Levels**: Easy, Medium, and Hard AI opponents
- **Advanced Terminal UI**: Beautiful, colorful interface using Rich library
- **Complete Spades Rules**: Full implementation including bidding, tricks, bags, and penalties
- **Comprehensive Testing**: Extensive unit and integration tests

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Play

### Starting the Game

Run the game:
```bash
python main.py
```

### Game Setup

1. Configure each of the 4 players:
   - Choose "human" or "bot"
   - Set player name
   - For bots, select difficulty: easy, medium, or hard

2. Set winning score (default: 500 points)

### Game Rules

#### Teams
- **Team 1**: North (Player 1) and South (Player 3)
- **Team 2**: East (Player 2) and West (Player 4)

#### Bidding Phase
Each player bids how many tricks they expect to win (0-13). Teams must meet or exceed their combined bid.

#### Playing Phase
- Players must follow suit if possible
- Spades are trump cards (beat all other suits)
- Spades cannot lead until "broken" (played when unable to follow suit)
- If you can't follow suit, you can play any card
- Highest card of led suit wins (unless trumped by spade)

#### Scoring
- **Made Bid**: 10 points per bid trick + 1 point per overtrick (bag)
- **Failed Bid**: -10 points per bid trick
- **Nil Bid (0)**: +100 points if successful (win 0 tricks), -100 if failed
- **Bag Penalty**: Every 10 bags = -100 points (bags reset to 0)

#### Winning
First team to reach the winning score wins!

## Bot Difficulty Levels

### Easy
- Simple bidding based on high cards
- Random card selection from valid plays
- Good for beginners

### Medium
- Considers suit distribution in bidding
- Plays strategically to win or dump low cards
- Balanced challenge

### Hard
- Advanced hand evaluation for bidding
- Considers partner position
- Attempts to preserve/win strategic tricks
- Challenging opponent

## Running Tests

Run all tests:
```bash
pytest
```

Run specific test file:
```bash
pytest tests/test_card.py
pytest tests/test_deck.py
pytest tests/test_player.py
pytest tests/test_game.py
pytest tests/test_integration.py
```

Run with verbose output:
```bash
pytest -v
```

## Project Structure

```
.
├── src/                    # Source code
│   ├── card.py            # Card and Suit classes
│   ├── deck.py            # Deck management
│   ├── player.py          # Player classes (Human and Bot)
│   ├── game.py            # Core game logic
│   ├── game_controller.py # Game flow controller
│   └── ui.py              # Terminal UI with Rich
├── tests/                  # Test files
│   ├── test_card.py       # Card unit tests
│   ├── test_deck.py       # Deck unit tests
│   ├── test_player.py     # Player unit tests
│   ├── test_game.py       # Game logic unit tests
│   └── test_integration.py # Integration tests
├── main.py                 # Entry point
├── demo.py                 # Demo with all bots
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
├── Claude.md              # Development guidelines
└── README.md              # This file
```

## Code Style

This project follows specific coding conventions:
- **No inline comments** in production code
- **Docstrings only** (Google style) for documentation
- See `Claude.md` for complete guidelines

## Examples

### All Human Players
```
Player 1 - North (Team 1): human, Alice
Player 2 - East (Team 2): human, Bob
Player 3 - South (Team 1): human, Carol
Player 4 - West (Team 2): human, Dave
```

### Mixed Players
```
Player 1 - North (Team 1): human, Alice
Player 2 - East (Team 2): bot, EasyBot (easy)
Player 3 - South (Team 1): bot, HardBot (hard)
Player 4 - West (Team 2): bot, MediumBot (medium)
```

### All Bots (Watch AI Play)
```
Player 1 - North (Team 1): bot, Bot1 (hard)
Player 2 - East (Team 2): bot, Bot2 (hard)
Player 3 - South (Team 1): bot, Bot3 (medium)
Player 4 - West (Team 2): bot, Bot4 (medium)
```

## Tips for Playing

1. **Bidding**: Count your high spades and aces carefully
2. **Leading**: Lead from your strong suits to force out high cards
3. **Following**: Save high cards when your partner is winning
4. **Bags**: Try to avoid overtricks - they accumulate penalties
5. **Communication**: Remember your partner's bids and adjust play accordingly

## Troubleshooting

### Rich library not displaying colors correctly
Ensure your terminal supports ANSI colors. Most modern terminals do.

### Game freezing or crashing
Check that all dependencies are installed correctly:
```bash
pip install -r requirements.txt --upgrade
```

## License

This is a personal project for educational and entertainment purposes.

## Contributing

This project follows the guidelines in `Claude.md`. All code must include docstrings and comprehensive tests.
