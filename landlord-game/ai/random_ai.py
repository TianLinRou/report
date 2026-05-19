import random
from typing import List
from collections import Counter
from core import Card, GameState, PatternType, identify_pattern
from .base_ai import BaseAI


class RandomAI(BaseAI):
    def __init__(self, player_id: str):
        super().__init__(player_id, "simple")
    
    def bid(self, game_state: GameState) -> int:
        player = self.get_my_state(game_state)
        hand = player.hand
        
        score = 0
        
        rank_counts = Counter(c.rank for c in hand)
        
        for rank, count in rank_counts.items():
            if count == 4:
                score += 8
        
        if 16 in rank_counts and 17 in rank_counts:
            score += 10
        
        for c in hand:
            if c.rank in [15, 14]:
                score += 2
        
        if score > 15:
            return 3
        elif score > 10:
            return 2
        elif score > 5:
            return 1
        else:
            return 0
    
    def play(self, game_state: GameState) -> List[Card]:
        player = self.get_my_state(game_state)
        hand = player.hand
        
        valid_plays = game_state.get_valid_plays(self.player_id)
        
        if not valid_plays:
            return []
        
        return random.choice(valid_plays)