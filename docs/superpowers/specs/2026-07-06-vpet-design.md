# VPet 虚拟AI宠物 — 设计规格书

> **状态**: 草案
> **日期**: 2026-07-06
> **相关文档**: `doc/规划文档.md`（开发路线图）

---

## 1. 项目概述

### 1.1 产品定义

一款**真实时间驱动的桌面宠物养成游戏**，采用**策略养成 + AI 剧情驱动**的混合玩法。宠物按照现实时间生活，你需要每天上线照顾它。AI（大语言模型）作为"游戏导演"负责对话生成、随机事件叙事和剧情推进，传统代码负责基础数值计算和游戏规则。

### 1.2 核心玩法循环

```
上线 → 查看宠物状态 → 互动（喂食/摸头/聊天/玩耍）→
处理事件（做选择）→ 宠物做出反应 → 下线 →
时间流逝 → 数值衰减 → 下次上线结算 → (循环)
```

### 1.3 关键设计决策

| 维度 | 决定 | 说明 |
|------|------|------|
| 产品形态 | 桌面养成游戏 | 策略 + AI 剧情混合，真实时间驱动 |
| 架构模式 | 核心引擎 + 可换 UI | 游戏逻辑与表现层分离 |
| 初始平台 | Windows 桌面（Tkinter） | 后续可扩展到 Flutter/Web |
| AI 参与度 | 中度（B 级） | AI 负责对话+事件+剧情，传统代码管数值 |
| 时间机制 | 真实时间 | 宠物按现实时间生活，离线时结算 |
| 数据存储 | SQLite + ChromaDB | 结构化数据 + 语义记忆 |

---

## 2. 架构设计

### 2.1 整体分层

```
┌──────────────────────────────────────────────────────────┐
│                     桌面 UI 层                             │
│   main_window.py    pet_widget.py    dialog_panel.py     │
│   (主窗口)          (宠物展示)       (对话/事件面板)      │
├──────────────────────────────────────────────────────────┤
│                     通信接口层                             │
│              game_api.py  (GameAPI 类)                    │
│   UI 只通过此接口与核心引擎交互，不直接访问内部模块          │
├──────────────────────────────────────────────────────────┤
│                     🧠 核心引擎层                           │
│                                                           │
│  ┌───────────┐  ┌──────────┐  ┌────────────┐            │
│  │ GameManager│  │TimeEngine│  │EventManager│            │
│  │ (总调度)   │  │(真实时钟)│  │(事件/剧情) │            │
│  └─────┬─────┘  └────┬─────┘  └─────┬──────┘            │
│        │              │              │                    │
│  ┌─────┴─────┐  ┌────┴─────────┐   │                    │
│  │ PetState  │  │  StatEngine  │   │                    │
│  │ (宠物属性)│  │  (数值计算)   │   │                    │
│  └───────────┘  └──────────────┘   │                    │
│        │                            │                    │
│  ┌─────┴────────────────────────────┴──────┐             │
│  │            AIDirector                    │             │
│  │  (AI 叙事导演)                           │             │
│  └──────────────┬──────────────────────────┘             │
│                 │                                          │
│  ┌──────────────┴──────────┐                              │
│  │      MemorySystem       │                              │
│  └─────────────────────────┘                              │
├──────────────────────────────────────────────────────────┤
│                     数据层                                 │
│   game.db (SQLite)    chroma/ (向量库)    config.yaml     │
└──────────────────────────────────────────────────────────┘
```

### 2.2 模块职责

| 模块 | 职责 | 一句话 |
|------|------|--------|
| **GameManager** | 游戏总入口，协调所有模块 | 接收 UI 请求，协调各模块，返回结果 |
| **PetState** | 宠物身份与属性 | 名字、物种、数值、成长阶段、形态 |
| **TimeEngine** | 真实时钟 | 记录上次更新时刻，计算流逝时长，触发时间事件 |
| **StatEngine** | 数值计算 | 属性衰减/增长公式、进化条件判断、数值合法性校验 |
| **EventManager** | 事件调度 | 管理随机事件队列、触发条件检查、事件冷却 |
| **AIDirector** | AI 叙事 | 对话生成、事件叙事、剧情推动、情感分析 |
| **MemorySystem** | 记忆库 | 结构化记忆存储、语义检索 |
| **GameAPI** | 通信接口 | UI 与引擎之间的翻译层 |

### 2.3 数据流向示例

