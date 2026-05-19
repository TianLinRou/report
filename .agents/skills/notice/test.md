## 1. 测试策略

### 1.1 测试层级

| 层级 | 类型 | 工具 | 覆盖率目标 |
|------|------|------|-----------|
| 单元测试 | 函数/类级别 | pytest | ≥ 90% |
| 集成测试 | 模块间交互 | pytest | ≥ 80% |
| 系统测试 | 完整游戏流程 | 手动 + 自动化 | 核心流程100% |
| 性能测试 | 帧率/延迟/内存 | pytest + 自定义脚本 | 达标即可 |
| 兼容性测试 | 多平台运行 | 手动 | Windows 10/11 |

### 1.2 测试目录结构

```
tests/
├── unit/
│   ├── test_card.py
│   ├── test_pattern.py
│   ├── test_game_state.py
│   ├── test_ai.py
│   └── test_network.py
├── integration/
│   ├── test_game_flow.py
│   └── test_network_game.py
├── system/
│   └── test_full_game.py
├── performance/
│   └── test_performance.py
└── conftest.py
```

---

## 2. 核心引擎测试 (core/)

### 2.1 牌定义测试 (test_card.py)

#### TEST-CARD-001: 创建一副完整牌
```python
def test_create_deck():
    """
    目标: 验证 create_deck() 生成54张标准牌
    
    输入: 无
    预期输出: 
        - 返回列表长度为54
        - 包含4种花色各13张(3~A,2)
        - 包含小王(rank=16)和大王(rank=17)
        - 无重复牌
    
    验证方法: 断言列表长度、统计花色数量、检查唯一性
    """
    deck = create_deck()
    assert len(deck) == 54
    
    # 验证花色分布
    suits = Counter(c.suit for c in deck)
    assert suits[Suit.HEART] == 13
    assert suits[Suit.DIAMOND] == 13
    assert suits[Suit.CLUB] == 13
    assert suits[Suit.SPADE] == 13
    assert suits[Suit.JOKER] == 2
    
    # 验证点数范围
    ranks = [c.rank for c in deck]
    assert min(ranks) == 3
    assert max(ranks) == 17
    
    # 验证唯一性
    assert len(set(deck)) == 54
```

#### TEST-CARD-002: 牌的字符串表示
```python
def test_card_str():
    """
    目标: 验证 Card.__str__() 输出正确
    
    输入: 
        - Card(3, Suit.HEART)
        - Card(14, Suit.SPADE)
        - Card(16, Suit.JOKER)
    
    预期输出:
        - "♥3"
        - "♠A"
        - "小王"
    
    验证方法: 断言字符串等于预期值
    """
    assert str(Card(3, Suit.HEART)) == "♥3"
    assert str(Card(14, Suit.SPADE)) == "♠A"
    assert str(Card(16, Suit.JOKER)) == "小王"
    assert str(Card(17, Suit.JOKER)) == "大王"
```

#### TEST-CARD-003: 牌的比较运算
```python
def test_card_comparison():
    """
    目标: 验证 Card 支持比较运算
    
    输入:
        - card1 = Card(3, Suit.HEART)
        - card2 = Card(4, Suit.CLUB)
        - card3 = Card(3, Suit.DIAMOND)
    
    预期输出:
        - card1 < card2 (点数比较)
        - card1 != card3 (不同花色，但点数相同，dataclass frozen 视为不同)
        - Card(15, Suit.HEART) > Card(14, Suit.SPADE) (2 > A)
        - Card(17, Suit.JOKER) > Card(16, Suit.JOKER) (大王 > 小王)
    
    验证方法: 断言比较结果
    """
    assert Card(3, Suit.HEART) < Card(4, Suit.CLUB)
    assert Card(3, Suit.HEART) != Card(3, Suit.DIAMOND)
    assert Card(15, Suit.HEART) > Card(14, Suit.SPADE)
    assert Card(17, Suit.JOKER) > Card(16, Suit.JOKER)
```

#### TEST-CARD-004: 牌的可哈希性
```python
def test_card_hash():
    """
    目标: 验证 Card 可作为字典键和集合元素
    
    输入: 多张 Card 对象
    预期输出: 可正常放入 set 和 dict
    
    验证方法: 创建 set 和 dict，断言长度正确
    """
    cards = {Card(3, Suit.HEART), Card(3, Suit.DIAMOND), Card(4, Suit.HEART)}
    assert len(cards) == 3
    
    card_dict = {Card(3, Suit.HEART): "value1"}
    assert card_dict[Card(3, Suit.HEART)] == "value1"
```

