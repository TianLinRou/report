import sys
sys.path.insert(0, 'd:/new/landlord-game')

from core.card import Card, Suit
from core.game_state import GameState
from ai import RandomAI, RuleBasedAI, BaseAI


def test_random_ai_bid():
    ai = RandomAI("player1")
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    game.start_game()
    
    bid_score = ai.bid(game)
    assert 0 <= bid_score <= 3
    print(f"RandomAI bid: {bid_score}")
    print("test_random_ai_bid PASSED")


def test_rule_based_ai_bid():
    ai = RuleBasedAI("player1")
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    game.start_game()
    
    bid_score = ai.bid(game)
    assert 0 <= bid_score <= 3
    print(f"RuleBasedAI bid: {bid_score}")
    print("test_rule_based_ai_bid PASSED")


def test_ai_play():
    ai = RandomAI("player1")
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    game.start_game()
    game.bid("player1", 1)
    game.bid("player2", 0)
    game.bid("player3", 0)
    
    hand = game.players["player1"].hand
    print("Player1 hand size: {}".format(len(hand)))
    
    valid_plays = game.get_valid_plays("player1")
    print("Valid plays count: {}".format(len(valid_plays)))
    
    print("test_ai_play PASSED")


if __name__ == '__main__':
    test_random_ai_bid()
    test_rule_based_ai_bid()
    test_ai_play()
    print("\nAll AI tests PASSED!")