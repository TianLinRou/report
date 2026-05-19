from enum import IntEnum
from typing import List


class Suit(IntEnum):
    HEART = 0      # ♥ 红桃
    DIAMOND = 1    # ♦ 方块
    CLUB = 2       # ♣ 梅花
    SPADE = 3      # ♠ 黑桃
    JOKER = 4      # 🃏 王牌


SUIT_SYMBOLS = ['♥', '♦', '♣', '♠', '🃏']

SUIT_COLORS = {
    Suit.HEART: 'red',
    Suit.DIAMOND: 'red',
    Suit.CLUB: 'black',
    Suit.SPADE: 'black',
    Suit.JOKER: 'joker'
}

RANK_NAMES = {
    3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10',
    11: 'J', 12: 'Q', 13: 'K', 14: 'A', 15: '2',
    16: '小王', 17: '大王'
}


class Card:
    __slots__ = ['rank', 'suit']
    
    def __init__(self, rank: int, suit: Suit):
        self.rank = rank
        self.suit = suit
    
    def __str__(self) -> str:
        if self.suit == Suit.JOKER:
            return RANK_NAMES.get(self.rank, str(self.rank))
        else:
            return f"{SUIT_SYMBOLS[self.suit]}{RANK_NAMES.get(self.rank, str(self.rank))}"
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def __lt__(self, other: 'Card') -> bool:
        return self.rank < other.rank
    
    def __eq__(self, other: 'Card') -> bool:
        if not isinstance(other, Card):
            return False
        return self.rank == other.rank and self.suit == other.suit
    
    def __hash__(self) -> int:
        return hash((self.rank, self.suit))


def create_deck() -> List[Card]:
    deck = []
    for rank in range(3, 16):
        for suit in [Suit.HEART, Suit.DIAMOND, Suit.CLUB, Suit.SPADE]:
            deck.append(Card(rank, suit))
    deck.append(Card(16, Suit.JOKER))
    deck.append(Card(17, Suit.JOKER))
    return deck