---

### 2.2 牌型识别测试 (test_pattern.py)

#### TEST-PAT-001: 单张牌型识别
```python
def test_single():
    """
    目标: 验证单张牌识别
    
    输入: [Card(3, Suit.HEART)]
    预期输出: Pattern(SINGLE, primary_rank=3)
    
    验证: pattern.type == SINGLE, primary_rank == 3
    """
    pattern = identify_pattern([Card(3, Suit.HEART)])
    assert pattern.type == PatternType.SINGLE
    assert pattern.primary_rank == 3
```

#### TEST-PAT-002: 对子牌型识别
```python
def test_pair():
    """
    目标: 验证对子识别
    
    输入: [Card(3, Suit.HEART), Card(3, Suit.DIAMOND)]
    预期输出: Pattern(PAIR, primary_rank=3)
    """
    pattern = identify_pattern([Card(3, Suit.HEART), Card(3, Suit.DIAMOND)])
    assert pattern.type == PatternType.PAIR
    assert pattern.primary_rank == 3
```

#### TEST-PAT-003: 三张牌型识别
```python
def test_triple():
    """
    目标: 验证三张识别
    
    输入: [Card(5, Suit.HEART), Card(5, Suit.DIAMOND), Card(5, Suit.CLUB)]
    预期输出: Pattern(TRIPLE, primary_rank=5)
    """
    pattern = identify_pattern([Card(5, Suit.HEART), Card(5, Suit.DIAMOND), Card(5, Suit.CLUB)])
    assert pattern.type == PatternType.TRIPLE
    assert pattern.primary_rank == 5
```

#### TEST-PAT-004: 三带一识别
```python
def test_triple_single():
    """
    目标: 验证三带一识别
    
    输入: [Card(7, Suit.HEART), Card(7, Suit.DIAMOND), Card(7, Suit.CLUB), Card(3, Suit.SPADE)]
    预期输出: Pattern(TRIPLE_SINGLE, primary_rank=7, kickers=[3])
    """
    pattern = identify_pattern([
        Card(7, Suit.HEART), Card(7, Suit.DIAMOND), Card(7, Suit.CLUB), Card(3, Suit.SPADE)
    ])
    assert pattern.type == PatternType.TRIPLE_SINGLE
    assert pattern.primary_rank == 7
    assert pattern.kickers == [3]
```

#### TEST-PAT-005: 三带二识别
```python
def test_triple_pair():
    """
    目标: 验证三带二识别
    
    输入: [Card(9, H), Card(9, D), Card(9, C), Card(4, H), Card(4, D)]
    预期输出: Pattern(TRIPLE_PAIR, primary_rank=9, kickers=[4])
    """
    pattern = identify_pattern([
        Card(9, Suit.HEART), Card(9, Suit.DIAMOND), Card(9, Suit.CLUB),
        Card(4, Suit.HEART), Card(4, Suit.DIAMOND)
    ])
    assert pattern.type == PatternType.TRIPLE_PAIR
    assert pattern.primary_rank == 9
```

#### TEST-PAT-006: 顺子识别
```python
def test_straight():
    """
    目标: 验证顺子识别（≥5张连续）
    
    输入: [3,4,5,6,7] 各一张
    预期输出: Pattern(STRAIGHT, primary_rank=7, length=5)
    
    边界:
        - [10,J,Q,K,A] -> STRAIGHT, primary=14, length=5
        - [3,4,5,6,7,8,9,10,J,Q,K,A] -> STRAIGHT, primary=14, length=12
        - [2,3,4,5,6] -> INVALID (包含2)
    """
    # 正常顺子
    cards = [Card(r, Suit.HEART) for r in range(3, 8)]
    pattern = identify_pattern(cards)
    assert pattern.type == PatternType.STRAIGHT
    assert pattern.primary_rank == 7
    assert pattern.length == 5
    
    # 最大顺子到A
    cards = [Card(r, Suit.HEART) for r in range(10, 15)]
    pattern = identify_pattern(cards)
    assert pattern.type == PatternType.STRAIGHT
    assert pattern.primary_rank == 14
    
    # 包含2的非法顺子
    cards = [Card(2, Suit.HEART), Card(3, Suit.HEART), Card(4, Suit.HEART),
             Card(5, Suit.HEART), Card(6, Suit.HEART)]
    pattern = identify_pattern(cards)
    assert pattern.type == PatternType.INVALID
```