```
用户点击 "喂食"
  → UI 调用 game_api.feed("猫粮")
    → GameManager.feed("猫粮")
      → StatEngine.calculate_feed("猫粮") → {饱腹度 +30}
      → PetState.update_stats(...)
      → AIDirector.generate_reaction("feed") → "喵~谢谢主人！"
      → EventManager.log("feed", ...)
      → MemorySystem.add(记忆摘要)
    → 返回 {新状态, 回复文本, 表情}
  → UI 更新数值条、宠物表情、显示回复
```

---

## 3. 数据模型

### 3.1 宠物状态（PetState）

```python
{
    # === 基础身份 ===
    "name": "小橘",
    "species": "橘猫",
    "gender": "male",
    "birth_date": "2026-07-06",
    "age_days": 0,

    # === 成长体系 ===
    "stage": "幼年期",                    # 幼年期 | 少年期 | 成年期
    "evolution_branch": None,             # 进化方向（成年时确定）

    # === 核心数值 (0~100) ===
    "stats": {
        "hunger": 80,                     # 饱腹度
        "happiness": 60,                  # 愉悦度
        "energy": 90,                     # 精力值
        "health": 100,                    # 健康值
    },

    # === 养成数值 (0~100，缓慢增长) ===
    "growth": {
        "intimacy": 10,                   # 亲密度 - 核心指标
        "intelligence": 5,                # 智力
        "agility": 5,                     # 敏捷
        "charm": 5,                       # 魅力
    },

    # === 性格参数 (固定) ===
    "personality": {
        "openness": 7,
        "conscientiousness": 4,
        "extraversion": 8,
        "agreeableness": 6,
        "neuroticism": 5,
    },
}
```

### 3.2 成长阶段与进化

```
幼年期 (day 0~3)        少年期 (day 3~14)        成年期 (day 14+)
┌──────────┐         ┌──────────────┐       ┌──────────────────┐
│ 基础互动  │  ──→   │ 性格开始分化  │  ──→  │  根据养成属性分支  │
│ 喂食/摸头 │        │ 解锁小游戏   │       │                  │
│ 简单对话  │        │ 随机事件触发  │       │ 吃货型(高饱腹)    │
│ 属性单调  │        │ 数值影响变大  │       │ 冒险型(高智敏)    │
└──────────┘        └──────────────┘       │ 社交型(高亲密魅力) │
                                            └──────────────────┘
```

**进化判定规则**（StatEngine 负责）：
- 到达成年期时，取四个养成属性中最高的一项
- 最高值为 `intimacy` 或 `charm` → 社交型
- 最高值为 `intelligence` 或 `agility` → 冒险型
- 若两项并列最高，由 AI 根据互动日志生成一段专属进化叙事
- 若从互动日志统计出"喂食次数"远超过其他互动类型（>50%），且养成属性中最高的 < 40 → 吃货型
- 各项养成属性均 < 30 → 均衡型

### 3.3 数据库表（SQLite）

```sql
-- 宠物主表（单宠物场景）
CREATE TABLE pet (
    id TEXT PRIMARY KEY,
    state_json TEXT NOT NULL,      -- 完整 PetState JSON
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    last_login TEXT
);

-- 互动日志
CREATE TABLE interaction_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    type TEXT NOT NULL,            -- feed/pet/chat/play/event
    content TEXT,
    stat_changes TEXT              -- JSON: {"hunger": 30}
);

-- 事件表
CREATE TABLE events (
    id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    choices_json TEXT,
    status TEXT DEFAULT 'pending', -- pending/triggered/completed/expired
    result TEXT                    -- 用户选择了什么
);

-- 记忆表
CREATE TABLE memories (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    category TEXT,
    importance INTEGER DEFAULT 1,
    timestamp TEXT NOT NULL,
    embedding_id TEXT              -- 关联 ChromaDB 中的向量 ID
);
```

---

## 4. AI 系统设计

### 4.1 四种工作模式

| 模式 | 触发时机 | 输入 | 输出 | 优先级 |
|------|----------|------|------|:---:|
| **对话模式** | 用户主动聊天 | 用户消息+记忆+状态+对话历史(最近10轮) | 回复文本+表情标签+情感变化 | 实时 |
| **事件生成** | 后台定时(每4~24h) | 宠物状态+时间+历史事件+性格 | 事件标题+描述+选项列表 | 后台 |
| **剧情推进** | 里程碑/进化时 | 剧情上下文+全部记忆 | 叙事段落+选项 | 后台 |
| **记忆提取** | 对话结束后 | 对话记录 | 一句话摘要或"无" | 后台 |

