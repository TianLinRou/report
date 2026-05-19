## 1. 核心引擎 API (core/)

### 1.1 card.py - 牌定义模块

#### `class Suit(IntEnum)`
```python
class Suit(IntEnum):
    HEART = 0      # ♥ 红桃
    DIAMOND = 1    # ♦ 方块
    CLUB = 2       # ♣ 梅花
    SPADE = 3      # ♠ 黑桃
    JOKER = 4      # 🃏 王牌
```

#### `SUIT_SYMBOLS: List[str]`
```python
SUIT_SYMBOLS = ['♥', '♦', '♣', '♠', '🃏']
```

#### `SUIT_COLORS: Dict[Suit, str]`
```python
SUIT_COLORS = {
    Suit.HEART: 'red',
    Suit.DIAMOND: 'red',
    Suit.CLUB: 'black',
    Suit.SPADE: 'black',
    Suit.JOKER: 'joker'
}
```

#### `RANK_NAMES: Dict[int, str]`
```python
RANK_NAMES = {
    3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10',
    11: 'J', 12: 'Q', 13: 'K', 14: 'A', 15: '2',
    16: '小王', 17: '大王'
}
```

#### `@dataclass(frozen=True) class Card`
```python
@dataclass(frozen=True)
class Card:
    rank: int       # 3~17
    suit: Suit
    
    # 方法
    def __str__(self) -> str:
        # 返回字符串表示，如 "♥3" 或 "大王"
        pass
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def __lt__(self, other: Card) -> bool:
        # 按点数比较
        pass
    
    def __eq__(self, other: Card) -> bool:
        # 点数和花色都相同
        pass
    
    def __hash__(self) -> int:
        # 用于集合和字典
        pass
```

#### `create_deck() -> List[Card]`
```python
def create_deck() -> List[Card]:
    """
    创建一副完整的54张牌
    
    Returns:
        List[Card]: 包含54张牌的列表（4种花色×13点 + 2张王牌）
    """
    deck = []
    # 普通牌 (3~15, 四种花色)
    for rank in range(3, 16):
        for suit in [Suit.HEART, Suit.DIAMOND, Suit.CLUB, Suit.SPADE]:
            deck.append(Card(rank, suit))
    # 王牌
    deck.append(Card(16, Suit.JOKER))   # 小王
    deck.append(Card(17, Suit.JOKER))   # 大王
    return deck
```

---

### 1.2 pattern.py - 牌型识别模块

#### `class PatternType(IntEnum)`
```python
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
```

#### `class Pattern`
```python
class Pattern:
    def __init__(self, 
                 pattern_type: PatternType, 
                 primary_rank: int, 
                 length: int = 1, 
                 kickers: List[int] = None):
        self.type = pattern_type          # 牌型类型
        self.primary_rank = primary_rank  # 主牌点数
        self.length = length              # 连续长度
        self.kickers = kickers or []      # 带的牌点数
    
    def __str__(self) -> str:
        # 返回人类可读描述，如 "SINGLE(主牌:3)" 或 "STRAIGHT(主牌:7, 长度:5)"
        pass
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def can_beat(self, other: Pattern) -> bool:
        """
        判断当前牌型是否能压过另一个牌型
        
        Args:
            other: 要比较的牌型
            
        Returns:
            bool: 是否能压过
            
        规则:
        - 任何牌型都能压过 PASS
        - ROCKET 最大，能压所有
        - BOMB 能压非 BOMB/ROCKET
        - 同类型且同长度，比较 primary_rank
        - 不同类型不能压
        """
        if other.type == PatternType.PASS:
            return True
        if self.type == PatternType.ROCKET:
            return True
        if other.type == PatternType.ROCKET:
            return False
        if self.type == PatternType.BOMB and other.type != PatternType.BOMB:
            return True
        if other.type == PatternType.BOMB and self.type != PatternType.BOMB:
            return False
        if self.type != other.type:
            return False
        if self.length != other.length:
            return False
        return self.primary_rank > other.primary_rank
```