#### TEST-PAT-007: 连对识别
```python
def test_double_straight():
    """
    目标: 验证连对识别（≥3对连续）
    
    输入: [3,3,4,4,5,5]
    预期输出: Pattern(DOUBLE_STRAIGHT, primary_rank=5, length=3)
    """
    cards = [
        Card(3, Suit.HEART), Card(3, Suit.DIAMOND),
        Card(4, Suit.HEART), Card(4, Suit.DIAMOND),
        Card(5, Suit.HEART), Card(5, Suit.DIAMOND)
    ]
    pattern = identify_pattern(cards)
    assert pattern.type == PatternType.DOUBLE_STRAIGHT
    assert pattern.primary_rank == 5
    assert pattern.length == 3
```

#### TEST-PAT-008: 飞机识别
```python
def test_triple_straight():
    """
    目标: 验证飞机识别（≥2个连续三张）
    
    输入: [3,3,3,4,4,4]
    预期输出: Pattern(TRIPLE_STRAIGHT, primary_rank=4, length=2)
    """
    cards = [
        Card(3, Suit.HEART), Card(3, Suit.DIAMOND), Card(3, Suit.CLUB),
        Card(4, Suit.HEART), Card(4, Suit.DIAMOND), Card(4, Suit.CLUB)
    ]
    pattern = identify_pattern(cards)
    assert pattern.type == PatternType.TRIPLE_STRAIGHT
    assert pattern.primary_rank == 4
    assert pattern.length == 2
```

#### TEST-PAT-009: 炸弹识别
```python
def test_bomb():
    """
    目标: 验证炸弹识别
    
    输入: [Card(6, H), Card(6, D), Card(6, C), Card(6, S)]
    预期输出: Pattern(BOMB, primary_rank=6)
    """
    pattern = identify_pattern([
        Card(6, Suit.HEART), Card(6, Suit.DIAMOND),
        Card(6, Suit.CLUB), Card(6, Suit.SPADE)
    ])
    assert pattern.type == PatternType.BOMB
    assert pattern.primary_rank == 6
```

#### TEST-PAT-010: 王炸识别
```python
def test_rocket():
    """
    目标: 验证王炸识别
    
    输入: [Card(16, JOKER), Card(17, JOKER)]
    预期输出: Pattern(ROCKET, primary_rank=17)
    """
    pattern = identify_pattern([Card(16, Suit.JOKER), Card(17, Suit.JOKER)])
    assert pattern.type == PatternType.ROCKET
    assert pattern.primary_rank == 17
```

#### TEST-PAT-011: 四带二识别
```python
def test_four_double():
    """
    目标: 验证四带二识别
    
    输入1: [8,8,8,8,3,5] -> FOUR_DOUBLE, primary=8
    输入2: [8,8,8,8,3,3,5,5] -> FOUR_DOUBLE, primary=8
    """
    # 四带两单
    pattern = identify_pattern([
        Card(8, Suit.HEART), Card(8, Suit.DIAMOND), Card(8, Suit.CLUB), Card(8, Suit.SPADE),
        Card(3, Suit.HEART), Card(5, Suit.HEART)
    ])
    assert pattern.type == PatternType.FOUR_DOUBLE
    assert pattern.primary_rank == 8
    
    # 四带两对
    pattern = identify_pattern([
        Card(8, Suit.HEART), Card(8, Suit.DIAMOND), Card(8, Suit.CLUB), Card(8, Suit.SPADE),
        Card(3, Suit.HEART), Card(3, Suit.DIAMOND),
        Card(5, Suit.HEART), Card(5, Suit.DIAMOND)
    ])
    assert pattern.type == PatternType.FOUR_DOUBLE
```

#### TEST-PAT-012: 非法牌型识别
```python
def test_invalid_patterns():
    """
    目标: 验证非法牌型返回INVALID
    
    输入:
        - [3,4] (不连续的两张)
        - [3,3,4] (不成型)
        - [3,3,3,4,4] (三带二但带的是对子？不，这是5张，应该是INVALID)
        - [] (空列表 -> PASS，不是INVALID)
    """
    assert identify_pattern([Card(3, Suit.HEART), Card(4, Suit.HEART)]).type == PatternType.INVALID
    assert identify_pattern([Card(3, Suit.HEART), Card(3, Suit.DIAMOND), Card(4, Suit.HEART)]).type == PatternType.INVALID
    assert identify_pattern([]).type == PatternType.PASS
```

