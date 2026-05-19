import random
from typing import List, Dict
from collections import Counter
from core import Card, GameState, PatternType, identify_pattern
from .base_ai import BaseAI


class RuleBasedAI(BaseAI):
    def __init__(self, player_id: str):
        super().__init__(player_id, "normal")
    
    def bid(self, game_state: GameState) -> int:
        player = self.get_my_state(game_state)
        hand = player.hand
        
        score = 0
        
        rank_counts = Counter(c.rank for c in hand)
        
        for rank, count in rank_counts.items():
            if count == 4:
                score += 10
        
        for rank, count in rank_counts.items():
            if count == 3:
                score += 4
        
        if 16 in rank_counts and 17 in rank_counts:
            score += 15
        
        for c in hand:
            if c.rank == 15:
                score += 4
            elif c.rank == 14:
                score += 2
        
        ranks = [c.rank for c in hand]
        for i in range(len(ranks) - 1):
            if ranks[i+1] - ranks[i] == 1 and ranks[i] >= 3 and ranks[i] <= 12:
                score += 1
        
        if score >= 18:
            return 3
        elif score >= 12:
            return 2
        elif score >= 6:
            return 1
        else:
            return 0
    
    def play(self, game_state: GameState) -> List[Card]:
        player = self.get_my_state(game_state)
        hand = player.hand
        
        valid_plays = game_state.get_valid_plays(self.player_id)
        
        if not valid_plays:
            return []
        
        if len(valid_plays) == 1:
            return valid_plays[0]
        
        for play in valid_plays:
            if len(play) == len(hand):
                return play
        
        landlord = game_state.players[game_state.landlord_id]
        is_landlord = player.is_landlord
        
        if is_landlord:
            single_cards = [play for play in valid_plays if len(play) == 1]
            if single_cards:
                return min(single_cards, key=lambda c: c[0].rank)
        else:
            teammate_id = None
            for pid in game_state.player_order:
                if pid != self.player_id and pid != game_state.landlord_id:
                    teammate_id = pid
                    break
            
            if teammate_id:
                teammate = game_state.players[teammate_id]
                if len(teammate.hand) <= 3:
                    return []
        
        mid_rank = 9
        mid_plays = [play for play in valid_plays if len(play) == 1 and abs(play[0].rank - mid_rank) <= 3]
        if mid_plays:
            return mid_plays[0]
        
        return random.choice(valid_plays)