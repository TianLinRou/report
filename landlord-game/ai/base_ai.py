from abc import ABC, abstractmethod
from typing import List
from core import Card, GameState


class BaseAI(ABC):
    def __init__(self, player_id: str, difficulty: str = "simple"):
        self.player_id = player_id
        self.difficulty = difficulty
    
    @abstractmethod
    def bid(self, game_state: GameState) -> int:
        pass
    
    @abstractmethod
    def play(self, game_state: GameState) -> List[Card]:
        pass
    
    def get_my_state(self, game_state: GameState):
        return game_state.players[self.player_id]