#### TEST-PAT-013: 牌型大小比较
```python
def test_pattern_comparison():
    """
    目标: 验证 Pattern.can_beat() 逻辑
    
    测试用例:
        - SINGLE(5) > SINGLE(3) ✓
        - SINGLE(5) > PAIR(3) ✗ (不同类型)
        - PAIR(5) > PAIR(3) ✓
        - BOMB(3) > PAIR(A) ✓
        - BOMB(5) > BOMB(3) ✓
        - ROCKET > BOMB(A) ✓
        - PASS 可以被任何牌型压 ✓
        - 任何牌型不能压 ROCKET ✗
    """
    # 同类型比较
    assert Pattern(PatternType.SINGLE, 5).can_beat(Pattern(PatternType.SINGLE, 3))
    assert not Pattern(PatternType.SINGLE, 5).can_beat(Pattern(PatternType.PAIR, 3))
    
    # 炸弹压普通
    assert Pattern(PatternType.BOMB, 3).can_beat(Pattern(PatternType.PAIR, 14))
    
    # 炸弹之间比较
    assert Pattern(PatternType.BOMB, 5).can_beat(Pattern(PatternType.BOMB, 3))
    
    # 王炸最大
    assert Pattern(PatternType.ROCKET, 17).can_beat(Pattern(PatternType.BOMB, 15))
    
    # 不能压王炸
    assert not Pattern(PatternType.BOMB, 15).can_beat(Pattern(PatternType.ROCKET, 17))
    
    # 压PASS
    assert Pattern(PatternType.SINGLE, 3).can_beat(Pattern(PatternType.PASS, 0))
```

---

### 2.3 游戏状态测试 (test_game_state.py)

#### TEST-GS-001: 添加玩家
```python
def test_add_player():
    """
    目标: 验证添加玩家逻辑
    
    输入: 添加3个不同ID的玩家，再添加第4个
    预期输出:
        - 前3个返回True
        - 第4个返回False（已满）
        - 重复ID返回False
    """
    game = GameState()
    assert game.add_player("P1")
    assert game.add_player("P2")
    assert game.add_player("P3")
    assert not game.add_player("P4")  # 已满
    assert not game.add_player("P1")  # 重复
```

#### TEST-GS-002: 开始游戏发牌
```python
def test_start_game():
    """
    目标: 验证开始游戏和发牌
    
    输入: 3人加入后调用start_game()
    预期输出:
        - 返回True
        - 每人17张牌
        - 3张底牌
        - 阶段变为BIDDING
        - 总牌数54张
    """
    game = GameState()
    game.add_player("P1")
    game.add_player("P2")
    game.add_player("P3")
    
    assert game.start_game()
    assert game.phase == GamePhase.BIDDING
    assert len(game.players["P1"].hand) == 17
    assert len(game.players["P2"].hand) == 17
    assert len(game.players["P3"].hand) == 17
    assert len(game.bottom_cards) == 3
    
    # 验证所有牌唯一
    all_cards = game.players["P1"].hand + game.players["P2"].hand + game.players["P3"].hand + game.bottom_cards
    assert len(set(all_cards)) == 54
```

#### TEST-GS-003: 叫分流程
```python
def test_bidding_flow():
    """
    目标: 验证叫分流程
    
    场景:
        1. P1叫2分
        2. P2不叫
        3. P3叫3分（直接结束，P3是地主）
    
    预期输出:
        - 所有叫分返回True
        - 地主是P3
        - 底分3分
        - P3手牌20张（含底牌）
        - 阶段变为PLAYING
    """
    game = setup_game_with_3_players()  # 辅助函数
    
    success, _ = game.bid("P1", 2)
    assert success
    assert game.current_bid == 2
    
    success, _ = game.bid("P2", 0)
    assert success
    
    success, _ = game.bid("P3", 3)
    assert success
    
    assert game.phase == GamePhase.PLAYING
    assert game.landlord_id == "P3"
    assert game.current_bid == 3
    assert len(game.players["P3"].hand) == 20
```

#### TEST-GS-004: 叫分边界条件
```python
def test_bidding_edge_cases():
    """
    目标: 验证叫分边界条件
    
    测试:
        - 非当前玩家叫分 -> False
        - 叫分不在[0,1,2,3] -> False
        - 叫分不大于当前最高分 -> False
        - 三人都叫0 -> 随机选地主，底分1
    """
    game = setup_game_with_3_players()
    
    # 非当前玩家叫分
    success, _ = game.bid("P2", 1)
    assert not success
    
    # 叫分4（非法）
    success, _ = game.bid("P1", 4)
    assert not success
    
    # 叫分不大于当前
    game.bid("P1", 2)
    success, _ = game.bid("P2", 1)
    assert not success
    
    # 三人都叫0
    game2 = setup_game_with_3_players()
    game2.bid("P1", 0)
    game2.bid("P2", 0)
    game2.bid("P3", 0)
    assert game2.landlord_id is not None
    assert game2.current_bid == 1
```

