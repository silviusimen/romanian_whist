# Romanian Whist

A console-based implementation of Romanian Whist card game for 3-6 players with AI opponents.

## Game Rules

Romanian Whist is a trick-taking card game where players must bid exactly how many tricks they will take in each hand. The key features are:

- **Variable Hand Sizes**: Each hand has a different number of cards (1-8-1 or 8-1-8 pattern)
- **Exact Bidding**: You must predict exactly how many tricks you'll win
- **Bidding Constraint**: The sum of all bids cannot equal the number of cards dealt
- **Trump Cards**: Determined by the next card after dealing (except 8-card hands)
- **Scoring**: +5 + bid points for exact success, -1 point per trick difference for failures

References:
* [https://www.pagat.com/exact/romwhist.html](https://www.pagat.com/exact/romwhist.html)
* [https://en.wikipedia.org/wiki/Romanian_whist](https://en.wikipedia.org/wiki/Romanian_whist)

## Features

### Console UI
- **Clear Table Display**: See all players, their hands, bids, and scores
- **Colorized Cards**: Red suits (♥♦) in red, black suits (♠♣) in default color
- **Card Selection**: Easy numbered card selection system
- **Visual Feedback**: Clear display of current trick, trump suit, and game state
- **Enhanced Headers**: Colored headers and important game messages
- **Score Tracking**: Traditional Romanian Whist scoring table

### Game Mechanics
- Support for 3-6 players (4-6 recommended)
- Choice of 1-8-1 or 8-1-8 dealing patterns
- Intelligent AI opponents with basic strategy
- Legal play enforcement (must follow suit, then trump, then discard)
- Proper trump handling and trick-taking rules

### User Experience
- Intuitive card numbering for selection
- Clear bidding phase with constraint validation
- Real-time game state display
- Colorized interface with automatic color detection
- Cross-platform color support (Windows/Linux/macOS)
- Comprehensive final scoring

## Installation & Running

```bash
# Clone or download the game
git clone <repository-url>
cd whist

# Run the game (requires Python 3.7+)
python romanian_whist.py

# Or use command line options for quick start
python romanian_whist.py --quick                    # All defaults
python romanian_whist.py -p 4 -g 1 -n "Alice"      # 4 players, 1-8-1, name Alice
python romanian_whist.py --players 3 --pattern 2   # 3 players, 8-1-8 pattern

# Or use Makefile shortcuts (recommended)
make quick                                          # Fastest way to start
make play-3                                         # 3-player game
make play-6                                         # 6-player game
make help                                           # Show all available commands
```

### Makefile Commands

The project includes a Makefile with convenient shortcuts:

**Game Commands:**
- `make play` - Interactive game setup
- `make quick` - Quick start (4 players, 1-8-1, "Human")
- `make play-3` - 3-player game with 8-1-8 pattern
- `make play-6` - 6-player game with 1-8-1 pattern

**Development Commands:**
- `make test` - Run test suite
- `make demo` - Show features demo
- `make check` - Run tests + linting
- `make clean` - Clean temporary files

### Command Line Options

```
  -h, --help            Show help message
  -p, --players {3,4,5,6}
                        Number of players (default: interactive prompt)
  -g, --pattern {1,2}   Game pattern: 1 for 1-8-1, 2 for 8-1-8
  -n, --name NAME       Your player name
  --quick               Quick start with defaults (4 players, 1-8-1, "Human")
  --version             Show version number
```

No additional dependencies required - uses only Python standard library.

## How to Play

1. **Setup**: Choose number of players (3-6) and dealing pattern
2. **Each Hand**:
   - Cards are dealt according to the pattern
   - Trump suit is revealed (if applicable)
   - Players bid how many tricks they'll take
   - Play all tricks following suit/trump rules
   - Score based on bid accuracy

3. **Scoring**:
   - **Success** (bid = tricks taken): +5 + bid points
   - **Failure**: -1 point per trick difference

4. **Winning**: Player with highest score after all hands wins

## Game Controls

- **Bidding**: Enter number of tricks you think you'll win
- **Card Play**: Enter card number (1-N) to play that card
- **Legal Plays**: Game enforces suit-following, trump, and discard rules

## Strategy Tips

1. **Bidding**: Count your high cards, trumps, and void suits
2. **Playing**: 
   - Lead with medium strength cards
   - Try to win when you need tricks
   - Play low when you have enough tricks
   - Use trumps wisely
3. **Late Game**: Track remaining cards and adjust play

## Example Game Flow

```
BIDDING - Hand 5
Trump: ♠
Cards dealt: 3

Your Hand:
  [ 1]  [ 2]  [ 3]
   A♠   K♥   9♦

Current total bids: 2
Enter your bid (0-3): 2

CURRENT TRICK
  Alice: Q♠
  Bob: J♠
  → Select card (1-3): 1
  You play: A♠

Trick won by You
```

## Game Variations

The implementation includes the standard Romanian Whist rules. Future versions could add:

- Forehead play for 1-card hands
- Blind bidding variants
- Alternative scoring systems
- Tournament mode

## Technical Details

- **Language**: Python 3.7+
- **Architecture**: Object-oriented with clear separation of game logic and UI
- **AI**: Simple but effective strategy for computer opponents
- **Display**: Console-based with clear formatting and user feedback

Enjoy playing Romanian Whist!