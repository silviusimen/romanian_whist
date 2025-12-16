#!/usr/bin/env python3
"""
Demo script showing key features of Romanian Whist
"""

from romanian_whist import Card, Rank, Suit, Player, ConsoleUI

def demo_card_display():
    """Demonstrate card display functionality."""
    print("=== Romanian Whist - Card Display Demo ===\n")
    
    # Create some sample cards
    cards = [
        Card(Rank.ACE, Suit.SPADES),
        Card(Rank.KING, Suit.HEARTS),
        Card(Rank.QUEEN, Suit.DIAMONDS),
        Card(Rank.JACK, Suit.CLUBS),
        Card(Rank.TEN, Suit.SPADES),
        Card(Rank.NINE, Suit.HEARTS),
        Card(Rank.EIGHT, Suit.DIAMONDS)
    ]
    
    # Show hand display
    ConsoleUI.display_hand(cards, "Sample Hand", True)
    
    print("\nCompact display:")
    for i, card in enumerate(cards, 1):
        print(f"  [{i}] {card}")
    
    print("\nDetailed display:")
    for i, card in enumerate(cards, 1):
        print(f"  [{i}] {card.detailed_str()}")
    
    print("\nCard symbols used:")
    for suit in Suit:
        print(f"  {suit.name}: {suit.value}")
    
    print(f"\nCard ranking (high to low): {', '.join(rank.display for rank in sorted(Rank, key=lambda r: r.rank_value, reverse=True))}")

def demo_scoring():
    """Demonstrate scoring system."""
    print("\n=== Scoring System Demo ===\n")
    
    examples = [
        (3, 3, "Made exactly", 5 + 3),  # 5 + bid
        (2, 3, "1 overtrick", -1),      # -1 per difference
        (4, 3, "1 undertrick", -1),     # -1 per difference
        (1, 3, "2 undertricks", -2),    # -2 for 2 difference
        (0, 2, "2 overtricks", -2),     # -2 for 2 difference
    ]
    
    print("Bid | Took | Result       | Points")
    print("----|------|------------- |-------")
    for bid, took, result, points in examples:
        print(f" {bid:2} |  {took:2}  | {result:12} | {points:+6}")
    
    print("\nScoring Rules:")
    print("• Made exactly: +5 + bid points")
    print("• Missed by N: -N points")

def demo_game_pattern():
    """Show game pattern for different player counts."""
    print("\n=== Game Patterns Demo ===\n")
    
    def show_pattern(players, pattern_name):
        if pattern_name == "1-8-1":
            sequence = []
            sequence.extend([1] * players)      # Start with 1-card hands
            sequence.extend(range(2, 9))        # Increase to 8
            sequence.extend([8] * players)      # 8-card hands
            sequence.extend(range(7, 0, -1))    # Decrease to 1
            sequence.extend([1] * players)      # End with 1-card hands
        else:  # "8-1-8"
            sequence = []
            sequence.extend([8] * players)      # Start with 8-card hands
            sequence.extend(range(7, 0, -1))    # Decrease to 1
            sequence.extend([1] * players)      # 1-card hands
            sequence.extend(range(2, 9))        # Increase to 8
            sequence.extend([8] * players)      # End with 8-card hands
        
        print(f"{pattern_name} pattern ({players} players, {len(sequence)} hands):")
        print("  " + "-".join(str(x) for x in sequence))
    
    for players in [3, 4, 5]:
        show_pattern(players, "1-8-1")
        show_pattern(players, "8-1-8")
        print()

if __name__ == "__main__":
    demo_card_display()
    demo_scoring()
    demo_game_pattern()
    
    print("\n=== Ready to Play! ===")
    print("Run: python3 romanian_whist.py")
    print("Enjoy your game!")