### 4.2 LLM 调用策略

| 场景 | 推荐模型 | 超时 | 重试 | 降级方案 |
|------|----------|:---:|:---:|----------|
| 对话 | deepseek-chat | 3s | 3次 | 预设模板回复池（20~30条） |
| 事件生成 | deepseek-chat | 5s | 2次 | 预设事件模板池（10条） |
| 剧情推进 | gpt-4o-mini | 10s | 2次 | 预设剧情模板 |
| 记忆提取 | deepseek-chat | 3s | 2次 | 跳过本次记忆 |

### 4.3 对话 Prompt 结构

```
[SYSTEM]
你是 {name}，一只{species}。性格：{personality描述}。
背景故事：{backstory}
说话风格：{style}

[当前状态]
{statEngine生成的状态描述}
现在是{时间段}。

{memorySystem.search(用户输入) 返回的相关记忆}

[对话历史 - 最近10轮]

[用户消息]
{user_input}
```

### 4.4 事件 Prompt 结构

```
[SYSTEM]
为一只叫{name}的虚拟宠物生成一个日常生活随机事件。

宠物当前状态：{stats}
最近发生过的事件：{recent_events}
宠物的性格特点：{personality}

要求：
- 事件要符合宠物的性格和当前状态
- 给出2~3个选择项，每个选项有不同后果
- 选择后果影响不同的养成属性
- 用温馨可爱的语气
- 200字以内

输出JSON格式：
{"title": "...", "narrative": "...", "choices": [{"text": "...", "effects": {"agility": 2, "happiness": 10}}]}
```

### 4.5 降级常量

降级用的预设回复模板按场景分类（各5~8条）：打招呼、被摸反应、被喂反应、无聊、困了、饿了、开心、难过。

---

## 5. 时间与数值系统

### 5.1 时间流速

| 触发频率 | 行为 | 计算方式 |
|----------|------|----------|
| 每 15 分钟 | 被动数值衰减 | `hunger -= 1`, `energy += 1` |
| 每 2~6 小时 | 宠物自主行为 | 随机：睡觉/踱步/看窗外/玩玩具 |
| 每 8~24 小时 | AI 随机事件窗口 | EventManager 检查是否可触发 |
| 每天 0 点 | 成长日结算 | `age_days += 1`，检查阶段变化 |
| 用户上线 | 离线结算 | 计算离线时长 → 批量更新数值 → 触发离线事件 |

### 5.2 数值公式

**衰减公式**：
```
饱腹度变化 = -1 × ceil(离线分钟数 / 15)
精力值变化 = +1 × ceil(离线分钟数 / 15)  (上限100)
健康值变化 = if 饱腹度 < 10: -2 × ceil(离线分钟数 / 60) else: 不变
```

**互动公式**：

| 互动 | 饱腹 | 愉悦 | 精力 | 亲密 | 说明 |
|------|:---:|:---:|:---:|:---:|------|
| 喂食（猫粮） | +30 | +5 | - | +3 | 基础食物 |
| 喂食（零食） | +10 | +15 | - | +5 | 开心但不饱 |
| 摸头 | - | +10 | - | +5 | |
| 玩耍 | - | +15 | -15 | +8 | 消耗精力 |
| 聊天 | - | +5 | - | +5 | |

### 5.3 数值边界

- 所有核心数值和养成数值范围：**0 ~ 100**
- 饱腹度 < 20 → 宠物开始抱怨饿，表情切换
- 饱腹度 = 0 → 健康度开始下降
- 健康度 < 20 → 触发"生病"事件
- 亲密度每达到 30/60/90 → 触发里程碑剧情

---

## 6. UI 设计

### 6.1 主窗口布局

```
┌─────────────────────────────────────────┐
│  🐱 小橘 · 少年期 · 第 5 天            │  ← 顶栏
├────────────────────┬────────────────────┤
│    宠物展示区       │   💬 对话/事件面板  │
│    🐱             │  "主人今天回来    │
│    /o o\          │   好晚喵~"       │
│    \___/          │                    │
├────────────────────┴────────────────────┤
│ 📊 饱腹 ████████░░  │ 😊 愉悦 ██████░░  │  ← 数值条
│ ⚡ 精力 █████████░  │ 💚 健康 ██████░░  │
├─────────────────────────────────────────┤
│ [🍖喂食] [✋摸头] [🎾玩耍] [💬聊天] [📋事件] │  ← 互动按钮
└─────────────────────────────────────────┘
```

