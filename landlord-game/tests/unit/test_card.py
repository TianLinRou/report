import sys
sys.path.insert(0, 'd:/new/landlord-game')

from collections import Counter
from core.card import Card, Suit, create_deck, RANK_NAMES, SUIT_SYMBOLS


def test_create_deck():
    deck = create_deck()
    assert len(deck) == 54, f"Expected 54 cards, got {len(deck)}"
    
    suits = Counter(c.suit for c in deck)
    assert suits[Suit.HEART] == 13, f"Expected 13 hearts, got {suits[Suit.HEART]}"
    assert suits[Suit.DIAMOND] == 13, f"Expected 13 diamonds, got {suits[Suit.DIAMOND]}"
    assert suits[Suit.CLUB] == 13, f"Expected 13 clubs, got {suits[Suit.CLUB]}"
    assert suits[Suit.SPADE] == 13, f"Expected 13 spades, got {suits[Suit.SPADE]}"
    assert suits[Suit.JOKER] == 2, f"Expected 2 jokers, got {suits[Suit.JOKER]}"
    
    ranks = [c.rank for c in deck]
    assert min(ranks) == 3, f"Expected min rank 3, got {min(ranks)}"
    assert max(ranks) == 17, f"Expected max rank 17, got {max(ranks)}"
    
    assert len(set(deck)) == 54, "Expected all unique cards"
    print("test_create_deck PASSED")


def test_card_str():
    assert str(Card(3, Suit.HEART)) == "♥3", f"Expected ♥3, got {str(Card(3, Suit.HEART))}"
    assert str(Card(14, Suit.SPADE)) == "♠A", f"Expected ♠A, got {str(Card(14, Suit.SPADE))}"
    assert str(Card(16, Suit.JOKER)) == "小王", f"Expected 小王, got {str(Card(16, Suit.JOKER))}"
    assert str(Card(17, Suit.JOKER)) == "大王", f"Expected 大王, got {str(Card(17, Suit.JOKER))}"
    assert str(Card(10, Suit.DIAMOND)) == "♦10", f"Expected ♦10, got {str(Card(10, Suit.DIAMOND))}"
    print("test_card_str PASSED")


def test_card_comparison():
    c3 = Card(3, Suit.HEART)
    c5 = Card(5, Suit.HEART)
    c14 = Card(14, Suit.SPADE)
    
    assert c3 < c5, "3 should be less than 5"
    assert c5 < c14, "5 should be less than A"
    assert not c3 > c5, "3 should not be greater than 5"
    
    assert c3 == Card(3, Suit.HEART), "Same card should be equal"
    assert c3 != c5, "Different cards should not be equal"
    
    print("test_card_comparison PASSED")


def test_card_hash():
    c1 = Card(3, Suit.HEART)
    c2 = Card(3, Suit.HEART)
    c3 = Card(5, Suit.HEART)
    
    assert hash(c1) == hash(c2), "Same card should have same hash"
    assert hash(c1) != hash(c3), "Different cards should have different hash"
    
    card_set = {c1, c2, c3}
    assert len(card_set) == 2, "Set should contain 2 unique cards"
    print("test_card_hash PASSED")


if __name__ == '__main__':
    test_create_deck()
    test_card_str()
    test_card_comparison()
    test_card_hash()
    print("\nAll card tests PASSED!")