#### `identify_pattern(cards: List[Card]) -> Pattern`
```python
def identify_pattern(cards: List[Card]) -> Pattern:
    """
    识别一组牌是什么牌型
    
    Args:
        cards: 要识别的牌列表（空列表表示不出）
        
    Returns:
        Pattern: 识别出的牌型，非法返回 INVALID
        
    识别逻辑:
    1. 空列表 -> PASS
    2. 2张且是{16,17} -> ROCKET
    3. 1张 -> SINGLE
    4. 2张同点数 -> PAIR
    5. 3张同点数 -> TRIPLE
    6. 4张 = 3+1 -> TRIPLE_SINGLE
    7. 5张 = 3+2 -> TRIPLE_PAIR
    8. 4张同点数 -> BOMB
    9. ≥5张连续(3~A) -> STRAIGHT
    10. ≥6张偶数，全是对子连续 -> DOUBLE_STRAIGHT
    11. ≥6张3的倍数，全是三张连续 -> TRIPLE_STRAIGHT
    12. 6张 = 4+1+1 或 8张 = 4+2+2 -> FOUR_DOUBLE
    """
    if not cards:
        return Pattern(PatternType.PASS, 0)
    
    n = len(cards)
    ranks = sorted([c.rank for c in cards])
    rank_counts = Counter(ranks)
    unique_ranks = sorted(rank_counts.keys())
    count_values = sorted(rank_counts.values())
    
    # 根据 n 和 count_values 模式匹配牌型
    # ... (具体实现见代码)
    
    return Pattern(PatternType.INVALID, 0)
```

---

### 1.3 game_state.py - 游戏状态模块

#### `class GamePhase(IntEnum)`
```python
class GamePhase(IntEnum):
    WAITING = 0
    BIDDING = 1
    PLAYING = 2
    SETTLEMENT = 3
    ENDED = 4
```

#### `@dataclass class PlayerState`
```python
@dataclass
class PlayerState:
    player_id: str
    hand: List[Card] = field(default_factory=list)
    is_landlord: bool = False
    score: int = 0
    cards_played: int = 0
    
    def sort_hand(self) -> None:
        """按点数排序手牌"""
        self.hand.sort(key=lambda c: (c.rank, c.suit))
    
    def remove_cards(self, cards: List[Card]) -> bool:
        """
        从手牌中移除指定牌
        
        Args:
            cards: 要移除的牌列表
            
        Returns:
            bool: 是否成功（牌不存在返回False）
        """
        pass
    
    def has_cards(self, cards: List[Card]) -> bool:
        """
        检查是否持有指定牌（支持重复牌）
        
        Args:
            cards: 要检查的牌列表
            
        Returns:
            bool: 是否全部持有
        """
        pass
```

#### `class GameState`
```python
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
    
    def add_player(self, player_id: str) -> bool:
        """
        添加玩家到游戏
        
        Args:
            player_id: 唯一玩家标识
            
        Returns:
            bool: 是否添加成功（满3人或已存在返回False）
        """
        pass
    
    def start_game(self) -> bool:
        """
        开始游戏：洗牌、发牌、进入叫分阶段
        
        Returns:
            bool: 是否成功（不足3人返回False）
            
        Side Effects:
            - 洗牌并分发给3名玩家各17张
            - 留3张底牌
            - 设置 phase = BIDDING
            - 清空历史状态
        """
        pass
    
    def get_current_player(self) -> Optional[PlayerState]:
        """
        获取当前轮到的玩家
        
        Returns:
            PlayerState: 当前玩家状态，或 None
        """
        pass
    
    def bid(self, player_id: str, score: int) -> Tuple[bool, str]:
        """
        玩家叫分
        
        Args:
            player_id: 叫分玩家ID
            score: 0=不叫, 1/2/3=叫分
            
        Returns:
            Tuple[bool, str]: (是否成功, 消息)
            
        Raises:
            自动结束叫分并确定地主（当满足结束条件时）
        """
        pass
    
    def play_cards(self, player_id: str, cards: List[Card]) -> Tuple[bool, str]:
        """
        玩家出牌
        
        Args:
            player_id: 出牌玩家ID
            cards: 出的牌列表
            
        Returns:
            Tuple[bool, str]: (是否成功, 消息)
            
        Validation:
            1. 当前是 PLAYING 阶段
            2. 是玩家回合
            3. 玩家持有这些牌
            4. 牌型合法
            5. 能压过上家（如果需要）
            
        Side Effects:
            - 从手牌移除
            - 更新 last_play
            - 检查是否出完（触发结算）
            - 轮转下一家
        """
        pass
    
    def pass_turn(self, player_id: str) -> Tuple[bool, str]:
        """
        玩家选择不出
        
        Args:
            player_id: 玩家ID
            
        Returns:
            Tuple[bool, str]: (是否成功, 消息)
            
        Validation:
            1. 当前是 PLAYING 阶段
            2. 是玩家回合
            3. 不是新一轮（不能在自己上一轮后不出）
            
        Side Effects:
            - 轮转下一家
            - 检查是否两人连续不出（触发新一轮）
        """
        pass
    
    def get_valid_plays(self, player_id: str) -> List[List[Card]]:
        """
        获取玩家当前所有合法出牌组合
        
        Args:
            player_id: 玩家ID
            
        Returns:
            List[List[Card]]: 所有合法出牌组合，第一项可能是[]（表示不出）
            
        Note:
            用于AI决策，枚举所有组合并过滤非法选项
        """
        pass
    
    def log(self, message: str) -> None:
        """记录游戏日志"""
        pass
```

