#!/usr/bin/env python3
"""
Simple test script for Romanian Whist to verify core functionality
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from romanian_whist import Card, Rank, Suit, Player, RomanianWhistGame, GameSettings

def test_card_creation():
    """Test basic card functionality."""
    print("Testing card creation...")
    
    card = Card(Rank.ACE, Suit.SPADES)
    assert card.plain_str() == "A♠", f"Expected 'A♠', got '{card.plain_str()}'"
    assert card.rank.rank_value == 14, f"Expected 14, got {card.rank.rank_value}"
    
    # Test comparison
    ace = Card(Rank.ACE, Suit.HEARTS)
    king = Card(Rank.KING, Suit.HEARTS) 
    assert ace.rank > king.rank, "Ace should be higher than King"
    
    # Test color display (should contain color codes or be plain)
    red_card = Card(Rank.KING, Suit.HEARTS)
    black_card = Card(Rank.KING, Suit.SPADES)
    
    # The detailed strings should be different or contain the card info
    assert "K♥" in red_card.detailed_str(), "Red card should contain suit symbol"
    assert "K♠" in black_card.detailed_str(), "Black card should contain suit symbol"
    
    print("✓ Card creation tests passed")

def test_player_functionality():
    """Test player object."""
    print("Testing player functionality...")
    
    player = Player("TestPlayer", is_human=True)
    assert player.name == "TestPlayer"
    assert player.is_human == True
    assert player.score == 0
    assert len(player.hand) == 0
    
    # Test reset
    player.bid = 3
    player.tricks_won = 2
    player.hand.append(Card(Rank.ACE, Suit.SPADES))
    
    player.reset_for_hand()
    assert player.bid == None
    assert player.tricks_won == 0
    assert len(player.hand) == 0
    
    print("✓ Player functionality tests passed")

def test_game_patterns():
    """Test game pattern generation."""
    print("Testing game patterns...")
    
    # Test 1-8-1 pattern with 4 players
    settings = GameSettings(num_players=4, pattern="1-8-1")
    game = RomanianWhistGame.__new__(RomanianWhistGame)
    game.settings = settings
    
    sequence = game._get_hand_sequence()
    
    # Should start and end with 1-card hands for each player
    assert sequence[:4] == [1, 1, 1, 1], f"Expected [1,1,1,1] at start, got {sequence[:4]}"
    assert sequence[-4:] == [1, 1, 1, 1], f"Expected [1,1,1,1] at end, got {sequence[-4:]}"
    
    # Should have 8-card hands in the middle
    eight_count = sequence.count(8)
    assert eight_count == 4, f"Expected 4 eight-card hands, got {eight_count}"
    
    print("✓ Game pattern tests passed")

def test_legal_plays():
    """Test legal play determination."""
    print("Testing legal play logic...")
    
    settings = GameSettings(num_players=3)
    game = RomanianWhistGame.__new__(RomanianWhistGame)
    game.settings = settings
    game.current_trick = []
    game.trump = Card(Rank.KING, Suit.SPADES)  # Spades are trump
    
    player = Player("TestPlayer")
    player.hand = [
        Card(Rank.ACE, Suit.HEARTS),
        Card(Rank.KING, Suit.HEARTS),
        Card(Rank.QUEEN, Suit.SPADES),  # Trump
        Card(Rank.JACK, Suit.DIAMONDS)
    ]
    
    # Test 1: Leading (can play any card)
    legal = game._get_legal_plays(player)
    assert len(legal) == 4, f"When leading, should be able to play any card, got {len(legal)}"
    
    # Test 2: Must follow suit
    game.current_trick = [(Player("Other"), Card(Rank.TEN, Suit.HEARTS))]  # Hearts led
    legal = game._get_legal_plays(player)
    hearts = [c for c in legal if c.suit == Suit.HEARTS]
    assert len(hearts) == 2, f"Should have 2 hearts available, got {len(hearts)}"
    assert len(legal) == 2, f"Should only be able to play hearts, got {len(legal)}"
    
    # Test 3: No hearts, must trump
    player.hand = [
        Card(Rank.QUEEN, Suit.SPADES),  # Trump
        Card(Rank.JACK, Suit.DIAMONDS),
        Card(Rank.TEN, Suit.CLUBS)
    ]
    game.current_trick = [(Player("Other"), Card(Rank.ACE, Suit.HEARTS))]  # Hearts led
    legal = game._get_legal_plays(player)
    assert len(legal) == 1, f"Should only be able to play trump, got {len(legal)}"
    assert legal[0].suit == Suit.SPADES, f"Should be spade (trump), got {legal[0].suit}"
    
    print("✓ Legal play tests passed")

def run_all_tests():
    """Run all tests."""
    print("Running Romanian Whist tests...\n")
    
    try:
        test_card_creation()
        test_player_functionality() 
        test_game_patterns()
        test_legal_plays()
        
        print("\n🎉 All tests passed! The game is ready to play.")
        return True
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)