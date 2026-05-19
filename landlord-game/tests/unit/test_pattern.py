import sys
sys.path.insert(0, 'd:/new/landlord-game')

from core.card import Card, Suit, create_deck
from core.pattern import Pattern, PatternType, identify_pattern


def test_identify_single():
    card = Card(5, Suit.HEART)
    pattern = identify_pattern([card])
    assert pattern.pattern_type == PatternType.SINGLE
    assert pattern.primary_rank == 5
    print("test_identify_single PASSED")


def test_identify_pair():
    c1 = Card(8, Suit.HEART)
    c2 = Card(8, Suit.SPADE)
    pattern = identify_pattern([c1, c2])
    assert pattern.pattern_type == PatternType.PAIR
    assert pattern.primary_rank == 8
    print("test_identify_pair PASSED")


def test_identify_triple():
    c1 = Card(10, Suit.HEART)
    c2 = Card(10, Suit.SPADE)
    c3 = Card(10, Suit.CLUB)
    pattern = identify_pattern([c1, c2, c3])
    assert pattern.pattern_type == PatternType.TRIPLE
    assert pattern.primary_rank == 10
    print("test_identify_triple PASSED")


def test_identify_straight():
    cards = [
        Card(3, Suit.HEART),
        Card(4, Suit.SPADE),
        Card(5, Suit.CLUB),
        Card(6, Suit.DIAMOND),
        Card(7, Suit.HEART)
    ]
    pattern = identify_pattern(cards)
    assert pattern.pattern_type == PatternType.STRAIGHT
    assert pattern.primary_rank == 7
    assert pattern.length == 5
    print("test_identify_straight PASSED")


def test_identify_bomb():
    cards = [
        Card(9, Suit.HEART),
        Card(9, Suit.SPADE),
        Card(9, Suit.CLUB),
        Card(9, Suit.DIAMOND)
    ]
    pattern = identify_pattern(cards)
    assert pattern.pattern_type == PatternType.BOMB
    assert pattern.primary_rank == 9
    print("test_identify_bomb PASSED")


def test_identify_rocket():
    cards = [Card(16, Suit.JOKER), Card(17, Suit.JOKER)]
    pattern = identify_pattern(cards)
    assert pattern.pattern_type == PatternType.ROCKET
    print("test_identify_rocket PASSED")


def test_identify_pass():
    pattern = identify_pattern([])
    assert pattern.pattern_type == PatternType.PASS
    print("test_identify_pass PASSED")


def test_pattern_can_beat():
    bomb = Pattern(PatternType.BOMB, 9)
    single = Pattern(PatternType.SINGLE, 5)
    single_higher = Pattern(PatternType.SINGLE, 10)
    rocket = Pattern(PatternType.ROCKET, 17)
    
    assert bomb.can_beat(single)
    assert not bomb.can_beat(rocket)
    
    assert single_higher.can_beat(single)
    assert not single.can_beat(single_higher)
    
    assert rocket.can_beat(bomb)
    
    print("test_pattern_can_beat PASSED")


if __name__ == '__main__':
    test_identify_single()
    test_identify_pair()
    test_identify_triple()
    test_identify_straight()
    test_identify_bomb()
    test_identify_rocket()
    test_identify_pass()
    test_pattern_can_beat()
    print("\nAll pattern tests PASSED!")