---

## 2. AI 系统 API (ai/)

### 2.1 base_ai.py - AI 基类与实现

#### `class BaseAI(ABC)`
```python
class BaseAI(ABC):
    def __init__(self, player_id: str, difficulty: str = "simple"):
        self.player_id = player_id
        self.difficulty = difficulty
    
    @abstractmethod
    def bid(self, game_state: GameState) -> int:
        """
        叫分决策
        
        Args:
            game_state: 当前游戏状态
            
        Returns:
            int: 叫分决策 (0/1/2/3)
        """
        pass
    
    @abstractmethod
    def play(self, game_state: GameState) -> List[Card]:
        """
        出牌决策
        
        Args:
            game_state: 当前游戏状态
            
        Returns:
            List[Card]: 要出的牌列表，空列表表示不出
        """
        pass
    
    def get_my_state(self, game_state: GameState) -> PlayerState:
        """获取自己的玩家状态"""
        return game_state.players[self.player_id]
```

#### `class RandomAI(BaseAI)`
```python
class RandomAI(BaseAI):
    def __init__(self, player_id: str):
        super().__init__(player_id, "simple")
    
    def bid(self, game_state: GameState) -> int:
        """
        随机叫分策略
        
        逻辑:
        1. 评估手牌强度（炸弹、王炸、大牌数量）
        2. 强度高叫高分，否则随机
        3. 只能叫比当前最高分高的分
        """
        pass
    
    def _evaluate_hand_strength(self, hand: List[Card]) -> int:
        """
        简单手牌评估
        
        Returns:
            int: 强度分数（0~30+）
        """
        pass
    
    def play(self, game_state: GameState) -> List[Card]:
        """
        随机出牌策略
        
        逻辑:
        1. 获取所有合法出牌组合
        2. 完全随机选择一种
        """
        pass
```

#### `class RuleBasedAI(BaseAI)`
```python
class RuleBasedAI(BaseAI):
    def __init__(self, player_id: str):
        super().__init__(player_id, "normal")
    
    def bid(self, game_state: GameState) -> int:
        """
        基于规则的叫分
        
        逻辑:
        1. 精细评估手牌（炸弹、王炸、2、A、顺子、三张）
        2. 达到阈值叫对应分数
        """
        pass
    
    def _evaluate_hand_strength(self, hand: List[Card]) -> int:
        """
        精细手牌评估
        
        评分项:
        - 炸弹: +10
        - 王炸: +15
        - 2: +4/张
        - A: +2/张
        - 顺子潜力: +连续长度
        - 三张: +2/组
        """
        pass
    
    def play(self, game_state: GameState) -> List[Card]:
        """
        基于规则的出牌策略
        
        优先级:
        1. 能一手出完 → 直接出
        2. 地主 → 出最小牌型
        3. 农民+队友出牌 → 不出或出小牌配合
        4. 否则 → 出中等大小牌
        """
        pass
```