### 6.2 三种界面状态

| 状态 | 触发条件 | 表现 |
|------|----------|------|
| **常规模式** | 默认状态 | 宠物做日常动作，数值条可见 |
| **对话模式** | 点击聊天或宠物主动搭话 | 右侧面板展开对话，宠物表情配合文字 |
| **事件模式** | 有待处理事件 | 宠物头顶 "!" 气泡，弹出事件面板+选项 |

### 6.3 技术选型

| 组件 | 技术 | 说明 |
|------|------|------|
| 主窗口框架 | `tkinter` + `ttk` / `sv_ttk` | Python 自带，加美化主题 |
| 宠物展示 | `tkinter.Canvas` + `PIL.Image` | 图片缩放、切换 |
| 系统托盘 | `pystray` | 最小化到任务栏 |
| 桌面通知 | `plyer` | 跨平台通知 |

---

## 7. 错误处理与边缘场景

### 7.1 场景处理矩阵

| 场景 | 处理方式 |
|------|----------|
| **长时间离线** | TimeEngine 结算离线时长，批量更新；饱腹归零触发健康下降和生病事件 |
| **AI 调用失败** | 3次重试 → 降级到预设模板 → 系统通知用户 |
| **程序异常退出** | 每次状态变更立即写入 SQLite；重启后从数据库恢复 |
| **宠物濒危**（饱腹+健康归零太久） | 不"死亡"，改为"离家出走"剧情 → 找回后属性重置 |
| **系统时钟篡改** | `now < last_update` → 拒绝结算，提示时钟异常 |
| **首次启动** | 初始化新宠物 → 触发"初次相遇"剧情（AI 生成） |
| **快速重复操作** | UI 按钮防抖（500ms）+ 后端状态检查（饱腹已满时拒绝喂食） |

### 7.2 数据持久化

- 所有状态变更 **立即同步写入** SQLite（单条 INSERT，性能无影响）
- 同时更新内存中的 PetState 对象（保证读取实时）
- 不使用定时存档，避免异常退出时丢数据
- 向量记忆异步写入 ChromaDB

---

## 8. 配置文件（config.yaml）

```yaml
pet:
  name: "小橘"
  species: "橘猫"

stats:
  decay_interval_minutes: 15
  hunger_decay_rate: 1
  energy_regen_rate: 1
  critical_threshold: 20

events:
  min_interval_hours: 4
  max_pending_events: 3

ai:
  provider: "deepseek"
  model: "deepseek-chat"
  chat_timeout_seconds: 3
  event_timeout_seconds: 5
  story_model: "gpt-4o-mini"

ui:
  window_width: 640
  window_height: 520
  always_on_top: false
  refresh_interval_ms: 500
```

---

## 9. 项目文件结构

```
Vpet/
├── .env                        # API Key
├── .gitignore
├── main.py                     # 启动入口
├── config.yaml                 # 游戏配置
├── requirements.txt
├── game/                       # 核心引擎
│   ├── __init__.py
│   ├── game_api.py             # GameAPI 接口层
│   ├── game_manager.py         # GameManager 总调度
│   ├── pet_state.py            # PetState 宠物属性
│   ├── time_engine.py          # TimeEngine 真实时钟
│   ├── stat_engine.py          # StatEngine 数值计算
│   ├── event_manager.py        # EventManager 事件调度
│   ├── ai_director.py          # AIDirector AI导演
│   └── memory_system.py        # MemorySystem 记忆库
├── ui/                         # 桌面 UI
│   ├── __init__.py
│   ├── main_window.py          # 主窗口
│   ├── pet_widget.py           # 宠物展示组件
│   ├── dialog_panel.py         # 对话/事件面板
│   ├── stat_bars.py            # 状态条组件
│   └── assets/                 # 静态资源
│       └── expressions/        # 表情图片
├── storage/                    # 数据持久化
│   ├── __init__.py
│   └── database.py             # SQLite 操作封装
├── data/                       # 运行时数据（Git忽略）
│   ├── game.db
│   └── chroma/
├── doc/
│   └── 规划文档.md
├── docs/superpowers/specs/
│   └── 2026-07-06-vpet-design.md   # 本文件
└── README.md
```

---

*最后更新: 2026-07-06*
