import sys
sys.path.insert(0, 'd:/new/landlord-game')

from core.card import Card, Suit, create_deck
from core.game_state import GameState, GamePhase, PlayerState


def test_add_player():
    game = GameState()
    assert game.add_player("player1")
    assert game.add_player("player2")
    assert game.add_player("player3")
    assert len(game.players) == 3
    assert not game.add_player("player1")
    print("test_add_player PASSED")


def test_start_game():
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    
    result = game.start_game()
    assert result
    assert game.phase == GamePhase.BIDDING
    
    for player in game.players.values():
        assert len(player.hand) == 17
    
    assert len(game.bottom_cards) == 3
    print("test_start_game PASSED")


def test_bidding():
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    game.start_game()
    
    success, msg = game.bid("player1", 1)
    assert success
    
    success, msg = game.bid("player2", 2)
    assert success
    
    success, msg = game.bid("player3", 0)
    assert success
    
    assert game.phase == GamePhase.PLAYING
    assert game.landlord_id == "player2"
    assert game.players["player2"].is_landlord
    assert len(game.players["player2"].hand) == 20
    print("test_bidding PASSED")


def test_bidding_3():
    game = GameState()
    game.add_player("player1")
    game.add_player("player2")
    game.add_player("player3")
    game.start_game()
    
    success, msg = game.bid("player1", 3)
    assert success
    
    assert game.phase == GamePhase.PLAYING
    assert game.landlord_id == "player1"
    print("test_bidding_3 PASSED")


def test_player_hand():
    player = PlayerState("test_player")
    player.hand = [
        Card(3, Suit.HEART),
        Card(5, Suit.SPADE),
        Card(5, Suit.HEART)
    ]
    
    assert player.has_cards([Card(3, Suit.HEART)])
    assert not player.has_cards([Card(10, Suit.HEART)])
    
    player.remove_cards([Card(3, Suit.HEART)])
    assert len(player.hand) == 2
    
    print("test_player_hand PASSED")


if __name__ == '__main__':
    test_add_player()
    test_start_game()
    test_bidding()
    test_bidding_3()
    test_player_hand()
    print("\nAll game_state tests PASSED!")