#### `class RLAgent(BaseAI)` - Phase 4 实现
```python
class RLAgent(BaseAI):
    def __init__(self, player_id: str, model_path: str = "models/landlord_dqn.pt"):
        super().__init__(player_id, "hard")
        self.model = None  # 神经网络模型
        self.model_path = model_path
        self._load_model()
    
    def _load_model(self) -> None:
        """加载预训练模型权重"""
        pass
    
    def _encode_state(self, game_state: GameState) -> np.ndarray:
        """
        将游戏状态编码为神经网络输入向量
        
        编码内容:
        - 手牌: 17维向量（各点数数量）
        - 上家出牌: 17维 one-hot
        - 剩余牌统计: 17维向量
        - 角色: 3维 one-hot
        - 其他标量特征
        
        Returns:
            np.ndarray: 状态向量
        """
        pass
    
    def _mask_invalid_actions(self, q_values: np.ndarray, valid_actions: List[List[Card]]) -> np.ndarray:
        """
        将非法动作的Q值设为负无穷
        
        Args:
            q_values: 模型输出的Q值
            valid_actions: 合法动作列表
            
        Returns:
            np.ndarray: Mask后的Q值
        """
        pass
    
    def bid(self, game_state: GameState) -> int:
        """使用模型评估手牌价值，决定叫分"""
        pass
    
    def play(self, game_state: GameState) -> List[Card]:
        """
        使用RL模型决策出牌
        
        逻辑:
        1. 编码当前状态
        2. 模型前向传播得到Q值
        3. Mask非法动作
        4. 选择Q值最高的合法动作
        """
        pass
```

---

## 3. UI 系统 API (ui/)

### 3.1 组件基类

#### `class UIComponent(ABC)`
```python
class UIComponent(ABC):
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = True
        self.enabled = True
    
    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """绘制组件到屏幕"""
        pass
    
    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理输入事件
        
        Returns:
            bool: 是否消耗了事件
        """
        pass
    
    def is_hovered(self, mouse_pos: Tuple[int, int]) -> bool:
        """检查鼠标是否在组件上"""
        return self.rect.collidepoint(mouse_pos)
```

### 3.2 具体组件

#### `class Button(UIComponent)`
```python
class Button(UIComponent):
    def __init__(self, x: int, y: int, w: int, h: int, 
                 text: str, callback: Callable, 
                 font: pygame.font.Font = None,
                 color: Tuple[int, int, int] = (70, 120, 220),
                 hover_color: Tuple[int, int, int] = (100, 150, 255)):
        super().__init__(x, y, w, h)
        self.text = text
        self.callback = callback
        self.color = color
        self.hover_color = hover_color
        self.hovered = False
    
    def draw(self, screen: pygame.Surface) -> None:
        """绘制圆角矩形按钮 + 文字"""
        pass
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理鼠标事件
        - MOUSEMOTION: 更新hover状态
        - MOUSEBUTTONDOWN: 触发callback
        """
        pass
```

#### `class CardSprite(UIComponent)`
```python
class CardSprite(UIComponent):
    def __init__(self, card: Card, x: int, y: int, 
                 width: int = 80, height: int = 120):
        super().__init__(x, y, width, height)
        self.card = card
        self.selected = False      # 是否被选中
        self.face_up = True        # 是否正面朝上
        self.offset_y = 0          # 选中时的向上偏移
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制扑克牌
        - 正面：白色背景 + 花色符号 + 点数文字（红色/黑色）
        - 背面：蓝色花纹
        - 选中状态：向上偏移20px
        """
        pass
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理点击事件
        - 点击切换selected状态
        - 更新offset_y
        """
        pass
    
    def toggle_select(self) -> None:
        """切换选中状态"""
        self.selected = not self.selected
        self.offset_y = -20 if self.selected else 0
```

#### `class CardCounterUI(UIComponent)`
```python
class CardCounterUI(UIComponent):
    def __init__(self, x: int, y: int):
        super().__init__(x, y, 800, 40)
        self.remaining: Dict[int, int] = {}  # 各点数剩余数量
    
    def update(self, game_state: GameState) -> None:
        """根据游戏状态更新剩余牌统计"""
        pass
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制记牌器
        - 横向排列 3~大王 的剩余数量
        - 已出完：灰色显示
        - 剩余少（≤2）：红色高亮
        - 正常：黑色显示
        """
        pass
```