#### TEST-GS-005: 出牌流程
```python
def test_play_cards():
    """
    目标: 验证正常出牌流程
    
    场景:
        1. 地主P1出单张3
        2. P2出单张5（压过）
        3. P3不出
        4. P1不出（连续两人不出，新一轮开始）
        5. P2出对子
    
    预期:
        - 所有合法出牌成功
        - 手牌正确减少
        - 最后出牌的人记录正确
        - 新一轮判定正确
    """
    game = setup_game_with_landlord()  # P1是地主
    
    # P1出单张3
    p1_hand = game.players["P1"].hand.copy()
    card3 = [c for c in p1_hand if c.rank == 3][0]
    success, _ = game.play_cards("P1", [card3])
    assert success
    assert len(game.players["P1"].hand) == 19
    
    # P2出单张5压过
    p2_hand = game.players["P2"].hand.copy()
    card5 = [c for c in p2_hand if c.rank == 5][0]
    success, _ = game.play_cards("P2", [card5])
    assert success
    
    # P3不出
    success, _ = game.pass_turn("P3")
    assert success
    
    # P1不出（连续两人不出，新一轮）
    success, _ = game.pass_turn("P1")
    assert success
    assert game.last_play is None  # 新一轮
```

#### TEST-GS-006: 出牌非法情况
```python
def test_play_cards_invalid():
    """
    目标: 验证出牌非法情况
    
    测试:
        - 非玩家回合出牌 -> False
        - 没有这些牌 -> False
        - 非法牌型 -> False
        - 压不过上家 -> False
        - 新一轮必须出牌（不能不出） -> False
    """
    game = setup_game_with_landlord()
    
    # 非回合出牌
    success, _ = game.play_cards("P2", [game.players["P2"].hand[0]])
    assert not success
    
    # 没有这些牌
    success, _ = game.play_cards("P1", [Card(3, Suit.HEART)])
    assert not success
    
    # 非法牌型
    success, _ = game.play_cards("P1", [game.players["P1"].hand[0], game.players["P1"].hand[1]])
    # 如果这两张不是对子，应该失败
    if identify_pattern([game.players["P1"].hand[0], game.players["P1"].hand[1]]).type == PatternType.INVALID:
        assert not success
    
    # 压不过上家
    game.play_cards("P1", [game.players["P1"].hand[0]])  # 出一张小牌
    # P2尝试出更小的牌
    smaller_card = [c for c in game.players["P2"].hand if c.rank < game.players["P1"].hand[0].rank]
    if smaller_card:
        success, _ = game.play_cards("P2", [smaller_card[0]])
        assert not success
```

#### TEST-GS-007: 游戏胜负判定
```python
def test_game_win():
    """
    目标: 验证游戏胜负判定和积分结算
    
    场景: 模拟到某玩家出完所有牌
    
    预期:
        - 阶段变为ENDED
        - 积分正确结算
        - 记录胜负
    """
    game = setup_game_with_landlord()
    
    # 模拟出牌直到结束（使用作弊方式直接清空手牌）
    landlord = game.landlord_id
    farmer = [p for p in game.players if p != landlord][0]
    
    # 农民获胜
    game.players[farmer].hand = []
    game._end_game(farmer)
    
    assert game.phase == GamePhase.ENDED
    base = game.current_bid
    assert game.players[farmer].score == base
    assert game.players[landlord].score == -2 * base
```

#### TEST-GS-008: 获取合法出牌
```python
def test_get_valid_plays():
    """
    目标: 验证 get_valid_plays() 返回所有合法组合
    
    输入: 某玩家的手牌
    预期:
        - 返回列表不为空
        - 每个组合都是合法牌型
        - 如果是新一轮，不包含"不出"
        - 如果需要压牌，只返回能压过的组合
    """
    game = setup_game_with_landlord()
    
    # 新一轮（地主先出）
    valid = game.get_valid_plays(game.landlord_id)
    assert len(valid) > 0
    # 不应该包含空列表（新一轮必须出牌）
    assert [] not in valid
    
    # 出一张牌后
    game.play_cards(game.landlord_id, [game.players[game.landlord_id].hand[0]])
    next_player = game.get_current_player().player_id
    valid = game.get_valid_plays(next_player)
    # 应该包含空列表（不出）
    assert [] in valid
```

