# Project Structure

```
whist/
├── romanian_whist.py      # Main game implementation
├── demo.py               # Feature demonstration
├── test_game.py          # Test suite
└── README.md            # Documentation
```

# Files Created

1. **`romanian_whist.py`** - Complete Romanian Whist implementation with:
   - Full game logic following official rules
   - Console UI with excellent UX
   - AI opponents with basic strategy
   - Support for 3-6 players
   - Both 1-8-1 and 8-1-8 game patterns
   - Proper scoring, bidding, and trick-taking mechanics

2. **`demo.py`** - Showcases key features:
   - Card display system
   - Scoring examples
   - Game pattern visualization

3. **`test_game.py`** - Test suite verifying:
   - Card creation and comparison
   - Player functionality
   - Game pattern generation
   - Legal play logic

4. **`README.md`** - Comprehensive documentation

# Key Features Implemented

## Console UX Design (as requested)
- **Card Display**: Numbered selection with Unicode suits
- **Table Layout**: Clear view of all players, hands, bids, scores
- **Game State**: Current trick, trump suit, turn indicators  
- **Input Handling**: Intuitive card selection and bidding
- **Legal Play**: Automatic constraint enforcement

## Romanian Whist Rules
- Variable hand sizes (1-8 cards) with two pattern options
- Exact bidding with constraint (total bids ≠ cards dealt)
- Trump suit determination (except 8-card hands)
- Proper trick-taking with suit following rules
- Accurate scoring: +5+bid for exact, -1 per difference

## Technical Quality
- Object-oriented design with clean separation
- Comprehensive error handling and input validation
- Efficient AI strategy for computer opponents
- Full test coverage of core functionality
- Cross-platform compatibility (Windows/Linux/Mac)

# Usage

```bash
# Play the game
python3 romanian_whist.py

# See demos
python3 demo.py

# Run tests
python3 test_game.py
```

The implementation provides an excellent console-based Romanian Whist experience with all the UX features you requested for card viewing, ordering, selection, and table rendering!