#!/usr/bin/env python3
"""
Romanian Whist Card Game
A console-based implementation for 3-6 players with AI opponents.
"""

import random
import sys
import argparse
import os
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Union
from enum import Enum
import time

class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[91m'
    BLACK = '\033[90m'
    WHITE = '\033[97m'
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'
    
    @classmethod
    def colorize(cls, text: str, color: str) -> str:
        """Add color to text if terminal supports colors."""
        if cls.supports_color():
            return f"{color}{text}{cls.RESET}"
        return text
    
    @classmethod
    def supports_color(cls) -> bool:
        """Check if terminal supports color output."""
        # Check if we're in a terminal and colors are supported
        if not hasattr(sys.stdout, 'isatty') or not sys.stdout.isatty():
            return False
        
        # Check environment variables
        term = os.environ.get('TERM', '')
        if any(keyword in term.lower() for keyword in ['color', 'xterm', 'screen', 'linux', 'tmux']):
            return True
            
        # Check if COLORTERM is set
        if os.environ.get('COLORTERM'):
            return True
            
        # Check for common terminal emulators
        if os.environ.get('TERM_PROGRAM') in ['vscode', 'iTerm.app', 'Terminal.app']:
            return True
        
        # Windows terminal support
        if os.name == 'nt':
            # Enable ANSI escape sequences on Windows 10+
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
                return True
            except:
                pass
        
        # Default to True for most modern terminals
        return True

class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"
    
    @property
    def color(self):
        """Get the color for this suit."""
        if self in [Suit.HEARTS, Suit.DIAMONDS]:
            return Colors.RED
        else:
            return Colors.BLUE  # Dark green for clubs and spades

class Rank(Enum):
    ACE = (14, "A")
    KING = (13, "K")
    QUEEN = (12, "Q")
    JACK = (11, "J")
    TEN = (10, "10")
    NINE = (9, "9")
    EIGHT = (8, "8")
    SEVEN = (7, "7")
    SIX = (6, "6")
    FIVE = (5, "5")
    FOUR = (4, "4")
    THREE = (3, "3")
    TWO = (2, "2")

    @property
    def rank_value(self):
        return self.value[0]
    
    @property
    def display(self):
        return self.value[1]

    def __lt__(self, other):
        return self.rank_value < other.rank_value

@dataclass
class Card:
    rank: Rank
    suit: Suit

    def __str__(self):
        card_text = f"{self.rank.display}{self.suit.value}"
        return Colors.colorize(card_text, self.suit.color)
    
    def detailed_str(self):
        """Return card with suit name for better readability."""
        card_text = f"{self.rank.display}{self.suit.value} ({self.suit.name.title()})"
        return Colors.colorize(card_text, self.suit.color)
    
    def plain_str(self):
        """Return card without colors (for fallback or logging)."""
        return f"{self.rank.display}{self.suit.value}"
    
    def plain_detailed_str(self):
        """Return detailed card without colors (for fallback or logging)."""
        return f"{self.rank.display}{self.suit.value} ({self.suit.name.title()})"

    def __repr__(self):
        return self.plain_str()  # Use plain for repr to avoid color codes in debugging

@dataclass
class Player:
    name: str
    hand: List[Card] = field(default_factory=list)
    bid: Optional[int] = None
    tricks_won: int = 0
    score: int = 0
    is_human: bool = False

    def reset_for_hand(self):
        """Reset player state for a new hand."""
        self.hand.clear()
        self.bid = None
        self.tricks_won = 0

@dataclass
class GameSettings:
    num_players: int = 4
    pattern: str = "1-8-1"  # or "8-1-8"
    forehead_final: bool = False  # Play final 1-card rounds with cards on forehead
    player_name: str = None  # Player name from CLI
    enable_beeps: bool = False  # Enable terminal beeps for invalid input

class ConsoleUI:
    """Handles all console input/output and display formatting."""
    
    @staticmethod
    def clear_screen():
        import os
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def print_header(title: str):
        header_text = f" {title:^78} "
        if Colors.supports_color():
            print("=" * 80)
            print(Colors.colorize(header_text, Colors.BOLD + Colors.CYAN))
            print("=" * 80)
        else:
            print("=" * 80)
            print(header_text)
            print("=" * 80)

    @staticmethod
    def print_separator():
        print("-" * 80)

    @staticmethod
    def display_hand(hand: List[Card], title: str = "Your Hand", show_numbers: bool = True):
        """Display player's hand with card numbers."""
        if not hand:
            print(f"{title}: (empty)")
            return
            
        print(f"\n{title}:")
        if show_numbers:
            # Display with numbers for selection
            cards_line = "  ".join(f"[{i+1:2}]" for i in range(len(hand)))
            # Don't use string formatting with colored text - just join with spaces
            cards_display = "  ".join(f" {card.detailed_str()}" for card in hand)
            print(f"  {cards_line}")
            print(f"  {cards_display}")
        else:
            cards_display = " ".join(card.detailed_str() for card in hand)
            print(f"  {cards_display}")

    @staticmethod
    def display_table_state(players: List[Player], trump: Optional[Card], 
                          current_trick: List[Tuple[Player, Card]], 
                          last_trick_winner: Optional[Player] = None):
        """Display the current state of the table."""
        ConsoleUI.clear_screen()
        ConsoleUI.print_header("ROMANIAN WHIST")
        
        # Trump information
        if trump:
            trump_display = f"Trump: {trump.detailed_str()}"
        else:
            trump_display = Colors.colorize("No Trump", Colors.YELLOW)
        print(f"\n{trump_display:^90}")
        
        # Player information in a circle layout
        print(f"\n{'PLAYERS':^80}")
        for i, player in enumerate(players):
            hand_size = len(player.hand)
            bid_text = f"Bid: {player.bid}" if player.bid is not None else "Bid: ?"
            tricks_text = f"Tricks: {player.tricks_won}"
            score_text = f"Score: {player.score}"
            
            if player.is_human:
                marker = Colors.colorize("→ YOU ←", Colors.BOLD + Colors.GREEN)
                name_display = f"{marker:^30}"
            else:
                name_display = f"{player.name:^20}"
            
            status = f"({hand_size} cards) {bid_text} | {tricks_text} | {score_text}"
            print(f"{name_display} {status}")
        
        # Current trick
        trick_header = Colors.colorize("CURRENT TRICK", Colors.BOLD + Colors.YELLOW)
        print(f"\n{trick_header:^90}")
        if current_trick:
            for player, card in current_trick:
                print(f"  {player.name}: {card.detailed_str()}")
        else:
            print(f"  {Colors.colorize('(No cards played yet)', Colors.CYAN)}")
        
        # Last trick winner
        if last_trick_winner:
            winner_text = Colors.colorize(f"Last trick won by: {last_trick_winner.name}", Colors.GREEN)
            print(f"\n{winner_text}")
        
        ConsoleUI.print_separator()

    @staticmethod
    def display_scores_table(players: List[Player], hand_num: int, cards_dealt: int):
        """Display the scoring table like in traditional Romanian Whist."""
        print(f"\n{'SCORE TABLE':^80}")
        print(f"Hand {hand_num} ({cards_dealt} cards)")
        print("-" * 80)
        
        # Headers
        header = "  Cards  |"
        for player in players:
            header += f" {player.name[:8]:>8} |"
        print(header)
        print("-" * len(header))
        
        # Current hand
        row = f"    {cards_dealt:2}    |"
        for player in players:
            bid_str = str(player.bid) if player.bid is not None else "?"
            score_str = str(player.score)
            row += f" {bid_str:>3}/{score_str:<4} |"
        print(row)
        print("-" * len(header))

    @staticmethod
    def get_int_input(prompt: str, min_val: int, max_val: int, 
                     invalid_values: List[int] = None) -> int:
        """Get integer input from user with validation."""
        invalid_values = invalid_values or []
        while True:
            try:
                value = int(input(prompt))
                if value < min_val or value > max_val:
                    print(f"\r Please enter a number between {min_val} and {max_val}", end='\n', flush=True)
                    continue
                if value in invalid_values:
                    print(f"\r Invalid choice: {value}", end='\n', flush=True)
                    continue
                return value
            except ValueError:
                print("\r Please enter a valid number", end='\n', flush=True)

    @staticmethod
    def get_choice_input(prompt: str, choices: List[str]) -> str:
        """Get choice input from user."""
        while True:
            choice = input(prompt).lower().strip()
            if choice in [c.lower() for c in choices]:
                return choice
            print(f"\r Please enter one of: {', '.join(choices)}", end='\n', flush=True)

class RomanianWhistGame:
    """Main game controller for Romanian Whist."""
    
    def __init__(self, settings: GameSettings):
        self.settings = settings
        self.players: List[Player] = []
        self.deck: List[Card] = []
        self.trump: Optional[Card] = None
        self.current_trick: List[Tuple[Player, Card]] = []
        self.trick_leader: Optional[Player] = None
        self.dealer_index: int = 0
        self.hand_number: int = 0
        self.cards_this_hand: int = 0
        
        self._setup_players()
        self._create_deck()

    def _setup_players(self):
        """Initialize players."""
        # Check if we have CLI settings for player name
        if hasattr(self.settings, 'player_name') and self.settings.player_name:
            name = self.settings.player_name
        else:
            print("Setting up players...")
            name = input("Enter your name: ").strip() or "Human"
        
        self.players.append(Player(name=name, is_human=True))
        
        # AI players
        ai_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank"]
        for i in range(1, self.settings.num_players):
            self.players.append(Player(name=ai_names[i-1]))

    def _create_deck(self):
        """Create and shuffle the deck."""
        cards_per_player = 8
        total_cards = self.settings.num_players * cards_per_player
        
        # Use appropriate number of cards
        all_ranks = list(Rank)
        ranks_needed = total_cards // 4
        
        # Take highest ranking cards
        selected_ranks = sorted(all_ranks, key=lambda r: r.rank_value, reverse=True)[:ranks_needed]
        
        self.deck = []
        for suit in Suit:
            for rank in selected_ranks:
                self.deck.append(Card(rank, suit))
        
        random.shuffle(self.deck)

    def _get_hand_sequence(self) -> List[int]:
        """Get the sequence of cards per hand based on game pattern."""
        if self.settings.pattern == "8-1-8":
            # 8-8-8-8-7-6-5-4-3-2-1-1-1-1-2-3-4-5-6-7-8-8-8-8
            sequence = []
            # Start with 8-card hands
            sequence.extend([8] * self.settings.num_players)
            # Decrease to 1
            sequence.extend(range(7, 0, -1))
            # 1-card hands
            sequence.extend([1] * self.settings.num_players)
            # Increase back to 8
            sequence.extend(range(2, 9))
            # End with 8-card hands
            sequence.extend([8] * self.settings.num_players)
        else:  # "1-8-1"
            # 1-1-1-1-2-3-4-5-6-7-8-8-8-8-7-6-5-4-3-2-1-1-1-1
            sequence = []
            # Start with 1-card hands
            sequence.extend([1] * self.settings.num_players)
            # Increase to 8 (but not include 8 yet)
            sequence.extend(range(2, 8))
            # 8-card hands
            sequence.extend([8] * self.settings.num_players)
            # Decrease from 7 back to 1
            sequence.extend(range(7, 0, -1))
            # End with 1-card hands
            sequence.extend([1] * self.settings.num_players)
        
        return sequence

    def play_game(self):
        """Main game loop."""
        ConsoleUI.print_header("ROMANIAN WHIST GAME")
        print(f"Players: {', '.join(p.name for p in self.players)}")
        print(f"Pattern: {self.settings.pattern}")
        print(f"Total hands: {len(self._get_hand_sequence())}")
        input("\nPress Enter to start...")

        hand_sequence = self._get_hand_sequence()
        
        for hand_idx, cards_this_hand in enumerate(hand_sequence):
            self.hand_number = hand_idx + 1
            self.cards_this_hand = cards_this_hand
            
            print(f"\n{'='*80}")
            print(f" HAND {self.hand_number}: {cards_this_hand} cards per player ")
            print(f"{'='*80}")
            
            self._play_hand(cards_this_hand)
            self._show_hand_results()
            
            if hand_idx < len(hand_sequence) - 1:
                input("\nPress Enter for next hand...")
            
            # Rotate dealer
            self.dealer_index = (self.dealer_index + 1) % self.settings.num_players

        self._show_final_results()

    def _play_hand(self, cards_dealt: int):
        """Play a single hand."""
        # Reset players for new hand
        for player in self.players:
            player.reset_for_hand()

        # Deal cards
        self._deal_cards(cards_dealt)
        
        # Determine trump
        self._determine_trump(cards_dealt)
        
        # Bidding phase
        self._bidding_phase()
        
        # Playing phase
        self._playing_phase()

    def _deal_cards(self, cards_dealt: int):
        """Deal cards to all players."""
        self._create_deck()  # Fresh shuffled deck
        
        card_index = 0
        for _ in range(cards_dealt):
            for player in self.players:
                player.hand.append(self.deck[card_index])
                card_index += 1
        
        # Sort human player's hand
        human_player = next(p for p in self.players if p.is_human)
        human_player.hand.sort(key=lambda c: (c.suit.name, -c.rank.rank_value))

    def _determine_trump(self, cards_dealt: int):
        """Determine trump suit."""
        if cards_dealt == 8:
            self.trump = None  # No trump for 8-card hands
        else:
            # Next card after dealing is trump
            cards_used = cards_dealt * self.settings.num_players
            if cards_used < len(self.deck):
                self.trump = self.deck[cards_used]
            else:
                self.trump = None

    def _bidding_phase(self):
        """Handle the bidding phase."""
        ConsoleUI.clear_screen()
        ConsoleUI.print_header(f"BIDDING - Hand {self.hand_number}")
        
        if self.trump:
            trump_display = f"Trump: {self.trump.detailed_str()}"
        else:
            trump_display = Colors.colorize("No Trump", Colors.YELLOW)
        print(f"\n{trump_display:^90}")
        print(f"Cards dealt: {self.cards_this_hand}")
        
        # Show all players and their hand sizes
        print(f"\n{'PLAYERS':^80}")
        for player in self.players:
            hand_size = len(player.hand)
            status = f"({hand_size} cards)"
            if player.is_human:
                status += " ← YOU"
            print(f"  {player.name}: {status}")

        print(f"\n{'BIDDING ORDER (starting left of dealer)':^80}")
        
        # Determine bidding order (left of dealer goes first)
        first_bidder = (self.dealer_index + 1) % self.settings.num_players
        total_bids = 0
        
        for i in range(self.settings.num_players):
            player_idx = (first_bidder + i) % self.settings.num_players
            player = self.players[player_idx]
            
            # Show current bid state
            print(f"\nCurrent total bids: {total_bids}")
            
            if player.is_human:
                ConsoleUI.display_hand(player.hand, f"{player.name}'s Hand")
                
                # Calculate forbidden bid (if last player)
                is_last_bidder = (i == self.settings.num_players - 1)
                forbidden_bid = self.cards_this_hand - total_bids if is_last_bidder else None
                
                invalid_values = [forbidden_bid] if forbidden_bid is not None else []
                
                print(f"\n{player.name}, enter your bid (0-{self.cards_this_hand}):")
                if forbidden_bid is not None:
                    print(f"Note: You cannot bid {forbidden_bid} (total would equal cards dealt)")
                
                bid = ConsoleUI.get_int_input(
                    "Your bid: ", 0, self.cards_this_hand, invalid_values
                )
                player.bid = bid
            else:
                # AI bidding logic
                bid = self._ai_make_bid(player, total_bids, i == self.settings.num_players - 1)
                player.bid = bid
                print(f"{player.name} bids: {bid}")
            
            total_bids += player.bid
        
        print(f"\nFinal bids: {' | '.join(f'{p.name}: {p.bid}' for p in self.players)}")
        print(f"Total bids: {total_bids} (cards: {self.cards_this_hand})")

    def _ai_make_bid(self, player: Player, total_bids: int, is_last: bool) -> int:
        """AI logic for making bids."""
        # Simple AI: estimate tricks based on high cards and trump
        hand = player.hand
        trump_suit = self.trump.suit if self.trump else None
        
        # Count likely winning cards
        likely_winners = 0
        
        # High cards in each suit
        suits = {}
        for card in hand:
            if card.suit not in suits:
                suits[card.suit] = []
            suits[card.suit].append(card)
        
        # Sort each suit by rank
        for suit_cards in suits.values():
            suit_cards.sort(key=lambda c: c.rank.rank_value, reverse=True)
        
        # Estimate winners
        for suit, suit_cards in suits.items():
            if suit == trump_suit:
                # Trump cards are strong
                likely_winners += min(len(suit_cards), 2)
            else:
                # High cards in other suits
                if suit_cards and suit_cards[0].rank in [Rank.ACE, Rank.KING]:
                    likely_winners += 1
        
        # Add some randomness
        bid = min(max(likely_winners + random.randint(-1, 1), 0), self.cards_this_hand)
        
        # Handle last bidder restriction
        if is_last:
            forbidden = self.cards_this_hand - total_bids
            if bid == forbidden:
                # Try one higher or lower
                if bid < self.cards_this_hand:
                    bid += 1
                else:
                    bid -= 1
                bid = max(0, min(bid, self.cards_this_hand))
        
        return bid

    def _playing_phase(self):
        """Handle the playing phase."""
        leader_idx = (self.dealer_index + 1) % self.settings.num_players
        
        for trick_num in range(self.cards_this_hand):
            print(f"\n{'='*40}")
            print(f" TRICK {trick_num + 1}")
            print(f"{'='*40}")
            
            self._play_trick(leader_idx)
            
            # Winner of this trick leads the next
            winner = self._determine_trick_winner()
            winner.tricks_won += 1
            leader_idx = self.players.index(winner)
            
            winner_text = Colors.colorize(f"Trick won by {winner.name}", Colors.GREEN)
            print(f"\n{winner_text}")
            # time.sleep(2)
            input("\nPress any key to continue ...")
            self.current_trick.clear()

    def _play_trick(self, leader_idx: int):
        """Play a single trick."""
        self.current_trick.clear()
        
        for i in range(self.settings.num_players):
            player_idx = (leader_idx + i) % self.settings.num_players
            player = self.players[player_idx]
            
            # Display current state
            ConsoleUI.display_table_state(self.players, self.trump, self.current_trick)
            
            if player.is_human:
                card = self._human_play_card(player)
            else:
                card = self._ai_play_card(player)
                ai_play_text = f"{player.name} plays: {card.detailed_str()}"
                print(f"\n{ai_play_text}")
                time.sleep(1)
            player.hand.remove(card)
            self.current_trick.append((player, card))

    def _human_play_card(self, player: Player) -> Card:
        """Handle human player card selection."""
        ConsoleUI.display_hand(player.hand, f"{player.name}'s Hand")
        
        # Show legal plays
        legal_cards = self._get_legal_plays(player)
        # Show legal cards with their selection indices
        legal_plays = []
        for card in legal_cards:
            # Find the index of this card in the player's hand (1-based)
            card_index = player.hand.index(card) + 1
            legal_plays.append(f"[{card_index}] {card}")
        legal_text = Colors.colorize("Legal plays: ", Colors.YELLOW) + ", ".join(legal_plays)
        print(f"\n{legal_text}")
        
        while True:
            try:
                choice = ConsoleUI.get_int_input(
                    f"Select card (1-{len(player.hand)}): ", 
                    1, len(player.hand)
                )
                card = player.hand[choice - 1]
                
                if card in legal_cards:
                    return card
                else:
                    print(f"\r Cannot play {card}. Must follow suit or play trump/discard.", end='\n', flush=True)
            except (ValueError, IndexError):
                print("\r Invalid selection", end='\n', flush=True)

    def _ai_play_card(self, player: Player) -> Card:
        """AI logic for playing cards."""
        legal_cards = self._get_legal_plays(player)
        
        # Simple AI strategy
        if not self.current_trick:
            # Leading - play a medium card
            return random.choice(legal_cards)
        else:
            # Following - basic strategy
            led_suit = self.current_trick[0][1].suit
            trump_suit = self.trump.suit if self.trump else None
            
            # If can follow suit
            same_suit_cards = [c for c in legal_cards if c.suit == led_suit]
            if same_suit_cards:
                # Try to win if possible, otherwise play low
                highest_so_far = max((card for _, card in self.current_trick 
                                   if card.suit == led_suit), key=lambda c: c.rank.rank_value)
                winning_cards = [c for c in same_suit_cards if c.rank.rank_value > highest_so_far.rank.rank_value]
                
                if winning_cards:
                    return min(winning_cards, key=lambda c: c.rank.rank_value)  # Lowest winner
                else:
                    return min(same_suit_cards, key=lambda c: c.rank.rank_value)  # Lowest card
            # Must discard
            return min(legal_cards, key=lambda c: c.rank.rank_value)

    def _get_legal_plays(self, player: Player) -> List[Card]:
        """Get list of legal cards player can play."""
        if not self.current_trick:
            return player.hand  # Can lead any card
        
        led_suit = self.current_trick[0][1].suit
        trump_suit = self.trump.suit if self.trump else None
        
        # Must follow suit if possible
        same_suit_cards = [c for c in player.hand if c.suit == led_suit]
        if same_suit_cards:
            return same_suit_cards
        
        # Can't follow suit - must trump if possible
        if trump_suit and trump_suit != led_suit:
            trump_cards = [c for c in player.hand if c.suit == trump_suit]
            if trump_cards:
                return trump_cards
        
        # Can play any card (discard)
        return player.hand

    def _determine_trick_winner(self) -> Player:
        """Determine who won the current trick."""
        if not self.current_trick:
            return None
        
        led_suit = self.current_trick[0][1].suit
        trump_suit = self.trump.suit if self.trump else None
        
        # Find highest trump
        trump_plays = [(p, c) for p, c in self.current_trick if c.suit == trump_suit]
        if trump_plays:
            return max(trump_plays, key=lambda x: x[1].rank.rank_value)[0]
        
        # Find highest card of led suit
        suit_plays = [(p, c) for p, c in self.current_trick if c.suit == led_suit]
        return max(suit_plays, key=lambda x: x[1].rank.rank_value)[0]

    def _show_hand_results(self):
        """Display results after a hand."""
        ConsoleUI.clear_screen()
        ConsoleUI.print_header(f"HAND {self.hand_number} RESULTS")
        
        print(f"Cards dealt: {self.cards_this_hand}")
        if self.trump:
            trump_display = f"Trump: {self.trump.detailed_str()}"
        else:
            trump_display = Colors.colorize("No Trump", Colors.YELLOW)
        print(trump_display)
        print()
        
        # Calculate scores for this hand
        for player in self.players:
            bid = player.bid
            taken = player.tricks_won
            
            if bid == taken:
                # Made exactly - get 5 + bid points
                hand_score = 5 + bid
            else:
                # Missed - lose 1 point per trick difference
                hand_score = -abs(bid - taken)
            
            player.score += hand_score
            
            # Display result
            result = "MADE" if bid == taken else f"OFF by {abs(bid - taken)}"
            print(f"{player.name:12} | Bid: {bid:2} | Took: {taken:2} | {result:12} | Points: {hand_score:+3} | Total: {player.score:4}")
        
        ConsoleUI.display_scores_table(self.players, self.hand_number, self.cards_this_hand)

    def _show_final_results(self):
        """Display final game results."""
        ConsoleUI.clear_screen()
        ConsoleUI.print_header("FINAL RESULTS")
        
        # Sort by score
        ranked_players = sorted(self.players, key=lambda p: p.score, reverse=True)
        
        print(f"{'RANK':<6} {'PLAYER':<15} {'SCORE':<8}")
        print("-" * 35)
        
        for i, player in enumerate(ranked_players, 1):
            print(f"{i:<6} {player.name:<15} {player.score:<8}")
        
        winner = ranked_players[0]
        winner_text = Colors.colorize(f"🏆 WINNER: {winner.name} with {winner.score} points! 🏆", Colors.BOLD + Colors.YELLOW)
        print(f"\n{winner_text}")
        
        if winner.is_human:
            congrats_text = Colors.colorize("Congratulations! You won!", Colors.GREEN)
            print(f"\n{congrats_text}")
        else:
            better_luck_text = Colors.colorize(f"Better luck next time! {winner.name} won this game.", Colors.CYAN)
            print(f"\n{better_luck_text}")

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Romanian Whist - A console-based card game",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                              # Interactive mode
  %(prog)s --players 4 --pattern 1      # Quick start with 4 players, 1-8-1 pattern
  %(prog)s -p 3 -g 2 -n "Alice"         # 3 players, 8-1-8 pattern, player name Alice
  %(prog)s --quick                      # Use all defaults (4 players, 1-8-1, name "Human")
        """)
    
    parser.add_argument('-p', '--players', type=int, choices=range(3, 7), 
                       help='Number of players (3-6, default: interactive prompt)')
    parser.add_argument('-g', '--pattern', type=int, choices=[1, 2],
                       help='Game pattern: 1 for 1-8-1, 2 for 8-1-8 (default: interactive prompt)')
    parser.add_argument('-n', '--name', type=str,
                       help='Your player name (default: interactive prompt or "Human")')
    parser.add_argument('--quick', action='store_true',
                       help='Quick start with defaults (4 players, 1-8-1 pattern, name "Human")')
    parser.add_argument('--version', action='version', version='Romanian Whist 1.0')
    
    return parser.parse_args()

def main():
    """Main function to start the game."""
    args = parse_args()
    
    ConsoleUI.clear_screen()
    ConsoleUI.print_header("WELCOME TO ROMANIAN WHIST")
    
    print("Romanian Whist is a trick-taking game where you must bid exactly")
    print("how many tricks you'll take. Score 5 + bid points for success,")
    print("lose 1 point per trick difference for failure.")
    print()
    
    # Handle CLI arguments or interactive setup
    if args.quick:
        # Quick start with all defaults
        num_players = 4
        pattern = "1-8-1"
        player_name = "Human"
        print("Quick start: 4 players, 1-8-1 pattern, player name 'Human'")
    else:
        # Get settings from CLI args or interactive prompts
        if args.players is not None:
            num_players = args.players
            print(f"Using {num_players} players from command line")
        else:
            num_players = ConsoleUI.get_int_input(
                "Number of players (3-6, recommended 4): ", 3, 6
            )
        
        if args.pattern is not None:
            pattern = "1-8-1" if args.pattern == 1 else "8-1-8"
            pattern_name = "1-8-1" if args.pattern == 1 else "8-1-8"
            print(f"Using {pattern_name} pattern from command line")
        else:
            print("\nGame patterns:")
            print("1. 1-8-1: Start with 1 card, increase to 8, then decrease to 1")
            print("2. 8-1-8: Start with 8 cards, decrease to 1, then increase to 8")
            
            pattern_choice = ConsoleUI.get_choice_input(
                "Choose pattern (1 or 2): ", ["1", "2"]
            )
            pattern = "1-8-1" if pattern_choice == "1" else "8-1-8"
        
        player_name = args.name
        if args.name:
            print(f"Using player name '{args.name}' from command line")
    
    settings = GameSettings(
        num_players=num_players,
        pattern=pattern,
        player_name=player_name
    )
    
    # Start game
    game = RomanianWhistGame(settings)
    try:
        game.play_game()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Thanks for playing!")
        sys.exit(0)

if __name__ == "__main__":
    main()