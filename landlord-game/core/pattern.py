from enum import IntEnum
from typing import List, Tuple, Optional
from collections import Counter
from .card import Card, Suit


class PatternType(IntEnum):
    INVALID = 0
    PASS = 1
    SINGLE = 2
    PAIR = 3
    TRIPLE = 4
    TRIPLE_SINGLE = 5
    TRIPLE_PAIR = 6
    STRAIGHT = 7
    DOUBLE_STRAIGHT = 8
    TRIPLE_STRAIGHT = 9
    BOMB = 10
    ROCKET = 11
    FOUR_DOUBLE = 12


class Pattern:
    def __init__(self, pattern_type: PatternType, primary_rank: int, length: int = 1, kickers: List[int] = None):
        self.pattern_type = pattern_type
        self.primary_rank = primary_rank
        self.length = length
        self.kickers = kickers if kickers is not None else []
    
    def __str__(self) -> str:
        if self.pattern_type == PatternType.PASS:
            return "PASS"
        if self.pattern_type == PatternType.INVALID:
            return "INVALID"
        
        type_names = {
            PatternType.SINGLE: "SINGLE",
            PatternType.PAIR: "PAIR",
            PatternType.TRIPLE: "TRIPLE",
            PatternType.TRIPLE_SINGLE: "TRIPLE_SINGLE",
            PatternType.TRIPLE_PAIR: "TRIPLE_PAIR",
            PatternType.STRAIGHT: "STRAIGHT",
            PatternType.DOUBLE_STRAIGHT: "DOUBLE_STRAIGHT",
            PatternType.TRIPLE_STRAIGHT: "TRIPLE_STRAIGHT",
            PatternType.BOMB: "BOMB",
            PatternType.ROCKET: "ROCKET",
            PatternType.FOUR_DOUBLE: "FOUR_DOUBLE",
        }
        
        name = type_names.get(self.pattern_type, "UNKNOWN")
        base = f"{name}(主牌:{self.primary_rank})"
        
        if self.length > 1:
            base += f", 长度:{self.length}"
        
        if self.kickers:
            base += f", 带牌:{self.kickers}"
        
        return base
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def can_beat(self, other: 'Pattern') -> bool:
        if other.pattern_type == PatternType.PASS:
            return True
        
        if self.pattern_type == PatternType.ROCKET:
            return True
        
        if other.pattern_type == PatternType.ROCKET:
            return False
        
        if self.pattern_type == PatternType.BOMB and other.pattern_type not in [PatternType.BOMB, PatternType.ROCKET]:
            return True
        
        if other.pattern_type == PatternType.BOMB and self.pattern_type != PatternType.BOMB:
            return False
        
        if self.pattern_type != other.pattern_type:
            return False
        
        if self.length != other.length:
            return False
        
        return self.primary_rank > other.primary_rank


def identify_pattern(cards: List[Card]) -> Pattern:
    if not cards:
        return Pattern(PatternType.PASS, 0)
    
    n = len(cards)
    ranks = [c.rank for c in cards]
    rank_counts = Counter(ranks)
    unique_ranks = sorted(rank_counts.keys())
    count_values = sorted(rank_counts.values())
    
    if n == 2 and 16 in ranks and 17 in ranks:
        return Pattern(PatternType.ROCKET, 17, length=2)
    
    if n == 1:
        return Pattern(PatternType.SINGLE, ranks[0])
    
    if n == 2 and count_values == [2]:
        return Pattern(PatternType.PAIR, ranks[0])
    
    if n == 3 and count_values == [3]:
        return Pattern(PatternType.TRIPLE, ranks[0])
    
    if n == 4 and count_values == [1, 3]:
        triple_rank = [r for r, c in rank_counts.items() if c == 3][0]
        kicker_ranks = [r for r, c in rank_counts.items() if c == 1]
        return Pattern(PatternType.TRIPLE_SINGLE, triple_rank, length=1, kickers=kicker_ranks)
    
    if n == 5 and count_values == [2, 3]:
        triple_rank = [r for r, c in rank_counts.items() if c == 3][0]
        pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
        return Pattern(PatternType.TRIPLE_PAIR, triple_rank, length=1, kickers=[pair_rank])
    
    if n == 4 and count_values == [4]:
        return Pattern(PatternType.BOMB, ranks[0], length=1)
    
    if n >= 5 and count_values == [1] * n:
        if all(3 <= r <= 14 for r in unique_ranks):
            is_straight = all(unique_ranks[i+1] - unique_ranks[i] == 1 for i in range(len(unique_ranks)-1))
            if is_straight:
                return Pattern(PatternType.STRAIGHT, max(ranks), length=n)
    
    if n >= 6 and n % 2 == 0 and count_values == [2] * (n // 2):
        if all(3 <= r <= 14 for r in unique_ranks):
            is_double_straight = all(unique_ranks[i+1] - unique_ranks[i] == 1 for i in range(len(unique_ranks)-1))
            if is_double_straight:
                return Pattern(PatternType.DOUBLE_STRAIGHT, max(ranks), length=n // 2)
    
    if n >= 6 and n % 3 == 0 and count_values == [3] * (n // 3):
        if all(3 <= r <= 14 for r in unique_ranks):
            is_triple_straight = all(unique_ranks[i+1] - unique_ranks[i] == 1 for i in range(len(unique_ranks)-1))
            if is_triple_straight:
                return Pattern(PatternType.TRIPLE_STRAIGHT, max(ranks), length=n // 3)
    
    if n == 6 and count_values == [1, 1, 4]:
        four_rank = [r for r, c in rank_counts.items() if c == 4][0]
        kickers = [r for r, c in rank_counts.items() if c == 1]
        return Pattern(PatternType.FOUR_DOUBLE, four_rank, length=1, kickers=kickers)
    
    if n == 8 and sorted(count_values) == [1, 1, 2, 2, 2, 2]:
        four_rank = [r for r, c in rank_counts.items() if c == 4][0]
        kickers = [r for r, c in rank_counts.items() if c == 1]
        return Pattern(PatternType.FOUR_DOUBLE, four_rank, length=1, kickers=kickers)
    
    return Pattern(PatternType.INVALID, 0)