---

## 3. AI 系统测试 (test_ai.py)

### 3.1 简单AI测试

#### TEST-AI-SIM-001: 随机AI叫分
```python
def test_random_ai_bid():
    """
    目标: 验证RandomAI叫分在合法范围内
    
    输入: 不同游戏状态
    预期:
        - 返回值在 [0,1,2,3]
        - 如果叫分>0，必须大于当前最高分
    """
    ai = RandomAI("P1")
    game = setup_game_with_3_players()
    
    bid = ai.bid(game)
    assert bid in [0, 1, 2, 3]
    
    # 叫2分后，下一个AI只能叫3或不叫
    game.bid("P1", 2)
    bid = ai.bid(game)
    assert bid in [0, 3]
```

#### TEST-AI-SIM-002: 随机AI出牌
```python
def test_random_ai_play():
    """
    目标: 验证RandomAI出牌合法
    
    输入: 游戏状态
    预期:
        - 返回的牌都在手牌中
        - 牌型合法
        - 能压过上家（如果需要）
    """
    ai = RandomAI("P1")
    game = setup_game_with_landlord()
    
    cards = ai.play(game)
    if cards:  # 不是不出
        pattern = identify_pattern(cards)
        assert pattern.type != PatternType.INVALID
        assert game.players["P1"].has_cards(cards)
```

### 3.2 普通AI测试

#### TEST-AI-NOR-001: 规则AI叫分策略
```python
def test_rule_ai_bid():
    """
    目标: 验证RuleBasedAI叫分符合手牌强度
    
    场景:
        - 手牌极好（有王炸+炸弹）-> 应该叫高分
        - 手牌一般 -> 可能叫低分或不叫
    
    验证: 多次测试统计叫分分布
    """
    ai = RuleBasedAI("P1")
    
    # 模拟多次，检查叫分合理性
    bids = []
    for _ in range(100):
        game = setup_game_with_3_players()
        bids.append(ai.bid(game))
    
    # 应该有一定比例叫分（不是全部不叫）
    assert sum(1 for b in bids if b > 0) > 10
```

#### TEST-AI-NOR-002: 规则AI出牌策略
```python
def test_rule_ai_play_strategy():
    """
    目标: 验证RuleBasedAI出牌策略合理性
    
    检查:
        - 地主优先出小牌
        - 能跑完直接出
        - 农民配合队友
    """
    ai = RuleBasedAI("P1")
    game = setup_game_with_landlord()
    
    # 如果是地主，检查是否出最小牌型
    if game.landlord_id == "P1":
        cards = ai.play(game)
        if cards:
            # 应该不是最大的牌
            pass
```

---

## 4. 网络系统测试 (test_network.py)

### 4.1 客户端测试

#### TEST-NET-001: 连接服务器
```python
@pytest.mark.asyncio
async def test_client_connect():
    """
    目标: 验证客户端能连接服务器
    
    输入: 服务器地址 ws://localhost:8765
    预期: 连接成功，connected=True
    """
    client = NetworkClient("ws://localhost:8765")
    result = await client.connect()
    assert result
    assert client.connected
    await client.disconnect()
```

#### TEST-NET-002: 用户注册登录
```python
@pytest.mark.asyncio
async def test_register_login():
    """
    目标: 验证注册和登录流程
    
    场景:
        1. 注册新用户
        2. 用相同用户名注册 -> 失败（已存在）
        3. 登录 -> 成功，获取token
        4. 错误密码登录 -> 失败
    """
    client = NetworkClient()
    await client.connect()
    
    # 注册
    success, msg = await client.register("testuser", "password123")
    assert success
    
    # 重复注册
    success, msg = await client.register("testuser", "password123")
    assert not success
    
    # 登录
    success, msg, token = await client.login("testuser", "password123")
    assert success
    assert token is not None
    
    # 错误密码
    success, msg, token = await client.login("testuser", "wrongpass")
    assert not success
    
    await client.disconnect()
```

#### TEST-NET-003: 房间创建和加入
```python
@pytest.mark.asyncio
async def test_room_operations():
    """
    目标: 验证房间创建、加入、离开
    
    场景:
        1. 创建房间 -> 获取6位房间号
        2. 另一个客户端加入
        3. 离开房间
    """
    host = NetworkClient()
    guest = NetworkClient()
    await host.connect()
    await guest.connect()
    
    # 创建房间
    success, room_code = await host.create_room()
    assert success
    assert len(room_code) == 6
    assert room_code.isdigit()
    
    # 加入房间
    success, msg = await guest.join_room(room_code)
    assert success
    
    # 离开
    await host.leave_room()
    await guest.leave_room()
    
    await host.disconnect()
    await guest.disconnect()
```

