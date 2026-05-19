from enum import IntEnum
from typing import List, Dict, Optional, Tuple
import random
from .card import Card, create_deck
from .pattern import Pattern, PatternType, identify_pattern


class GamePhase(IntEnum):
    WAITING = 0
    BIDDING = 1
    PLAYING = 2
    SETTLEMENT = 3
    ENDED = 4


class PlayerState:
    def __init__(self, player_id: str):
        self.player_id = player_id
        self.hand: List[Card] = []
        self.is_landlord: bool = False
        self.score: int = 0
        self.cards_played: int = 0
    
    def sort_hand(self) -> None:
        self.hand.sort(key=lambda c: (c.rank, c.suit))
    
    def remove_cards(self, cards: List[Card]) -> bool:
        temp_hand = self.hand.copy()
        for card in cards:
            if card in temp_hand:
                temp_hand.remove(card)
            else:
                return False
        self.hand = temp_hand
        return True
    
    def has_cards(self, cards: List[Card]) -> bool:
        temp_hand = self.hand.copy()
        for card in cards:
            if card in temp_hand:
                temp_hand.remove(card)
            else:
                return False
        return True


class GameState:
    def __init__(self):
        self.phase: GamePhase = GamePhase.WAITING
        self.players: Dict[str, PlayerState] = {}
        self.player_order: List[str] = []
        self.current_player_idx: int = 0
        self.landlord_id: Optional[str] = None
        self.bottom_cards: List[Card] = []
        self.last_play: Optional[Tuple[str, List[Card], Pattern]] = None
        self.last_valid_player: Optional[str] = None
        self.current_bid: int = 0
        self.bid_winner: Optional[str] = None
        self.bid_history: Dict[str, int] = {}
        self.round_count: int = 0
        self.game_log: List[str] = []
        self.bid_players: List[str] = []
    
    def add_player(self, player_id: str) -> bool:
        if len(self.players) >= 3:
            return False
        if player_id in self.players:
            return False
        self.players[player_id] = PlayerState(player_id)
        self.player_order.append(player_id)
        self.log(f"玩家 {player_id} 加入游戏")
        return True
    
    def start_game(self) -> bool:
        if len(self.players) < 3:
            return False
        
        deck = create_deck()
        random.shuffle(deck)
        
        for player in self.players.values():
            player.hand = deck[:17]
            player.sort_hand()
            deck = deck[17:]
        
        self.bottom_cards = deck[:3]
        
        self.phase = GamePhase.BIDDING
        self.current_bid = 0
        self.bid_winner = None
        self.bid_history = {}
        self.bid_players = []
        self.round_count = 0
        self.last_play = None
        self.last_valid_player = None
        
        self.log("游戏开始，发牌完成，进入叫分阶段")
        return True
    
    def get_current_player(self) -> Optional[PlayerState]:
        if not self.player_order:
            return None
        if self.current_player_idx >= len(self.player_order):
            return None
        player_id = self.player_order[self.current_player_idx]
        return self.players.get(player_id)
    
    def bid(self, player_id: str, score: int) -> Tuple[bool, str]:
        if self.phase != GamePhase.BIDDING:
            return False, "当前不是叫分阶段"
        
        if player_id != self.player_order[self.current_player_idx]:
            return False, "不是你的回合"
        
        if score < 0 or score > 3:
            return False, "叫分必须是0/1/2/3"
        
        if score > 0 and score <= self.current_bid:
            return False, f"叫分必须高于当前最高分{self.current_bid}"
        
        self.bid_history[player_id] = score
        self.bid_players.append(player_id)
        
        if score == 3:
            self.bid_winner = player_id
            self.current_bid = 3
            self._settle_bidding()
            return True, f"玩家 {player_id} 叫3分，叫分结束"
        
        if score > 0:
            self.bid_winner = player_id
            self.current_bid = score
        
        self.current_player_idx = (self.current_player_idx + 1) % 3
        
        if len(self.bid_players) >= 3:
            if self.bid_winner is None:
                random_player = random.choice(self.player_order)
                self.bid_winner = random_player
                self.current_bid = 1
                self._settle_bidding()
                return True, "无人叫分，随机选择地主"
            else:
                self._settle_bidding()
                return True, f"叫分结束，{self.bid_winner}以{self.current_bid}分成为地主"
        
        return True, f"玩家 {player_id} 叫{score}分"
    
    def _settle_bidding(self):
        landlord = self.players[self.bid_winner]
        landlord.is_landlord = True
        landlord.hand.extend(self.bottom_cards)
        landlord.sort_hand()
        
        self.landlord_id = self.bid_winner
        self.phase = GamePhase.PLAYING
        
        landlord_idx = self.player_order.index(self.bid_winner)
        self.current_player_idx = landlord_idx
        self.round_count = 0
        self.last_play = None
        self.last_valid_player = None
        
        self.log(f"{self.bid_winner}以{self.current_bid}分成为地主，获得底牌{self.bottom_cards}")
    
    def play_cards(self, player_id: str, cards: List[Card]) -> Tuple[bool, str]:
        if self.phase != GamePhase.PLAYING:
            return False, "当前不是出牌阶段"
        
        if player_id != self.player_order[self.current_player_idx]:
            return False, "不是你的回合"
        
        player = self.players[player_id]
        
        if not player.has_cards(cards):
            return False, "你没有这些牌"
        
        if cards:
            pattern = identify_pattern(cards)
            if pattern.pattern_type == PatternType.INVALID:
                return False, "非法牌型"
            
            if self.last_play is not None:
                last_player, last_cards, last_pattern = self.last_play
                if last_player != player_id:
                    if not pattern.can_beat(last_pattern):
                        return False, f"你的牌压不过上家的{last_pattern}"
            
            self.last_play = (player_id, cards, pattern)
            self.last_valid_player = player_id
        
        player.remove_cards(cards)
        player.cards_played += len(cards)
        
        card_strs = [str(c) for c in cards] if cards else ["不出"]
        self.log(f"玩家 {player_id} 出牌: {', '.join(card_strs)}")
        
        if not player.hand:
            self.phase = GamePhase.SETTLEMENT
            self._settle_game(player_id)
            return True, f"玩家 {player_id} 出完牌，游戏结束"
        
        self._next_player()
        return True, "出牌成功"
    
    def pass_turn(self, player_id: str) -> Tuple[bool, str]:
        if self.phase != GamePhase.PLAYING:
            return False, "当前不是出牌阶段"
        
        if player_id != self.player_order[self.current_player_idx]:
            return False, "不是你的回合"
        
        if self.last_valid_player == player_id:
            return False, "你上一轮出的牌，不能选择不出"
        
        self.log(f"玩家 {player_id} 选择不出")
        
        self._next_player()
        return True, "不出"
    
    def _next_player(self):
        passed_count = 0
        start_idx = self.current_player_idx
        
        for i in range(1, 4):
            idx = (self.current_player_idx + i) % 3
            pid = self.player_order[idx]
            
            if pid == self.last_valid_player:
                self.current_player_idx = idx
                self.last_play = None
                self.last_valid_player = None
                self.round_count += 1
                self.log(f"新一轮开始，由 {pid} 出牌")
                return
            
            if self.last_play and self.player_order[(idx - 1) % 3] == self.last_valid_player:
                passed_count += 1
        
        if passed_count >= 2 and self.last_play:
            pid = self.player_order[self.current_player_idx]
            self.log(f"两人连续不出，回到 {self.last_valid_player} 开始新一轮")
            idx = self.player_order.index(self.last_valid_player)
            self.current_player_idx = idx
            self.last_play = None
            self.last_valid_player = None
            self.round_count += 1
        else:
            self.current_player_idx = (self.current_player_idx + 1) % 3
    
    def _settle_game(self, winner_id: str):
        self.phase = GamePhase.ENDED
        
        is_landlord_win = self.players[winner_id].is_landlord
        multiplier = self.current_bid * 2 if is_landlord_win else self.current_bid
        
        for pid, player in self.players.items():
            if pid == winner_id:
                continue
            
            if is_landlord_win:
                if player.is_landlord:
                    continue
                player.score -= self.current_bid
            else:
                if not player.is_landlord:
                    player.score += self.current_bid
        
        landlord = self.players[self.landlord_id]
        if is_landlord_win:
            landlord.score += self.current_bid * 2
        else:
            landlord.score -= self.current_bid * 2
        
        self.log(f"游戏结束，{'地主' if is_landlord_win else '农民'}获胜")
        for pid, player in self.players.items():
            self.log(f"玩家 {pid} 当前分数: {player.score}")
    
    def get_valid_plays(self, player_id: str) -> List[List[Card]]:
        if self.phase != GamePhase.PLAYING:
            return []
        
        player = self.players.get(player_id)
        if not player:
            return []
        
        valid_plays = [[]]
        
        if self.last_play is None or self.last_valid_player == player_id:
            for card in player.hand:
                valid_plays.append([card])
            
            rank_counts = {}
            for card in player.hand:
                rank_counts[card.rank] = rank_counts.get(card.rank, 0) + 1
            
            for rank, count in rank_counts.items():
                cards_of_rank = [c for c in player.hand if c.rank == rank]
                if count >= 2:
                    valid_plays.append(cards_of_rank[:count])
                if count >= 3:
                    valid_plays.append(cards_of_rank[:count])
            
            return valid_plays
        
        last_pattern = self.last_play[2]
        
        if last_pattern.pattern_type == PatternType.SINGLE:
            for card in player.hand:
                pattern = identify_pattern([card])
                if pattern.can_beat(last_pattern):
                    valid_plays.append([card])
        
        elif last_pattern.pattern_type == PatternType.PAIR:
            rank_counts = {}
            for card in player.hand:
                rank_counts[card.rank] = rank_counts.get(card.rank, 0) + 1
            
            for rank, count in rank_counts.items():
                if count >= 2 and rank > last_pattern.primary_rank:
                    cards_of_rank = [c for c in player.hand if c.rank == rank][:2]
                    valid_plays.append(cards_of_rank)
        
        return valid_plays
    
    def log(self, message: str) -> None:
        self.game_log.append(message)