#### `class ChatWindow(UIComponent)`
```python
class ChatWindow(UIComponent):
    def __init__(self, x: int, y: int, w: int, h: int):
        super().__init__(x, y, w, h)
        self.messages: List[Tuple[str, str]] = []  # (sender, content)
        self.input_text: str = ""
        self.quick_messages: List[str] = [
            "快点吧，我等到花儿都谢了",
            "你的牌打得也太好了",
            "合作愉快",
            "不要走，决战到天亮"
        ]
    
    def add_message(self, sender: str, content: str) -> None:
        """添加消息到历史"""
        pass
    
    def send_message(self, content: str) -> None:
        """发送消息（本地显示 + 网络发送）"""
        pass
    
    def draw(self, screen: pygame.Surface) -> None:
        """绘制聊天窗口：消息列表 + 输入框 + 快捷消息按钮"""
        pass
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """处理键盘输入和按钮点击"""
        pass
```

### 3.3 游戏界面

#### `class GameScreen`
```python
class GameScreen:
    def __init__(self, screen: pygame.Surface, game_state: GameState):
        self.screen = screen
        self.game_state = game_state
        self.card_sprites: Dict[str, List[CardSprite]] = {}  # 各玩家的牌精灵
        self.buttons: List[Button] = []
        self.chat_window: Optional[ChatWindow] = None
        self.card_counter: Optional[CardCounterUI] = None
    
    def init_layout(self) -> None:
        """
        初始化界面布局
        - 计算牌桌中心位置
        - 排列玩家手牌位置（底部扇形展开）
        - 放置操作按钮
        - 初始化记牌器位置
        """
        pass
    
    def update(self, dt: float) -> None:
        """更新动画和状态（每帧调用）"""
        pass
    
    def draw(self) -> None:
        """
        绘制完整游戏画面
        1. 绘制背景（牌桌绿色）
        2. 绘制记牌器
        3. 绘制对手手牌（背面）
        4. 绘制出牌区
        5. 绘制我的手牌（正面，可交互）
        6. 绘制操作按钮
        7. 绘制当前玩家指示器
        8. 绘制聊天窗口（如果打开）
        """
        pass
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """分发事件到各组件"""
        pass
    
    def animate_play_cards(self, player_id: str, cards: List[Card]) -> None:
        """出牌动画：牌从手牌区飞移到出牌区"""
        pass
    
    def show_bid_dialog(self, callback: Callable[[int], None]) -> None:
        """显示叫分对话框（1分/2分/3分/不叫）"""
        pass
    
    def show_game_over(self, winner_id: str, scores: Dict[str, int]) -> None:
        """显示游戏结算界面"""
        pass
```

---

## 4. 音效系统 API (audio/)

### 4.1 AudioManager

```python
class AudioManager:
    def __init__(self):
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.music_volume: float = 0.5
        self.sfx_volume: float = 0.7
        self.voice_volume: float = 0.8
        self.enabled: bool = True
    
    def load_sounds(self, assets_dir: str) -> None:
        """从目录加载所有音效文件"""
        pass
    
    def play_sound(self, sound_name: str) -> None:
        """
        播放音效
        
        Args:
            sound_name: 音效名称，如 "bomb", "rocket", "play_card", "click"
        """
        pass
    
    def play_music(self, music_name: str, loop: bool = True) -> None:
        """播放背景音乐"""
        pass
    
    def stop_music(self) -> None:
        """停止背景音乐"""
        pass
    
    def speak(self, text: str, use_pre_recorded: bool = True) -> None:
        """
        语音播报
        
        Args:
            text: 要播报的文本
            use_pre_recorded: 优先使用预录音频，否则用TTS
            
        实现:
        1. 检查是否有预录音频文件
        2. 有则播放音频文件
        3. 无则使用 pyttsx3 / edge-tts 合成语音
        """
        pass
    
    def set_volume(self, channel: str, volume: float) -> None:
        """
        设置音量
        
        Args:
            channel: "music" | "sfx" | "voice"
            volume: 0.0 ~ 1.0
        """
        pass
```

---

## 5. 网络系统 API (network/)

### 5.1 客户端 (client.py)