### 4.2 服务器测试

#### TEST-NET-SRV-001: 状态校验
```python
@pytest.mark.asyncio
async def test_server_validate_action():
    """
    目标: 验证服务器防作弊校验
    
    场景:
        - 玩家出没有的牌 -> 拒绝
        - 玩家出非法牌型 -> 拒绝
        - 玩家压不过上家 -> 拒绝
    """
    server = GameServer()
    # 模拟创建房间和游戏状态
    # 测试各种非法操作被拦截
    pass
```

---

## 5. 集成测试 (test_game_flow.py)

### 5.1 完整单机游戏流程

#### TEST-INT-001: 单机完整对局
```python
def test_single_player_full_game():
    """
    目标: 验证单机模式完整游戏流程
    
    流程:
        1. 创建游戏，添加3名玩家（1人+2AI）
        2. 开始游戏
        3. 叫分阶段（AI自动）
        4. 出牌阶段（自动进行直到结束）
        5. 验证结算正确
    
    预期:
        - 游戏正常结束（非无限循环）
        - 有明确的胜负
        - 积分计算正确
    """
    game = GameState()
    game.add_player("Human")
    game.add_player("AI1")
    game.add_player("AI2")
    
    ai1 = RandomAI("AI1")
    ai2 = RuleBasedAI("AI2")
    ais = {"AI1": ai1, "AI2": ai2}
    
    game.start_game()
    
    # 叫分
    while game.phase == GamePhase.BIDDING:
        current = game.get_current_player()
        if current.player_id in ais:
            bid = ais[current.player_id].bid(game)
        else:
            bid = 1  # 人类玩家叫1分
        game.bid(current.player_id, bid)
    
    # 出牌（最多100轮防止死循环）
    rounds = 0
    while game.phase == GamePhase.PLAYING and rounds < 100:
        current = game.get_current_player()
        if current.player_id in ais:
            cards = ais[current.player_id].play(game)
        else:
            # 人类玩家出最小单张（模拟）
            cards = [current.hand[0]]
        
        if cards:
            game.play_cards(current.player_id, cards)
        else:
            game.pass_turn(current.player_id)
        rounds += 1
    
    assert game.phase == GamePhase.ENDED
    assert any(len(p.hand) == 0 for p in game.players.values())
```

---

## 6. 性能测试 (test_performance.py)

### 6.1 AI决策性能

#### TEST-PERF-001: AI决策时间
```python
def test_ai_decision_time():
    """
    目标: 验证AI决策时间在要求范围内
    
    输入: 不同难度的AI，各种游戏状态
    预期:
        - 简单AI < 50ms
        - 普通AI < 100ms
        - 困难AI < 500ms
    """
    import time
    
    game = setup_complex_game_state()
    
    # 测试简单AI
    ai = RandomAI("P1")
    start = time.time()
    ai.play(game)
    duration = (time.time() - start) * 1000
    assert duration < 50
    
    # 测试普通AI
    ai = RuleBasedAI("P1")
    start = time.time()
    ai.play(game)
    duration = (time.time() - start) * 1000
    assert duration < 100
```

### 6.2 牌型识别性能

#### TEST-PERF-002: 牌型识别速度
```python
def test_pattern_identify_speed():
    """
    目标: 验证牌型识别性能
    
    输入: 大量随机牌组合
    预期: 1000次识别 < 1秒
    """
    import time
    
    deck = create_deck()
    start = time.time()
    
    for _ in range(1000):
        sample = random.sample(deck, random.randint(1, 20))
        identify_pattern(sample)
    
    duration = time.time() - start
    assert duration < 1.0
```

---

## 7. UI 测试 (手动测试清单)

### 7.1 主菜单

| 测试ID | 测试项 | 操作步骤 | 预期结果 | 状态 |
|--------|--------|---------|---------|------|
| TEST-UI-MENU-001 | 显示标题 | 启动游戏 | 显示"斗地主"标题 | ⬜ |
| TEST-UI-MENU-002 | 按钮点击 | 点击"单机对战" | 进入游戏准备界面 | ⬜ |
| TEST-UI-MENU-003 | 按钮悬停 | 鼠标悬停在按钮上 | 按钮颜色变化 | ⬜ |
| TEST-UI-MENU-004 | 显示积分 | 查看底部 | 显示当前用户名和积分 | ⬜ |

### 7.2 游戏界面

| 测试ID | 测试项 | 操作步骤 | 预期结果 | 状态 |
|--------|--------|---------|---------|------|
| TEST-UI-GAME-001 | 手牌显示 | 进入游戏 | 底部显示17/20张手牌 | ⬜ |
| TEST-UI-GAME-002 | 点击选牌 | 点击一张手牌 | 牌向上抬起（选中） | ⬜ |
| TEST-UI-GAME-003 | 取消选牌 | 再次点击已选中牌 | 牌回到原位 | ⬜ |
| TEST-UI-GAME-004 | 多选组合 | 点击多张牌 | 多张牌同时抬起 | ⬜ |
| TEST-UI-GAME-005 | 出牌按钮 | 选中合法牌型后点击"出牌" | 牌飞移到出牌区 | ⬜ |
| TEST-UI-GAME-006 | 不出按钮 | 点击"不出" | 轮到下一家 | ⬜ |
| TEST-UI-GAME-007 | 记牌器显示 | 查看顶部 | 显示各点数剩余数量 | ⬜ |
| TEST-UI-GAME-008 | 对手手牌 | 查看上方/下方 | 显示背面牌和剩余张数 | ⬜ |
| TEST-UI-GAME-009 | 当前玩家指示 | 出牌时 | 当前玩家位置高亮 | ⬜ |
| TEST-UI-GAME-010 | 叫分界面 | 轮到叫分时 | 弹出1/2/3分/不叫按钮 | ⬜ |

### 7.3 聊天系统

| 测试ID | 测试项 | 操作步骤 | 预期结果 | 状态 |
|--------|--------|---------|---------|------|
| TEST-UI-CHAT-001 | 打开聊天 | 点击"聊天"按钮 | 弹出聊天窗口 | ⬜ |
| TEST-UI-CHAT-002 | 发送消息 | 输入文字点击发送 | 消息显示在列表中 | ⬜ |
| TEST-UI-CHAT-003 | 快捷消息 | 点击快捷消息按钮 | 发送对应消息 | ⬜ |
| TEST-UI-CHAT-004 | 接收消息 | 其他玩家发送 | 消息实时显示 | ⬜ |

---

## 8. 音效测试 (手动测试清单)

| 测试ID | 测试项 | 操作步骤 | 预期结果 | 状态 |
|--------|--------|---------|---------|------|
| TEST-AUD-001 | 出牌音效 | 出单张牌 | 播放普通出牌音 | ⬜ |
| TEST-AUD-002 | 炸弹音效 | 出炸弹 | 播放爆炸音效 | ⬜ |
| TEST-AUD-003 | 王炸音效 | 出王炸 | 播放特殊震撼音效 | ⬜ |
| TEST-AUD-004 | 语音播报 | 轮到玩家出牌 | 播放"轮到你了" | ⬜ |
| TEST-AUD-005 | 背景音乐 | 进入主菜单 | 播放背景音乐 | ⬜ |
| TEST-AUD-006 | 音量调节 | 调整音量滑块 | 音量实时变化 | ⬜ |
| TEST-AUD-007 | 静音开关 | 点击静音按钮 | 所有声音关闭 | ⬜ |

---

## 9. 回归测试清单

每次代码变更后执行：

```bash
# 运行所有单元测试
pytest tests/unit/ -v --cov=core --cov=ai

# 运行集成测试
pytest tests/integration/ -v

# 运行性能测试
pytest tests/performance/ -v

# 生成覆盖率报告
pytest --cov-report=html --cov=.
```

---

## 10. 测试数据准备

### 10.1 辅助函数

```python
# conftest.py

@pytest.fixture
def setup_game_with_3_players():
    """创建3人游戏，已start_game"""
    game = GameState()
    game.add_player("P1")
    game.add_player("P2")
    game.add_player("P3")
    game.start_game()
    return game

@pytest.fixture
def setup_game_with_landlord():
    """创建已完成叫分的游戏"""
    game = GameState()
    game.add_player("P1")
    game.add_player("P2")
    game.add_player("P3")
    game.start_game()
    # 强制P1叫3分成为地主
    game.bid("P1", 3)
    game.bid("P2", 0)
    game.bid("P3", 0)
    return game
```

---

*文档版本：v1.0*
*创建日期：2026-05-14*
*基于：spec.md v1.0, requirement.md v1.0, api.md v1.0*
'''