```python
class NetworkClient:
    def __init__(self, server_url: str = "ws://localhost:8765"):
        self.server_url = server_url
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.connected: bool = False
        self.user_id: Optional[str] = None
        self.token: Optional[str] = None
        self.message_handlers: Dict[str, Callable] = {}
        self.reconnect_attempts: int = 0
        self.max_reconnect: int = 5
    
    async def connect(self) -> bool:
        """
        连接到服务器
        
        Returns:
            bool: 是否连接成功
            
        自动处理:
        - 断线重连（指数退避）
        - 心跳保活
        """
        pass
    
    async def disconnect(self) -> None:
        """断开连接"""
        pass
    
    async def send(self, msg_type: str, payload: Dict) -> None:
        """
        发送消息到服务器
        
        Args:
            msg_type: 消息类型
            payload: 消息数据
            
        自动添加:
        - user_id
        - token
        - timestamp
        - seq（序列号）
        """
        pass
    
    async def register(self, username: str, password: str) -> Tuple[bool, str]:
        """用户注册"""
        pass
    
    async def login(self, username: str, password: str) -> Tuple[bool, str]:
        """用户登录，获取token"""
        pass
    
    async def match_request(self, game_mode: str = "classic") -> None:
        """
        请求随机匹配
        
        Args:
            game_mode: 游戏模式
        """
        pass
    
    async def match_cancel(self) -> None:
        """取消匹配"""
        pass
    
    async def create_room(self) -> Tuple[bool, str]:
        """
        创建房间
        
        Returns:
            Tuple[bool, str]: (是否成功, 房间号)
        """
        pass
    
    async def join_room(self, room_code: str) -> Tuple[bool, str]:
        """加入房间"""
        pass
    
    async def leave_room(self) -> None:
        """离开房间"""
        pass
    
    async def send_game_action(self, action_type: str, cards: List[Card]) -> None:
        """发送游戏操作（出牌/不出/叫分）"""
        pass
    
    async def send_chat(self, message: str) -> None:
        """发送聊天消息"""
        pass
    
    def on(self, msg_type: str, handler: Callable) -> None:
        """注册消息处理器"""
        self.message_handlers[msg_type] = handler
    
    async def _receive_loop(self) -> None:
        """
        接收循环（后台运行）
        
        处理:
        1. 解析JSON消息
        2. 根据msg_type分发到对应handler
        3. 处理心跳响应
        """
        pass
    
    async def _heartbeat(self) -> None:
        """定时发送心跳包（每30秒）"""
        pass
```

### 5.2 服务器 (server.py)

```python
class GameServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: Dict[str, websockets.WebSocketServerProtocol] = {}
        self.users: Dict[str, User] = {}           # 在线用户
        self.rooms: Dict[str, GameRoom] = {}       # 活跃房间
        self.match_queue: List[str] = []           # 匹配队列
        self.db: sqlite3.Connection = None
    
    async def start(self) -> None:
        """启动WebSocket服务器"""
        pass
    
    async def handle_client(self, websocket, path) -> None:
        """
        处理客户端连接
        
        生命周期:
        1. 连接建立
        2. 认证（login/register）
        3. 消息处理循环
        4. 断线处理（清理资源、通知房间）
        """
        pass
    
    async def handle_message(self, user_id: str, message: Dict) -> None:
        """
        处理客户端消息
        
        根据msg_type路由:
        - login/register -> 用户系统
        - match_request/cancel -> 匹配系统
        - room_create/join/leave/start -> 房间系统
        - game_action -> 游戏逻辑
        - chat_message -> 聊天转发
        - heartbeat -> 更新存活时间
        """
        pass
    
    async def broadcast_to_room(self, room_id: str, message: Dict, exclude: List[str] = None) -> None:
        """向房间内所有玩家广播消息"""
        pass
    
    async def validate_action(self, room_id: str, user_id: str, action: Dict) -> Tuple[bool, str]:
        """
        校验游戏操作合法性（防作弊）
        
        校验项:
        1. 是否玩家回合
        2. 是否持有这些牌
        3. 牌型是否合法
        4. 是否能压过上家
        """
        pass


class GameRoom:
    def __init__(self, room_id: str, host_id: str):
        self.room_id = room_id
        self.host_id = host_id
        self.players: List[str] = [host_id]
        self.game_state: Optional[GameState] = None
        self.status: str = "waiting"  # waiting/playing/ended
        self.created_at: float = time.time()
    
    def add_player(self, player_id: str) -> bool:
        """添加玩家（最多3人）"""
        pass
    
    def remove_player(self, player_id: str) -> None:
        """移除玩家"""
        pass
    
    def start_game(self) -> bool:
        """开始游戏（需3人）"""
        pass
    
    def get_snapshot(self) -> Dict:
        """获取游戏状态快照（用于断线重连）"""
        pass
```

---

## 6. 数据存储 API (db/)

```python
class Database:
    def __init__(self, db_path: str = "data/landlord.db"):
        self.conn: sqlite3.Connection = None
        self.db_path = db_path
    
    def connect(self) -> None:
        """建立数据库连接，创建表结构"""
        pass
    
    def create_tables(self) -> None:
        """
        创建表:
        - users: 用户表
        - games: 对局记录表
        - rankings: 排行榜视图
        """
        pass
    
    def register_user(self, username: str, password_hash: str) -> Tuple[bool, str]:
        """注册新用户"""
        pass
    
    def login_user(self, username: str, password_hash: str) -> Tuple[bool, str, str]:
        """
        用户登录
        
        Returns:
            (是否成功, 消息, token)
        """
        pass
    
    def get_user_stats(self, user_id: str) -> Dict:
        """获取用户统计信息"""
        pass
    
    def update_score(self, user_id: str, score_change: int, is_win: bool) -> None:
        """更新用户积分和战绩"""
        pass
    
    def record_game(self, game_data: Dict) -> None:
        """记录一场对局"""
        pass
    
    def get_leaderboard(self, limit: int = 100) -> List[Dict]:
        """
        获取排行榜
        
        Returns:
            List[Dict]: [{rank, user_id, username, score, win_rate}, ...]
        """
        pass
    
    def get_user_rank(self, user_id: str) -> int:
        """获取用户当前排名"""
        pass
    
    def get_game_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """获取用户历史战绩"""
        pass
```

---

## 7. 配置系统 API (config.py)

```python
@dataclass
class GameConfig:
    """游戏配置数据类"""
    # 音频设置
    music_enabled: bool = True
    music_volume: float = 0.5
    sfx_enabled: bool = True
    sfx_volume: float = 0.7
    voice_enabled: bool = True
    voice_volume: float = 0.8
    
    # 游戏设置
    ai_difficulty: str = "normal"  # simple/normal/hard
    animation_speed: float = 1.0
    
    # 网络设置
    server_url: str = "ws://localhost:8765"
    auto_reconnect: bool = True
    
    # 用户设置
    username: str = ""
    token: str = ""
    
    # 显示设置
    screen_width: int = 1280
    screen_height: int = 720
    fullscreen: bool = False


class ConfigManager:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config: GameConfig = GameConfig()
    
    def load(self) -> None:
        """从文件加载配置"""
        pass
    
    def save(self) -> None:
        """保存配置到文件"""
        pass
    
    def get(self, key: str) -> Any:
        """获取配置项"""
        pass
    
    def set(self, key: str, value: Any) -> None:
        """设置配置项并自动保存"""
        pass
    
    def reset_to_default(self) -> None:
        """恢复默认配置"""
        pass
```

---

## 8. 主程序入口 (main.py)

```python
def main():
    """
    主程序入口
    
    流程:
    1. 初始化Pygame
    2. 加载配置
    3. 初始化音频系统
    4. 显示主菜单
    5. 根据用户选择进入对应模式:
       - 单机模式: 创建GameState + AI对手，启动GameScreen
       - 网络模式: 连接服务器，进入匹配/房间
       - 排行榜: 查询数据库显示
       - 设置: 修改配置
    6. 主循环: 事件处理 -> 状态更新 -> 绘制
    7. 退出时保存配置
    """
    pass

if __name__ == "__main__":
    main()
```

---

## 接口依赖关系图

```
main.py
├── GameConfig / ConfigManager
├── AudioManager
├── GameScreen (Pygame)
│   ├── CardSprite
│   ├── Button
│   ├── CardCounterUI
│   ├── ChatWindow
│   └── GameState (core)
│       ├── Card (core)
│       └── Pattern (core)
├── NetworkClient (network) [可选]
│   └── 连接 GameServer (network)
│       └── Database (db)
└── BaseAI / RandomAI / RuleBasedAI / RLAgent (ai)
```

---

*文档版本：v1.0*
*创建日期：2026-05-14*
*基于：spec.md v1.0, requirement.md v1.0*
'''
