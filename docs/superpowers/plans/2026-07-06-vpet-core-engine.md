# VPet 核心引擎 + CLI 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建 VPet 的核心游戏引擎（宠物状态、时间系统、数值计算、事件管理）和一个命令行交互界面，可以完整地喂养、摸头、聊天、处理事件，所有数据持久化到 SQLite。

**Architecture:** 核心引擎层（game/）负责所有游戏逻辑，通过 GameAPI 暴露干净接口。CLI（main.py）只调用 GameAPI。数据层（storage/）封装 SQLite 操作。引擎各模块职责单一：PetState 管数据，StatEngine 管计算，TimeEngine 管时间，EventManager 管事件队列，GameManager 协调全部。

**Tech Stack:** Python 3.13+, SQLite (sqlite3 标准库), PyYAML, python-dotenv, openai (用于 AI 对话)

**不包含:** UI 层（Tkinter）、ChromaDB 向量记忆、语音功能 —— 这些在后续计划中实现。

**Spec:** `docs/superpowers/specs/2026-07-06-vpet-design.md`

---

## 文件结构（本计划创建/修改的文件）

```
Vpet/
├── .env                          # API Key [修改]
├── .gitignore                    # [创建/修改]
├── main.py                       # CLI 入口 [重写]
├── config.yaml                   # 游戏配置 [创建]
├── requirements.txt              # [创建]
├── config.py                     # 配置加载器 [创建]
├── game/                         # 核心引擎
│   ├── __init__.py               # [创建]
│   ├── pet_state.py              # PetState [创建]
│   ├── time_engine.py            # TimeEngine [创建]
│   ├── stat_engine.py            # StatEngine [创建]
│   ├── event_manager.py          # EventManager [创建]
│   ├── ai_director.py            # AIDirector [创建]
│   ├── game_manager.py           # GameManager [创建]
│   └── game_api.py               # GameAPI [创建]
├── storage/                      # 数据持久化
│   ├── __init__.py               # [创建]
│   └── database.py               # SQLite 操作 [创建]
├── data/                         # [运行时数据，Git忽略]
└── tests/                        # 测试
    ├── __init__.py               # [创建]
    ├── test_pet_state.py         # [创建]
    ├── test_stat_engine.py       # [创建]
    ├── test_time_engine.py       # [创建]
    └── test_event_manager.py     # [创建]
```

---

### Task 1: 项目基础设施

**Files:**
- Create: `requirements.txt`
- Create: `config.yaml`
- Create: `config.py`
- Modify: `.gitignore`
- Modify: `pyproject.toml` (添加依赖说明)

- [ ] **Step 1: 创建 requirements.txt**

```bash
cat > C:\Users\yaofe\PycharmProjects\Vpet\requirements.txt << 'EOF'
openai>=1.0.0
python-dotenv>=1.0.0
pyyaml>=6.0
EOF
```

- [ ] **Step 2: 安装依赖**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
.venv\Scripts\activate
pip install -r requirements.txt
```

- [ ] **Step 3: 创建 config.yaml**

File: `C:\Users\yaofe\PycharmProjects\Vpet\config.yaml`

```yaml
pet:
  name: "小橘"
  species: "橘猫"
  gender: "male"
  backstory: "一只被主人在雨天的巷子里捡到的橘猫。因为那段流浪的经历，它特别害怕打雷，但也因此格外珍惜现在的生活。"
  personality:
    openness: 7
    conscientiousness: 4
    extraversion: 8
    agreeableness: 6
    neuroticism: 5
  speaking_style:
    quirks: ["喵~", "哼!", "诶嘿~"]
    sentence_length: "short"
    self_address: "本喵"
    user_address: "主人"

growth:
  baby_days: 3
  teen_days: 14

stats:
  decay_interval_minutes: 15
  hunger_decay_rate: 1
  energy_regen_rate: 1
  critical_threshold: 20
  starvation_health_loss: 2
  starvation_interval_minutes: 60
  max_value: 100
  min_value: 0
  defaults:
    hunger: 80
    happiness: 60
    energy: 90
    health: 100
    intimacy: 10
    intelligence: 5
    agility: 5
    charm: 5

interactions:
  feed_kibble:
    hunger: 30
    happiness: 5
    intimacy: 3
  feed_snack:
    hunger: 10
    happiness: 15
    intimacy: 5
  pet:
    happiness: 10
    intimacy: 5
  play:
    happiness: 15
    energy: -15
    intimacy: 8
  chat:
    happiness: 5
    intimacy: 5

events:
  min_interval_hours: 4
  max_pending_events: 3

ai:
  provider: "deepseek"
  model: "deepseek-chat"
  base_url: "https://api.deepseek.com"
  chat_timeout_seconds: 3
  event_timeout_seconds: 5

storage:
  db_path: "data/game.db"
```

- [ ] **Step 4: 创建 config.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\config.py`

```python
"""配置加载器。

从 config.yaml 读取所有游戏配置，提供类型安全的访问。
"""

import os
import yaml
from pathlib import Path


def _load_config() -> dict:
    config_path = Path(__file__).parent / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


_config = _load_config()


def get_pet_config() -> dict:
    """获取宠物基础设定。"""
    return _config["pet"]


def get_growth_config() -> dict:
    """获取成长阶段配置。"""
    return _config["growth"]


def get_stats_config() -> dict:
    """获取数值系统配置。"""
    return _config["stats"]


def get_interactions_config() -> dict:
    """获取互动效果配置。"""
    return _config["interactions"]


def get_events_config() -> dict:
    """获取事件系统配置。"""
    return _config["events"]


def get_ai_config() -> dict:
    """获取 AI 配置。"""
    return _config["ai"]


def get_storage_config() -> dict:
    """获取存储配置。"""
    return _config["storage"]
```

- [ ] **Step 5: 更新 .gitignore**

File: `C:\Users\yaofe\PycharmProjects\Vpet\.gitignore`

```
.env
.venv/
__pycache__/
*.pyc
data/
.vscode/
.idea/
```

- [ ] **Step 6: 验证配置能正常加载**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "import config; print(config.get_pet_config()['name'])"
```

Expected output: `小橘`

- [ ] **Step 7: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add requirements.txt config.yaml config.py .gitignore
git commit -m "feat: add project config system and dependencies

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 2: PetState — 宠物状态数据类

**Files:**
- Create: `game/__init__.py`
- Create: `game/pet_state.py`
- Create: `tests/__init__.py`
- Create: `tests/test_pet_state.py`

- [ ] **Step 1: 创建 game/__init__.py 和 tests/__init__.py**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
mkdir -p game tests
```

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\__init__.py`
```python
"""VPet 核心游戏引擎。"""
```

File: `C:\Users\yaofe\PycharmProjects\Vpet\tests\__init__.py`
```python
"""VPet 测试套件。"""
```

- [ ] **Step 2: 写测试 test_pet_state.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\tests\test_pet_state.py`

```python
"""PetState 测试。"""
import json
from game.pet_state import PetState, GrowthStage


class TestPetStateCreation:
    """测试创建宠物状态。"""

    def test_create_with_defaults(self):
        pet = PetState(name="小橘", species="橘猫")
        assert pet.name == "小橘"
        assert pet.species == "橘猫"
        assert pet.stage == GrowthStage.BABY
        assert pet.age_days == 0
        assert pet.stats["hunger"] == 80
        assert pet.stats["happiness"] == 60

    def test_create_with_custom_stats(self):
        pet = PetState(
            name="小黑",
            species="狗",
            stats={"hunger": 50, "happiness": 30, "energy": 40, "health": 90},
        )
        assert pet.stats["hunger"] == 50
        assert pet.stats["happiness"] == 30

    def test_create_defaults_fill_missing(self):
        pet = PetState(name="小白", species="兔子", stats={"hunger": 10})
        # happiness 和 energy 应该用默认值填充
        assert pet.stats["happiness"] == 60
        assert pet.stats["energy"] == 90


class TestPetStateUpdate:
    """测试更新状态。"""

    def test_update_single_stat(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": 30})
        assert pet.stats["hunger"] == 100  # 80 + 30 = 110 -> clamp to 100

    def test_update_multiple_stats(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": -50, "happiness": -70})
        assert pet.stats["hunger"] == 30  # 80 - 50
        assert pet.stats["happiness"] == 0  # 60 - 70 -> clamp to 0

    def test_update_growth_stat(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_growth("intimacy", 5)
        assert pet.growth["intimacy"] == 15

    def test_update_does_not_exceed_bounds(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": 999})
        assert pet.stats["hunger"] == 100


class TestGrowthStage:
    """测试成长阶段。"""

    def test_baby_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 2
        pet.update_stage()  # 2 < 3 (BABY_DAYS)
        assert pet.stage == GrowthStage.BABY

    def test_teen_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 5
        pet.update_stage()  # 5 >= 3 and < 14
        assert pet.stage == GrowthStage.TEEN

    def test_adult_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 20
        pet.update_stage()  # 20 >= 14
        assert pet.stage == GrowthStage.ADULT

    def test_stage_transition_triggers(self):
        """测试阶段变化事件标记。"""
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 3
        changed = pet.update_stage()
        assert changed is True
        assert pet.stage == GrowthStage.TEEN

    def test_stage_no_change_for_same_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 5
        pet.update_stage()  # 变成少年期
        pet.age_days = 6
        changed = pet.update_stage()  # 还在少年期
        assert changed is False


class TestPetStateSerialization:
    """测试序列化/反序列化。"""

    def test_to_dict_contains_all_fields(self):
        pet = PetState(name="小橘", species="橘猫")
        d = pet.to_dict()
        assert d["name"] == "小橘"
        assert "stats" in d
        assert "growth" in d
        assert "personality" in d

    def test_from_dict_restores_state(self):
        original = PetState(name="小橘", species="橘猫")
        original.age_days = 10
        original.update_stats({"hunger": -20})
        d = original.to_dict()
        restored = PetState.from_dict(d)
        assert restored.name == original.name
        assert restored.age_days == original.age_days
        assert restored.stats == original.stats

    def test_json_roundtrip(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_growth("intimacy", 10)
        d = pet.to_dict()
        json_str = json.dumps(d)
        restored_d = json.loads(json_str)
        restored = PetState.from_dict(restored_d)
        assert restored.growth["intimacy"] == 20
```

- [ ] **Step 3: 运行测试确认失败**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_pet_state.py -v
```

Expected: 全部 FAIL（类尚未实现）

- [ ] **Step 4: 实现 game/pet_state.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\pet_state.py`

```python
"""宠物状态数据类。

PetState 是游戏中宠物的"数字身份证"，包含基础身份、核心数值、养成数值和性格参数。
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import date

import config


class GrowthStage(Enum):
    BABY = "幼年期"
    TEEN = "少年期"
    ADULT = "成年期"


# 从配置读取默认值
_stats_cfg = config.get_stats_config()
_growth_cfg = config.get_growth_config()

DEFAULT_STATS = _stats_cfg["defaults"]
BABY_DAYS = _growth_cfg["baby_days"]
TEEN_DAYS = _growth_cfg["teen_days"]
MAX_VALUE = _stats_cfg["max_value"]
MIN_VALUE = _stats_cfg["min_value"]


@dataclass
class PetState:
    """宠物的完整状态数据。"""

    name: str
    species: str
    gender: str = "male"
    birth_date: str = field(default_factory=lambda: date.today().isoformat())
    age_days: int = 0
    stage: GrowthStage = GrowthStage.BABY
    evolution_branch: str | None = None

    # 核心数值 (0~100)
    stats: dict[str, int] = field(default_factory=dict)

    # 养成数值 (0~100, 缓慢增长)
    growth: dict[str, int] = field(default_factory=dict)

    # 性格参数 (0~10, 很少变化)
    personality: dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        """初始化后填充默认值。"""
        # 核心数值默认值
        for key in ["hunger", "happiness", "energy", "health"]:
            if key not in self.stats:
                self.stats[key] = DEFAULT_STATS[key]

        # 养成数值默认值
        for key in ["intimacy", "intelligence", "agility", "charm"]:
            if key not in self.growth:
                self.growth[key] = DEFAULT_STATS[key]

        # 性格参数默认值
        pet_cfg = config.get_pet_config()
        if not self.personality:
            self.personality = dict(pet_cfg["personality"])

    def update_stats(self, changes: dict[str, int]) -> None:
        """更新核心数值，自动 clamp 到 [MIN_VALUE, MAX_VALUE]。"""
        for key, delta in changes.items():
            if key in self.stats:
                new_val = self.stats[key] + delta
                self.stats[key] = max(MIN_VALUE, min(MAX_VALUE, new_val))

    def update_growth(self, key: str, delta: int) -> None:
        """更新养成数值，自动 clamp。"""
        if key in self.growth:
            new_val = self.growth[key] + delta
            self.growth[key] = max(MIN_VALUE, min(MAX_VALUE, new_val))

    def update_stage(self) -> bool:
        """根据 age_days 更新成长阶段。返回 True 表示阶段发生了变化。"""
        old_stage = self.stage
        if self.age_days < BABY_DAYS:
            self.stage = GrowthStage.BABY
        elif self.age_days < TEEN_DAYS:
            self.stage = GrowthStage.TEEN
        else:
            self.stage = GrowthStage.ADULT
        return old_stage != self.stage

    def get_status_text(self) -> str:
        """生成情感状态的文字描述，用于注入提示词。"""
        lines = ["【当前状态】"]
        if self.stats["energy"] < 30:
            lines.append("- 现在有点累了，想睡觉")
        if self.stats["hunger"] < 30:
            lines.append("- 肚子饿了，想吃东西")
        if self.stats["happiness"] > 80:
            lines.append("- 心情特别好！")
        elif self.stats["happiness"] < 30:
            lines.append("- 心情不太好")
        if self.stats["health"] < 30:
            lines.append("- 身体不太舒服")
        if self.growth["intimacy"] > 80:
            lines.append("- 和你非常亲密")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        """序列化为字典（用于 JSON 存储）。"""
        return {
            "name": self.name,
            "species": self.species,
            "gender": self.gender,
            "birth_date": self.birth_date,
            "age_days": self.age_days,
            "stage": self.stage.value,
            "evolution_branch": self.evolution_branch,
            "stats": dict(self.stats),
            "growth": dict(self.growth),
            "personality": dict(self.personality),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PetState":
        """从字典反序列化。"""
        stage_str = data.pop("stage", "幼年期")
        # 映射阶段字符串到枚举
        stage_map = {s.value: s for s in GrowthStage}
        stage = stage_map.get(stage_str, GrowthStage.BABY)
        return cls(stage=stage, **data)
```

- [ ] **Step 5: 运行测试确认通过**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_pet_state.py -v
```

Expected: 全部 PASS

- [ ] **Step 6: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/__init__.py game/pet_state.py tests/__init__.py tests/test_pet_state.py
git commit -m "feat: add PetState data class with serialization and growth stages

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 3: TimeEngine — 真实时钟引擎

**Files:**
- Create: `game/time_engine.py`
- Create: `tests/test_time_engine.py`

- [ ] **Step 1: 写测试 test_time_engine.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\tests\test_time_engine.py`

```python
"""TimeEngine 测试。"""
import time
from datetime import datetime, timedelta
from game.time_engine import TimeEngine


class TestTimeEngineBasics:
    """测试基本时间功能。"""

    def test_first_startup_returns_true(self):
        """首次启动（无记录的上次更新时间）返回 True。"""
        engine = TimeEngine()
        assert engine.is_first_launch() is True

    def test_not_first_launch_after_tick(self):
        """tick 之后不再是首次启动。"""
        engine = TimeEngine()
        engine.tick()  # 记录当前时间
        assert engine.is_first_launch() is False

    def test_elapsed_seconds_after_wait(self):
        """测试经过时间计算。"""
        engine = TimeEngine()
        # 模拟上次更新在 60 秒前
        past = datetime.now() - timedelta(seconds=60)
        engine._last_update = past.isoformat()
        elapsed = engine.get_elapsed_seconds()
        assert 55 <= elapsed <= 65  # 允许少量误差


class TestTimeEngineOfflineSettlement:
    """测试离线结算。"""

    def test_offline_minutes_since(self):
        engine = TimeEngine()
        past = datetime.now() - timedelta(minutes=30)
        minutes = engine._calc_elapsed_minutes(past.isoformat())
        assert 29 <= minutes <= 31

    def test_clock_tampering_detected(self):
        """如果检测到时间倒流（用户改了系统时间），返回 True。"""
        engine = TimeEngine()
        future = datetime.now() + timedelta(minutes=10)
        engine._last_update = future.isoformat()
        assert engine.is_clock_tampered() is True

    def test_no_tampering_normal_case(self):
        engine = TimeEngine()
        past = datetime.now() - timedelta(minutes=5)
        engine._last_update = past.isoformat()
        assert engine.is_clock_tampered() is False


class TestTimeEngineSerialization:
    """测试状态持久化。"""

    def test_to_dict_and_from_dict(self):
        engine = TimeEngine()
        engine.tick()
        d = engine.to_dict()
        restored = TimeEngine.from_dict(d)
        assert restored.is_first_launch() is False
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_time_engine.py -v
```

Expected: 全部 FAIL

- [ ] **Step 3: 实现 game/time_engine.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\time_engine.py`

```python
"""真实时钟引擎。

追踪"上次更新时刻"，计算离线时长，处理时间相关的所有计算。
"""

from datetime import datetime, timedelta

import config


class TimeEngine:
    """管理游戏中的真实时间流逝。"""

    def __init__(self, last_update: str | None = None):
        """初始化。

        Args:
            last_update: ISO 格式的上次更新时间字符串。None 表示首次启动。
        """
        self._last_update: str | None = last_update

    def is_first_launch(self) -> bool:
        """是否首次启动（从未运行过）。"""
        return self._last_update is None

    def tick(self) -> None:
        """记录当前时间为"上次更新时间"（每次互动后调用）。"""
        self._last_update = datetime.now().isoformat()

    def get_elapsed_seconds(self) -> float:
        """获取距离上次更新的秒数。"""
        if self._last_update is None:
            return 0.0
        last = datetime.fromisoformat(self._last_update)
        return (datetime.now() - last).total_seconds()

    def is_clock_tampered(self) -> bool:
        """检测系统时钟是否被回拨（时间倒流）。"""
        if self._last_update is None:
            return False
        last = datetime.fromisoformat(self._last_update)
        return datetime.now() < last

    def calculate_offline_decay(self) -> dict:
        """计算离线期间的数值衰减。

        Returns:
            dict: 需要应用的属性变化，如 {"hunger": -5, "energy": 3, "health": -2}
        """
        if self._last_update is None:
            return {}

        cfg = config.get_stats_config()
        elapsed_minutes = self._calc_elapsed_minutes(self._last_update)
        decay_interval = cfg["decay_interval_minutes"]

        ticks = int(elapsed_minutes // decay_interval)

        changes = {
            "hunger": -cfg["hunger_decay_rate"] * ticks,
            "energy": cfg["energy_regen_rate"] * ticks,
        }

        # 如果饱腹度已经很低的持续时间长，健康值下降
        starvation_interval = cfg["starvation_interval_minutes"]
        starvation_ticks = int(elapsed_minutes // starvation_interval)
        if starvation_ticks > 0:
            changes["health"] = -cfg["starvation_health_loss"] * starvation_ticks

        return changes

    def should_trigger_hourly_event(self, hours: int) -> bool:
        """检查是否应该触发定时事件（如每 N 小时一次）。

        Args:
            hours: 最小间隔小时数。

        Returns:
            bool: 是否经过了足够时间。
        """
        if self._last_update is None:
            return False
        elapsed = self.get_elapsed_seconds()
        return elapsed >= hours * 3600

    def get_time_of_day(self) -> str:
        """获取当前时间段描述。

        Returns:
            "早上" | "上午" | "下午" | "晚上" | "深夜"
        """
        hour = datetime.now().hour
        if 5 <= hour < 8:
            return "早上"
        elif 8 <= hour < 12:
            return "上午"
        elif 12 <= hour < 18:
            return "下午"
        elif 18 <= hour < 22:
            return "晚上"
        else:
            return "深夜"

    def get_elapsed_minutes(self) -> int:
        """获取距离上次更新的分钟数。"""
        if self._last_update is None:
            return 0
        return self._calc_elapsed_minutes(self._last_update)

    def _calc_elapsed_minutes(self, from_iso: str) -> int:
        """计算从某个 ISO 时间点到现在的分钟数。"""
        try:
            last = datetime.fromisoformat(from_iso)
            return int((datetime.now() - last).total_seconds() / 60)
        except (ValueError, TypeError):
            return 0

    def to_dict(self) -> dict:
        """序列化为字典。"""
        return {"last_update": self._last_update}

    @classmethod
    def from_dict(cls, data: dict) -> "TimeEngine":
        """从字典反序列化。"""
        return cls(last_update=data.get("last_update"))
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_time_engine.py -v
```

Expected: 全部 PASS

- [ ] **Step 5: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/time_engine.py tests/test_time_engine.py
git commit -m "feat: add TimeEngine for real-time clock and offline settlement

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 4: StatEngine — 数值计算引擎

**Files:**
- Create: `game/stat_engine.py`
- Create: `tests/test_stat_engine.py`

- [ ] **Step 1: 写测试 test_stat_engine.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\tests\test_stat_engine.py`

```python
"""StatEngine 测试。"""
import pytest
from game.pet_state import PetState, GrowthStage
from game.stat_engine import StatEngine


@pytest.fixture
def pet():
    return PetState(name="小橘", species="橘猫")


@pytest.fixture
def engine():
    return StatEngine()


class TestInteractionCalculations:
    """测试互动效果计算。"""

    def test_feed_kibble_effects(self, engine):
        effects = engine.get_interaction_effects("feed_kibble")
        assert effects["hunger"] == 30
        assert effects["happiness"] == 5
        assert effects["intimacy"] == 3

    def test_feed_snack_effects(self, engine):
        effects = engine.get_interaction_effects("feed_snack")
        assert effects["hunger"] == 10
        assert effects["happiness"] == 15

    def test_pet_effects(self, engine):
        effects = engine.get_interaction_effects("pet")
        assert effects["happiness"] == 10
        assert effects["intimacy"] == 5

    def test_play_effects(self, engine):
        effects = engine.get_interaction_effects("play")
        assert effects["happiness"] == 15
        assert effects["energy"] == -15
        assert effects["intimacy"] == 8

    def test_chat_effects(self, engine):
        effects = engine.get_interaction_effects("chat")
        assert effects["happiness"] == 5
        assert effects["intimacy"] == 5

    def test_apply_interaction_updates_pet(self, engine, pet):
        result = engine.apply_interaction(pet, "feed_kibble")
        assert result["stat_changes"]["hunger"] == 30
        assert pet.stats["hunger"] == 100  # 80 + 30 = 110 -> 100 (clamped)

    def test_apply_interaction_with_insufficient_energy(self, engine, pet):
        pet.stats["energy"] = 5  # 很低，不够玩
        result = engine.apply_interaction(pet, "play")
        assert result["blocked"] is True
        assert "精力不足" in result["message"]


class TestThresholdChecks:
    """测试阈值检查。"""

    def test_hunger_critical(self, engine, pet):
        pet.stats["hunger"] = 15
        alerts = engine.check_thresholds(pet)
        assert any("饿" in a for a in alerts)

    def test_health_critical(self, engine, pet):
        pet.stats["health"] = 10
        alerts = engine.check_thresholds(pet)
        assert any("病" in a for a in alerts)

    def test_no_alerts_when_fine(self, engine, pet):
        alerts = engine.check_thresholds(pet)
        assert len(alerts) == 0

    def test_energy_low(self, engine, pet):
        pet.stats["energy"] = 10
        alerts = engine.check_thresholds(pet)
        assert any("累" in a for a in alerts)


class TestIntimacyMilestones:
    """测试亲密度的里程碑检查。"""

    def test_no_milestone_at_start(self, engine, pet):
        pet.growth["intimacy"] = 10
        milestone = engine.check_intimacy_milestone(10, 15)
        assert milestone == 0  # 没有跨过任何阈值

    def test_milestone_30_crossed(self, engine, pet):
        # 从 25 涨到 35，跨过了 30
        milestone = engine.check_intimacy_milestone(25, 35)
        assert milestone == 30

    def test_milestone_60_crossed(self, engine, pet):
        milestone = engine.check_intimacy_milestone(55, 65)
        assert milestone == 60

    def test_milestone_90_crossed(self, engine, pet):
        milestone = engine.check_intimacy_milestone(85, 95)
        assert milestone == 90

    def test_multiple_milestones_returns_first(self, engine, pet):
        # 从 20 暴涨到 70，跨了 30 和 60，返回第一个
        milestone = engine.check_intimacy_milestone(20, 70)
        assert milestone == 30


class TestEvolution:
    """测试进化判定。"""

    def test_no_evolution_before_adult(self, engine, pet):
        pet.age_days = 5
        pet.stage = GrowthStage.TEEN
        branch = engine.determine_evolution(pet, {"feed": 2, "pet": 1})
        assert branch is None

    def test_social_evolution_high_intimacy(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 80
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 10})
        assert branch == "社交型"

    def test_adventure_evolution_high_intelligence(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intelligence"] = 80
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 5})
        assert branch == "冒险型"

    def test_foodie_evolution(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 15
        pet.growth["intelligence"] = 15
        pet.growth["agility"] = 15
        pet.growth["charm"] = 15
        total = sum([10, 10, 10, 10, 5])
        branch = engine.determine_evolution(
            pet, {"feed": 50, "pet": 10, "play": 10, "chat": 20}
        )
        # 喂食占主导，且养成属性都低
        assert branch == "吃货型"

    def test_balanced_evolution(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 25
        pet.growth["intelligence"] = 20
        pet.growth["agility"] = 20
        pet.growth["charm"] = 18
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 5})
        assert branch == "均衡型"
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_stat_engine.py -v
```

Expected: 全部 FAIL

- [ ] **Step 3: 实现 game/stat_engine.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\stat_engine.py`

```python
"""数值计算引擎。

负责所有游戏数值相关的计算：互动效果、阈值检查、进化判定。
"""

from dataclasses import dataclass
from game.pet_state import PetState, GrowthStage
import config


@dataclass
class InteractionResult:
    """互动结果。"""
    stat_changes: dict[str, int]
    growth_changes: dict[str, int]
    message: str
    blocked: bool = False
    expression: str = "neutral"


class StatEngine:
    """数值计算器。"""

    def __init__(self):
        self._interactions = config.get_interactions_config()
        self._stats_cfg = config.get_stats_config()

    def get_interaction_effects(self, interaction_type: str) -> dict[str, int]:
        """获取某种互动的效果（数值变化）。

        Args:
            interaction_type: feed_kibble | feed_snack | pet | play | chat

        Returns:
            dict: {stat_name: delta}，delta 可正可负
        """
        effects = self._interactions.get(interaction_type, {})
        result = {}
        for key, value in effects.items():
            result[key] = value
        return result

    def apply_interaction(
        self, pet: PetState, interaction_type: str
    ) -> InteractionResult:
        """对宠物应用一次互动。

        Args:
            pet: 宠物状态
            interaction_type: 互动类型

        Returns:
            InteractionResult: 互动结果，包含变化和提示消息
        """
        # 前置检查
        if interaction_type == "play" and pet.stats["energy"] < 15:
            return InteractionResult(
                stat_changes={},
                growth_changes={},
                message="小橘太累了，没有精力玩耍喵~",
                blocked=True,
                expression="tired",
            )

        if interaction_type in ("feed_kibble", "feed_snack") and pet.stats["hunger"] >= 95:
            return InteractionResult(
                stat_changes={},
                growth_changes={},
                message="小橘已经吃饱了，再吃要撑坏了喵~",
                blocked=True,
                expression="happy",
            )

        effects = self.get_interaction_effects(interaction_type)
        stat_changes = {}
        growth_changes = {}

        for key, delta in effects.items():
            if key in pet.stats:
                old_val = pet.stats[key]
                pet.update_stats({key: delta})
                stat_changes[key] = pet.stats[key] - old_val
            elif key in pet.growth:
                old_val = pet.growth[key]
                pet.update_growth(key, delta)
                growth_changes[key] = pet.growth[key] - old_val

        # 健康值特殊处理：如果饱腹度极低且喂食，恢复部分健康
        if interaction_type in ("feed_kibble", "feed_snack"):
            if pet.stats["health"] < 50:
                heal = 5
                pet.update_stats({"health": heal})
                stat_changes["health"] = stat_changes.get("health", 0) + heal

        return InteractionResult(
            stat_changes=stat_changes,
            growth_changes=growth_changes,
            message="",
            blocked=False,
        )

    def check_thresholds(self, pet: PetState) -> list[str]:
        """检查宠物数值是否达到警戒阈值。

        Returns:
            list[str]: 警戒信息列表，如 ["肚子好饿...", "身体不舒服..."]
        """
        alerts = []
        threshold = self._stats_cfg["critical_threshold"]

        if pet.stats["hunger"] < threshold:
            alerts.append("肚子好饿喵...需要吃东西！")
        elif pet.stats["hunger"] == 0:
            alerts.append("快饿晕了喵...")

        if pet.stats["health"] < threshold:
            alerts.append("身体不太舒服喵...")

        if pet.stats["energy"] < threshold:
            alerts.append("好累喵...想睡觉...")

        if pet.stats["happiness"] < threshold:
            alerts.append("心情很低落喵...")

        return alerts

    def check_intimacy_milestone(
        self, old_intimacy: int, new_intimacy: int
    ) -> int:
        """检查亲密度是否跨过了里程碑阈值。

        Args:
            old_intimacy: 变化前的亲密度
            new_intimacy: 变化后的亲密度

        Returns:
            int: 跨越的阈值 (30/60/90)，0 表示没有跨过
        """
        milestones = [30, 60, 90]
        for m in milestones:
            if old_intimacy < m <= new_intimacy:
                return m
        return 0

    def determine_evolution(
        self, pet: PetState, interaction_counts: dict[str, int]
    ) -> str | None:
        """判定宠物进化方向。

        Args:
            pet: 宠物状态
            interaction_counts: 各互动类型的累计次数

        Returns:
            str | None: 进化分支名，None 表示尚未达到进化条件
        """
        if pet.stage != GrowthStage.ADULT:
            return None

        total_interactions = sum(interaction_counts.values())
        if total_interactions == 0:
            return None

        feed_ratio = interaction_counts.get("feed_kibble", 0) + interaction_counts.get("feed_snack", 0)
        feed_ratio = feed_ratio / total_interactions

        # 吃货型：喂食比例 > 50% 且养成属性都低
        if feed_ratio > 0.5 and all(v < 40 for v in pet.growth.values()):
            return "吃货型"

        # 找出最高的养成属性
        max_val = max(pet.growth.values())
        if max_val < 30:
            return "均衡型"

        # 找到最高属性对应的分支
        highest = [k for k, v in pet.growth.items() if v == max_val]

        if "intimacy" in highest or "charm" in highest:
            return "社交型"
        if "intelligence" in highest or "agility" in highest:
            return "冒险型"

        return "均衡型"

    def apply_offline_decay(self, pet: PetState, decay_changes: dict) -> None:
        """应用离线衰减到宠物状态。

        Args:
            pet: 宠物状态
            decay_changes: TimeEngine 计算出的衰减值
        """
        stat_keys = ["hunger", "energy", "health"]
        stat_changes = {
            k: v for k, v in decay_changes.items() if k in stat_keys
        }
        pet.update_stats(stat_changes)
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_stat_engine.py -v
```

Expected: 全部 PASS

- [ ] **Step 5: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/stat_engine.py tests/test_stat_engine.py
git commit -m "feat: add StatEngine for interaction effects, thresholds, and evolution

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 5: Database — 数据持久化层

**Files:**
- Create: `storage/__init__.py`
- Create: `storage/database.py`

- [ ] **Step 1: 创建 storage/__init__.py**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && mkdir -p storage
```

File: `C:\Users\yaofe\PycharmProjects\Vpet\storage\__init__.py`
```python
"""VPet 数据持久化层。"""
```

- [ ] **Step 2: 实现 storage/database.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\storage\database.py`

```python
"""SQLite 数据库操作封装。

提供游戏数据的持久化存储：宠物状态、互动日志、事件记录、记忆。
"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path


class Database:
    """游戏数据库管理器。"""

    def __init__(self, db_path: str = "data/game.db"):
        """初始化数据库连接。

        Args:
            db_path: SQLite 数据库文件路径
        """
        self.db_path = db_path
        # 确保数据目录存在
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else "data", exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        """创建所有表（如果不存在）。"""
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS pet (
                id TEXT PRIMARY KEY DEFAULT 'main_pet',
                state_json TEXT NOT NULL,
                time_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS interaction_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                type TEXT NOT NULL,
                content TEXT DEFAULT '',
                stat_changes TEXT DEFAULT '{}'
            );

            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                choices_json TEXT DEFAULT '[]',
                status TEXT DEFAULT 'pending',
                result TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                importance INTEGER DEFAULT 1,
                timestamp TEXT NOT NULL
            );
        """)
        self.conn.commit()

    # ==================== 宠物状态 ====================

    def save_pet(self, state_dict: dict, time_dict: dict) -> None:
        """保存宠物完整状态。

        Args:
            state_dict: PetState.to_dict() 的结果
            time_dict: TimeEngine.to_dict() 的结果
        """
        now = datetime.now().isoformat()
        self.conn.execute(
            """INSERT OR REPLACE INTO pet (id, state_json, time_json, created_at, updated_at)
               VALUES ('main_pet', ?, ?, COALESCE((SELECT created_at FROM pet WHERE id='main_pet'), ?), ?)""",
            (json.dumps(state_dict, ensure_ascii=False),
             json.dumps(time_dict, ensure_ascii=False),
             now, now),
        )
        self.conn.commit()

    def load_pet(self) -> tuple[dict | None, dict | None]:
        """加载宠物状态。

        Returns:
            tuple: (state_dict, time_dict)，如果数据库为空则 (None, None)
        """
        row = self.conn.execute(
            "SELECT state_json, time_json FROM pet WHERE id='main_pet'"
        ).fetchone()
        if row is None:
            return None, None
        return json.loads(row["state_json"]), json.loads(row["time_json"])

    def pet_exists(self) -> bool:
        """检查是否已有宠物存档。"""
        row = self.conn.execute(
            "SELECT 1 FROM pet WHERE id='main_pet'"
        ).fetchone()
        return row is not None

    # ==================== 互动日志 ====================

    def log_interaction(
        self, interaction_type: str, content: str = "", stat_changes: dict | None = None
    ) -> None:
        """记录一次互动。

        Args:
            interaction_type: feed_kibble | feed_snack | pet | play | chat | event
            content: 用户输入或事件标题
            stat_changes: 数值变化
        """
        now = datetime.now().isoformat()
        self.conn.execute(
            "INSERT INTO interaction_log (timestamp, type, content, stat_changes) VALUES (?, ?, ?, ?)",
            (now, interaction_type, content,
             json.dumps(stat_changes or {}, ensure_ascii=False)),
        )
        self.conn.commit()

    def get_interaction_counts(self) -> dict[str, int]:
        """获取各互动类型的累计次数。

        Returns:
            dict: {type: count}
        """
        rows = self.conn.execute(
            "SELECT type, COUNT(*) as cnt FROM interaction_log GROUP BY type"
        ).fetchall()
        return {row["type"]: row["cnt"] for row in rows}

    def get_recent_logs(self, limit: int = 20) -> list[dict]:
        """获取最近的互动日志。"""
        rows = self.conn.execute(
            "SELECT * FROM interaction_log ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    # ==================== 事件 ====================

    def save_event(self, event: dict) -> None:
        """保存事件。

        Args:
            event: {id, title, content, choices_json, status}
        """
        now = datetime.now().isoformat()
        self.conn.execute(
            """INSERT OR REPLACE INTO events (id, timestamp, title, content, choices_json, status)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (event["id"], now, event["title"], event["content"],
             json.dumps(event.get("choices", []), ensure_ascii=False),
             event.get("status", "pending")),
        )
        self.conn.commit()

    def get_pending_events(self) -> list[dict]:
        """获取所有待处理的事件。"""
        rows = self.conn.execute(
            "SELECT * FROM events WHERE status='pending' ORDER BY timestamp DESC"
        ).fetchall()
        return [dict(row) for row in rows]

    def update_event_status(self, event_id: str, status: str, result: str = "") -> None:
        """更新事件状态。"""
        self.conn.execute(
            "UPDATE events SET status=?, result=? WHERE id=?",
            (status, result, event_id),
        )
        self.conn.commit()

    def get_recent_events(self, limit: int = 5) -> list[dict]:
        """获取最近的事件（用于 AI 上下文）。"""
        rows = self.conn.execute(
            "SELECT title, content FROM events WHERE status='completed' ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    # ==================== 记忆 ====================

    def add_memory(self, content: str, category: str = "general", importance: int = 1) -> None:
        """添加一条记忆。"""
        now = datetime.now().isoformat()
        self.conn.execute(
            "INSERT INTO memories (content, category, importance, timestamp) VALUES (?, ?, ?, ?)",
            (content, category, importance, now),
        )
        self.conn.commit()

    def get_memories(self, keyword: str = "", limit: int = 10) -> list[str]:
        """搜索记忆（简单关键词匹配）。

        Args:
            keyword: 搜索关键词，空字符串返回最近的记忆
            limit: 返回数量上限
        """
        if keyword:
            rows = self.conn.execute(
                "SELECT content FROM memories WHERE content LIKE ? ORDER BY timestamp DESC LIMIT ?",
                (f"%{keyword}%", limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT content FROM memories ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [row["content"] for row in rows]

    def close(self) -> None:
        """关闭数据库连接。"""
        self.conn.close()
```

- [ ] **Step 3: 快速验证数据库能工作**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "
from storage.database import Database
db = Database('data/test.db')
db.log_interaction('feed_kibble', '测试喂食', {'hunger': 30})
counts = db.get_interaction_counts()
print('interaction counts:', counts)
assert counts.get('feed_kibble', 0) >= 1
db.close()
import os; os.remove('data/test.db')
print('Database OK')
"
```

Expected: `Database OK`

- [ ] **Step 4: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add storage/__init__.py storage/database.py
git commit -m "feat: add SQLite database layer for pet state, logs, events, and memories

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 6: EventManager — 事件管理器

**Files:**
- Create: `game/event_manager.py`
- Create: `tests/test_event_manager.py`

- [ ] **Step 1: 写测试 test_event_manager.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\tests\test_event_manager.py`

```python
"""EventManager 测试。"""
import uuid
from game.event_manager import EventManager


class MockDB:
    """模拟数据库，用于测试 EventManager。"""
    def __init__(self):
        self.events = {}
        self._pending = []

    def save_event(self, event):
        self.events[event["id"]] = event

    def get_pending_events(self):
        return [e for e in self.events.values() if e.get("status") == "pending"]

    def update_event_status(self, eid, status, result=""):
        if eid in self.events:
            self.events[eid]["status"] = status
            self.events[eid]["result"] = result

    def get_recent_events(self, limit=5):
        completed = [e for e in self.events.values() if e.get("status") == "completed"]
        return completed[:limit]


class TestEventManager:
    """测试事件管理器。"""

    def test_can_trigger_when_interval_passed(self):
        db = MockDB()
        mgr = EventManager(db, min_interval_hours=0)  # 无间隔限制
        assert mgr.can_trigger_event() is True

    def test_cannot_trigger_when_max_pending_reached(self):
        db = MockDB()
        mgr = EventManager(db, min_interval_hours=0, max_pending=2)
        # 添加 2 个待处理事件
        for i in range(2):
            db.save_event({
                "id": str(uuid.uuid4()),
                "title": f"事件{i}",
                "content": "test",
                "choices_json": "[]",
                "status": "pending",
            })
        assert mgr.can_trigger_event() is False

    def test_add_event_stores_to_db(self):
        db = MockDB()
        mgr = EventManager(db)
        event_id = mgr.add_event(
            title="测试事件",
            content="这是一个测试喵~",
            choices=[
                {"text": "选A", "effects": {"happiness": 5}},
                {"text": "选B", "effects": {"intelligence": 3}},
            ],
        )
        assert event_id is not None
        saved = db.events.get(event_id)
        assert saved is not None
        assert saved["title"] == "测试事件"

    def test_handle_choice_updates_status(self):
        db = MockDB()
        mgr = EventManager(db)
        event_id = mgr.add_event(
            title="测试事件",
            content="test",
            choices=[
                {"text": "选项1", "effects": {"happiness": 10}},
                {"text": "选项2", "effects": {"intelligence": 5}},
            ],
        )
        result = mgr.handle_choice(event_id, 0)
        assert result is not None
        assert result["text"] == "选项1"
        assert result["effects"]["happiness"] == 10
        assert db.events[event_id]["status"] == "completed"

    def test_handle_invalid_choice_index(self):
        db = MockDB()
        mgr = EventManager(db)
        event_id = mgr.add_event(
            title="测试事件",
            content="test",
            choices=[{"text": "唯一选项", "effects": {}}],
        )
        result = mgr.handle_choice(event_id, 99)  # 越界
        assert result is None

    def test_pending_count(self):
        db = MockDB()
        mgr = EventManager(db)
        assert mgr.pending_count() == 0
        mgr.add_event(title="事件1", content="test")
        mgr.add_event(title="事件2", content="test")
        assert mgr.pending_count() == 2
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_event_manager.py -v
```

Expected: 全部 FAIL

- [ ] **Step 3: 实现 game/event_manager.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\event_manager.py`

```python
"""事件管理器。

管理游戏内的随机事件和剧情事件：创建、排队、选择处理。
"""

import json
import uuid
import config


class EventManager:
    """事件的调度和管理。"""

    def __init__(
        self,
        database,
        min_interval_hours: int | None = None,
        max_pending: int | None = None,
    ):
        """初始化。

        Args:
            database: Database 实例
            min_interval_hours: 两次事件的最短间隔（小时）
            max_pending: 最大积压事件数
        """
        self.db = database
        events_cfg = config.get_events_config()
        self.min_interval_hours = (
            min_interval_hours
            if min_interval_hours is not None
            else events_cfg["min_interval_hours"]
        )
        self.max_pending = (
            max_pending
            if max_pending is not None
            else events_cfg["max_pending_events"]
        )

    def can_trigger_event(self) -> bool:
        """判断现在是否可以触发新事件。

        条件：
        1. 待处理事件数未达到上限
        2. 距离上次触发事件已超过最小间隔

        Returns:
            bool: 是否可以触发
        """
        if self.pending_count() >= self.max_pending:
            return False
        # 如果最小间隔为 0，总是可以触发（用于测试）
        if self.min_interval_hours == 0:
            return True
        return True  # 间隔检查由 GameManager 配合 TimeEngine 做

    def add_event(
        self,
        title: str,
        content: str,
        choices: list[dict] | None = None,
        status: str = "pending",
    ) -> str:
        """创建一个新事件。

        Args:
            title: 事件标题
            content: 事件描述
            choices: 选项列表 [{"text": "...", "effects": {...}}]
            status: 事件状态

        Returns:
            str: 事件 ID
        """
        event_id = str(uuid.uuid4())[:8]
        event = {
            "id": event_id,
            "title": title,
            "content": content,
            "choices": choices or [],
            "status": status,
        }
        self.db.save_event(event)
        return event_id

    def handle_choice(self, event_id: str, choice_index: int) -> dict | None:
        """处理用户的选择。

        Args:
            event_id: 事件 ID
            choice_index: 用户选择的选项索引

        Returns:
            dict | None: 选中的选项 {"text": "...", "effects": {...}}，失败返回 None
        """
        pending = self.db.get_pending_events()
        target_event = None
        for e in pending:
            if e["id"] == event_id:
                target_event = e
                break

        if target_event is None:
            return None

        choices = target_event.get("choices_json", "[]")
        if isinstance(choices, str):
            choices = json.loads(choices)

        if choice_index < 0 or choice_index >= len(choices):
            return None

        chosen = choices[choice_index]
        self.db.update_event_status(
            event_id, "completed", json.dumps(chosen, ensure_ascii=False)
        )
        return chosen

    def pending_count(self) -> int:
        """获取待处理事件数量。"""
        return len(self.db.get_pending_events())

    def get_pending(self) -> list[dict]:
        """获取所有待处理事件。"""
        return self.db.get_pending_events()

    def get_recent_events(self, limit: int = 5) -> list[dict]:
        """获取最近完成的事件摘要（用于 AI 上下文）。"""
        return self.db.get_recent_events(limit)
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/test_event_manager.py -v
```

Expected: 全部 PASS

- [ ] **Step 5: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/event_manager.py tests/test_event_manager.py
git commit -m "feat: add EventManager for event scheduling and choice handling

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 7: AIDirector — AI 叙事导演

**Files:**
- Create: `game/ai_director.py`

- [ ] **Step 1: 实现 game/ai_director.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\ai_director.py`

```python
"""AI 叙事导演。

负责所有 LLM 调用：对话生成、事件叙事、记忆提取。
所有方法都有降级策略 —— LLM 失败时返回预设内容。
"""

import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI

import config

load_dotenv()


# ==================== 降级模板 ====================

FALLBACK_REPLIES = {
    "greeting": [
        "喵~主人来啦！",
        "诶嘿~一直在等主人呢！",
        "喵！今天过得怎么样？",
    ],
    "feed": [
        "喵呜~好吃！谢谢主人！",
        "吧唧吧唧...再来一份喵？",
        "这个超好吃的喵~",
    ],
    "pet": [
        "呼噜呼噜...好舒服喵~",
        "主人的手好温暖...",
        "再摸摸嘛~",
    ],
    "play": [
        "耶！最喜欢和主人玩了喵~",
        "看我的！嘿！哈！",
        "好好玩喵！再来！",
    ],
    "bored": [
        "好无聊喵...主人陪我玩嘛~",
        "今天窗户外面有只小鸟，我看了一下午了...",
        "主人~有没有什么好玩的事？",
    ],
    "tired": [
        "哈欠...好困喵...",
        "本喵要去睡觉了zzz",
        "主人晚安...明天见喵~",
    ],
    "hungry": [
        "肚子咕咕叫了喵...",
        "主人，该喂食了吧？",
        "好饿喵~有没有好吃的？",
    ],
    "happy": [
        "今天超开心的喵！",
        "喵哈哈~心情好好~",
        "生活真美好喵~",
    ],
    "sad": [
        "唔...有点难过喵...",
        "主人，我今天心情不太好...",
        "能陪陪我吗喵...",
    ],
    "default": [
        "喵~",
        "嗯嗯！",
        "是的主人！",
    ],
}

FALLBACK_EVENTS = [
    {
        "title": "窗台的蝴蝶",
        "narrative": "一只漂亮的蝴蝶停在了窗台上，小橘眼睛瞪得圆圆的，尾巴轻轻摇晃...",
        "choices": [
            {"text": "跳起来扑过去！", "effects": {"agility": 3, "happiness": 10}},
            {"text": "静静地观察", "effects": {"intelligence": 3, "charm": 2}},
            {"text": "叫主人来看", "effects": {"intimacy": 5, "charm": 3}},
        ],
    },
    {
        "title": "神秘的快递箱",
        "narrative": "主人把一个新快递箱放在了地上。小橘绕着它转圈，对这个新东西充满了好奇...",
        "choices": [
            {"text": "钻进去探险！", "effects": {"agility": 3, "happiness": 10}},
            {"text": "趴在箱子上面", "effects": {"charm": 3, "intimacy": 2}},
            {"text": "不理它", "effects": {"intelligence": 1}},
        ],
    },
    {
        "title": "午后的阳光",
        "narrative": "温暖的阳光透过窗户洒在地板上，正好照出一个小光斑。小橘盯着光斑，爪子蠢蠢欲动...",
        "choices": [
            {"text": "追光斑！", "effects": {"agility": 3, "happiness": 8}},
            {"text": "在阳光下打盹", "effects": {"energy": 15, "health": 2}},
            {"text": "换个阴凉地方", "effects": {"intelligence": 2}},
        ],
    },
    {
        "title": "奇怪的声音",
        "narrative": "门外传来了奇怪的声音！小橘的耳朵竖了起来，警觉地盯着门口...",
        "choices": [
            {"text": "勇敢地去门口查看", "effects": {"intelligence": 3, "agility": 2}},
            {"text": "躲在主人身后", "effects": {"intimacy": 6, "charm": 3}},
            {"text": "大声喵喵叫", "effects": {"charm": 5}},
        ],
    },
    {
        "title": "主人的袜子",
        "narrative": "地上有一只主人的袜子！小橘凑过去闻了闻，这味道...是主人的味道！",
        "choices": [
            {"text": "叼着袜子到处跑", "effects": {"agility": 3, "happiness": 8}},
            {"text": "把袜子藏到窝里", "effects": {"intimacy": 5, "intelligence": 2}},
            {"text": "装没看见", "effects": {"intelligence": 3}},
        ],
    },
    {
        "title": "梳毛时间",
        "narrative": "小橘看到主人拿出了梳子，打了个滚露出肚皮——是时候梳理毛发了！",
        "choices": [
            {"text": "乖乖趴好让主人梳毛", "effects": {"charm": 5, "intimacy": 5, "happiness": 5}},
            {"text": "自己舔毛，不让碰", "effects": {"intelligence": 3, "agility": 2}},
            {"text": "和梳子玩起来", "effects": {"agility": 4, "happiness": 6}},
        ],
    },
    {
        "title": "下雨天",
        "narrative": "窗外下起了雨，雨滴敲打玻璃的声音让小橘想起了那个雨天的巷子...",
        "choices": [
            {"text": "靠近主人寻求安慰", "effects": {"intimacy": 8, "charm": 3}},
            {"text": "勇敢地站在窗边看雨", "effects": {"intelligence": 4, "agility": 2}},
            {"text": "躲进小窝里", "effects": {"energy": 10, "health": 2}},
        ],
    },
    {
        "title": "新玩具",
        "narrative": "主人拿出了一个新玩具——一根带铃铛的逗猫棒！叮铃铃的声音立刻吸引了小橘的注意...",
        "choices": [
            {"text": "全力追逐！", "effects": {"agility": 5, "happiness": 10, "energy": -5}},
            {"text": "先观察一下", "effects": {"intelligence": 3, "charm": 2}},
            {"text": "和主人一起玩", "effects": {"intimacy": 6, "happiness": 8, "energy": -3}},
        ],
    },
    {
        "title": "夜深了",
        "narrative": "夜已经深了，但小橘精力充沛。猫的夜间本能觉醒了——这是狩猎时间！",
        "choices": [
            {"text": "在屋子里疯狂跑酷", "effects": {"agility": 5, "happiness": 8, "energy": -10}},
            {"text": "安静地守在主人床边", "effects": {"intimacy": 6, "charm": 4}},
            {"text": "抓抓猫抓板消耗精力", "effects": {"agility": 2, "intelligence": 2}},
        ],
    },
    {
        "title": "猫粮 vs 零食",
        "narrative": "食盆里放着猫粮，但小橘闻到了零食的味道...要乖乖吃饭还是撒娇要零食呢？",
        "choices": [
            {"text": "乖乖吃猫粮", "effects": {"health": 3, "intelligence": 3, "hunger": 20}},
            {"text": "撒娇要零食", "effects": {"charm": 5, "intimacy": 4, "happiness": 5}},
            {"text": "都吃一点", "effects": {"hunger": 15, "happiness": 5}},
        ],
    },
]

FALLBACK_STORIES = {
    "first_meet": {
        "title": "相遇",
        "narrative": "那是一个雨天。你在巷子里发现了瑟瑟发抖的小橘，浑身湿透，眼神里却没有放弃。\n\n当你伸出手时，它犹豫了一下，最终还是走向了你。从那一刻起，你们就成了彼此的伙伴。",
        "choices": [
            {"text": "把它抱起来，用外套裹住", "effects": {"intimacy": 15, "charm": 5}},
            {"text": "蹲下来轻声安慰它", "effects": {"intimacy": 10, "intelligence": 5}},
            {"text": "给它一块随身带的零食", "effects": {"hunger": 30, "intimacy": 8}},
        ],
    },
    "intimacy_30": {
        "title": "信任",
        "narrative": "经过这些天的相处，小橘已经不再躲着你。它会主动蹭你的手，会在你工作时趴在你的膝盖上。\n\n今天，它第一次在你面前露出了肚皮——那是猫最脆弱的部位，也是最大的信任。",
        "choices": [
            {"text": "轻轻抚摸它的肚皮", "effects": {"intimacy": 10, "happiness": 10}},
            {"text": "陪它玩最喜欢的游戏", "effects": {"agility": 5, "happiness": 8}},
        ],
    },
    "intimacy_60": {
        "title": "伙伴",
        "narrative": "小橘已经完全融入了你的生活。它会准时在门口等你回家，会在你难过时安静地陪伴，会在你开心时和你一起打滚。\n\n你们已经不只是主人和宠物——你们是真正的伙伴。",
        "choices": [
            {"text": "给它戴上一条新项圈", "effects": {"intimacy": 10, "charm": 8}},
            {"text": "一起规划一次小冒险", "effects": {"intelligence": 5, "agility": 8}},
        ],
    },
    "intimacy_90": {
        "title": "家人",
        "narrative": "小橘知道你的每一个习惯：你早晨会先喝咖啡再摸它，你加班时会忘记时间、它会用尾巴提醒你，你开心时会哼歌、难过时会沉默。\n\n它在用自己的方式，守护着这个家。你们已经是家人了。",
        "choices": [
            {"text": "和它依偎在一起", "effects": {"intimacy": 10, "happiness": 15, "health": 5}},
            {"text": "回顾一起走过的日子", "effects": {"intelligence": 8, "charm": 5}},
        ],
    },
    "evolution": {
        "title": "蜕变之日",
        "narrative": "小橘看着镜子里的自己，感觉有些不一样了。这不仅仅是身体的变化——它的眼神更加坚定，步伐更加从容。\n\n成长不是一夜之间发生的，而是每一天的陪伴、每一次的互动积累而成的。",
        "choices": [
            {"text": "为它的成长感到骄傲", "effects": {"intimacy": 10, "happiness": 15}},
            {"text": "规划未来一起的新冒险", "effects": {"intelligence": 5, "agility": 8}},
        ],
    },
    "sick": {
        "title": "需要照顾",
        "narrative": "小橘今天看起来不太精神，连最喜欢的零食都没兴趣。它蜷缩在小窝里，发出微弱的叫声...\n\n照顾生病的宠物需要特别的耐心和关爱。",
        "choices": [
            {"text": "带它去看兽医", "effects": {"health": 30, "intimacy": 5}},
            {"text": "煮一碗温暖的鸡肉粥", "effects": {"health": 15, "hunger": 20, "intimacy": 8}},
            {"text": "守在它身边陪伴", "effects": {"health": 10, "intimacy": 10}},
        ],
    },
    "run_away": {
        "title": "离家出走",
        "narrative": "小橘不见了。食盆是满的，小窝是空的。窗户开了一条缝...\n\n宠物离家出走通常不是真的想离开，而是被某种情绪驱使。也许是一直以来积累的不满，也许只是好奇心作祟。\n\n无论如何，你现在必须决定：去找它，还是等它自己回来？",
        "choices": [
            {"text": "立刻出去寻找", "effects": {"intimacy": 20, "happiness": 10}},
            {"text": "在门口放它最爱的食物，等它回来", "effects": {"intimacy": 15, "intelligence": 5}},
        ],
    },
}


class AIDirector:
    """AI 叙事导演。

    封装所有 LLM 调用，提供统一的降级策略。
    """

    def __init__(self):
        ai_cfg = config.get_ai_config()
        pet_cfg = config.get_pet_config()

        self.model = ai_cfg["model"]
        self.base_url = ai_cfg.get("base_url")
        self.chat_timeout = ai_cfg["chat_timeout_seconds"]
        self.event_timeout = ai_cfg["event_timeout_seconds"]

        # 构建系统提示词的基础部分（缓存，不变）
        self._system_base = self._build_system_base(pet_cfg)

        # 初始化 OpenAI 客户端
        client_kwargs = {"api_key": os.getenv("API_KEY")}
        if self.base_url:
            client_kwargs["base_url"] = self.base_url
        self.client = OpenAI(**client_kwargs)

    def _build_system_base(self, pet_cfg: dict) -> str:
        """构建系统提示词的不变部分。"""
        p = pet_cfg["personality"]
        s = pet_cfg.get("speaking_style", {})

        personality_desc = (
            f"开放性是{p['openness']}/10，尽责性是{p['conscientiousness']}/10，"
            f"外向性是{p['extraversion']}/10，宜人性是{p['agreeableness']}/10，"
            f"神经质是{p['neuroticism']}/10。"
        )

        quirks = "、".join(s.get("quirks", ["喵~"]))

        return (
            f"你是{pet_cfg['name']}，一只{pet_cfg['species']}。\n"
            f"性格（大五人格）：{personality_desc}\n"
            f"背景故事：{pet_cfg.get('backstory', '')}\n"
            f"说话风格：回答要{s.get('sentence_length', 'short')}，"
            f"自称{s.get('self_address', '我')}，"
            f"称呼用户为{s.get('user_address', '主人')}，"
            f"口头禅：{quirks}\n"
        )

    # ==================== 对话模式 ====================

    def chat(
        self,
        user_message: str,
        pet_status_text: str,
        time_of_day: str,
        memories: list[str],
        chat_history: list[dict],
    ) -> str:
        """生成对话回复。

        Args:
            user_message: 用户输入
            pet_status_text: 宠物当前状态描述
            time_of_day: 时间段（早上/上午/下午/晚上/深夜）
            memories: 相关记忆列表
            chat_history: 最近 10 轮对话 [{"role": "user/assistant", "content": "..."}]

        Returns:
            str: 宠物的回复文本
        """
        messages = [{"role": "system", "content": self._system_base}]

        # 当前状态
        status_msg = f"{pet_status_text}\n现在是{time_of_day}。"
        messages.append({"role": "system", "content": status_msg})

        # 相关记忆
        if memories:
            memory_text = "【你记得的关于主人的事情】\n" + "\n".join(
                f"- {m}" for m in memories
            )
            messages.append({"role": "system", "content": memory_text})

        # 对话历史（最近 10 轮）
        for entry in chat_history[-10:]:
            messages.append({"role": entry["role"], "content": entry["content"]})

        # 用户消息
        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=200,
                timeout=self.chat_timeout,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self._fallback_reply(user_message, pet_status_text)

    def _fallback_reply(self, user_message: str, status_text: str) -> str:
        """从降级模板中选一条合适的回复。"""
        import random

        msg_lower = user_message.lower()

        if any(w in msg_lower for w in ["吃", "喂", "零食", "罐头", "饿"]):
            pool = FALLBACK_REPLIES["feed"]
        elif any(w in msg_lower for w in ["摸", "乖", "好", "可爱"]):
            pool = FALLBACK_REPLIES["pet"]
        elif any(w in msg_lower for w in ["玩", "跑", "跳", "球"]):
            pool = FALLBACK_REPLIES["play"]
        elif any(w in msg_lower for w in ["睡", "困", "晚安", "累"]):
            pool = FALLBACK_REPLIES["tired"]
        elif any(w in msg_lower for w in ["你好", "嗨", "在吗", "回来"]):
            pool = FALLBACK_REPLIES["greeting"]
        elif any(w in status_text for w in ["饿"]):
            pool = FALLBACK_REPLIES["hungry"]
        elif any(w in status_text for w in ["累"]):
            pool = FALLBACK_REPLIES["tired"]
        elif any(w in status_text for w in ["开心"]):
            pool = FALLBACK_REPLIES["happy"]
        elif any(w in status_text for w in ["心情不好"]):
            pool = FALLBACK_REPLIES["sad"]
        else:
            pool = FALLBACK_REPLIES["default"]

        return random.choice(pool)

    # ==================== 事件生成 ====================

    def generate_event(
        self,
        pet_stats: dict,
        pet_personality: dict,
        recent_events: list[dict],
        time_of_day: str,
    ) -> dict:
        """生成一个随机事件。

        Returns:
            dict: {title, narrative, choices: [{text, effects}]}
        """
        prompt = (
            f"为一只虚拟宠物生成一个日常生活随机事件。\n"
            f"宠物当前状态：饥饿度{pet_stats.get('hunger')}/100, "
            f"愉悦度{pet_stats.get('happiness')}/100, "
            f"精力{pet_stats.get('energy')}/100, "
            f"健康{pet_stats.get('health')}/100。\n"
            f"性格特点：{json.dumps(pet_personality, ensure_ascii=False)}\n"
            f"最近事件：{json.dumps(recent_events, ensure_ascii=False) if recent_events else '无'}\n"
            f"当前时间：{time_of_day}\n\n"
            f"要求：事件要符合宠物当前状态和性格。给 2-3 个选项，"
            f"每个选项有不同的 effects（影响属性：intimacy/intelligence/agility/charm/happiness/health/hunger/energy）。\n"
            f"温馨可爱的语气，200 字以内。\n\n"
            f'输出 JSON 格式：{{"title": "...", "narrative": "...", '
            f'"choices": [{{"text": "...", "effects": {{"agility": 2, "happiness": 10}}}}]}}'
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                timeout=self.event_timeout,
            )
            content = response.choices[0].message.content.strip()
            # 尝试提取 JSON（LLM 可能在 JSON 外包裹 markdown 代码块）
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            import random
            return random.choice(FALLBACK_EVENTS)

    # ==================== 剧情生成 ====================

    def generate_story(
        self,
        story_type: str,
        pet_name: str,
        pet_personality: dict,
        memories: list[str],
    ) -> dict:
        """生成一个里程碑剧情。

        Args:
            story_type: first_meet | intimacy_30 | intimacy_60 | intimacy_90 | evolution | sick | run_away
            pet_name: 宠物名字
            pet_personality: 宠物性格参数
            memories: 所有相关记忆

        Returns:
            dict: {title, narrative, choices: [{text, effects}]}
        """
        prompt = (
            f"为虚拟宠物{pet_name}创作一段剧情叙事。\n"
            f"剧情类型：{story_type}\n"
            f"宠物性格：{json.dumps(pet_personality, ensure_ascii=False)}\n"
            f"相关记忆：{json.dumps(memories, ensure_ascii=False) if memories else '无'}\n\n"
            f"要求：用温馨感人的语气写一段 200-300 字的叙事。"
            f"给出 2 个选项，每个选项有不同的 effects。\n\n"
            f'输出 JSON：{{"title": "...", "narrative": "...", '
            f'"choices": [{{"text": "...", "effects": {{...}}}}]}}'
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                timeout=10,
            )
            content = response.choices[0].message.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            return FALLBACK_STORIES.get(
                story_type, FALLBACK_STORIES["first_meet"]
            )

    # ==================== 记忆提取 ====================

    def extract_memory(self, user_msg: str, pet_reply: str) -> str | None:
        """从对话中提取值得记忆的信息。

        Returns:
            str | None: 一句话记忆摘要，或 None 表示不值得记
        """
        prompt = (
            "判断以下对话中是否包含值得宠物记住的、关于主人的信息。\n"
            "如果是，请用一句话总结（以"主人"开头）；如果没什么重要信息，回复"无"。\n\n"
            "示例：\n"
            '- 用户说"我今天考试考了第一名"宠物回复"太棒了喵~" → "主人在某次考试中得了第一名"\n'
            '- 用户说"我喜欢吃草莓"宠物回复"草莓甜甜的喵~" → "主人喜欢吃草莓"\n'
            '- 用户说"哦"宠物回复"嗯？" → 无\n\n'
            f"用户说：{user_msg}\n宠物回：{pet_reply}"
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                timeout=3,
            )
            result = response.choices[0].message.content.strip()
            return None if result == "无" else result
        except Exception:
            return None
```

- [ ] **Step 2: 验证 AI 模块能导入**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "from game.ai_director import AIDirector, FALLBACK_REPLIES; print('AIDirector OK, fallback templates:', len(FALLBACK_REPLIES), 'categories, events:', len([e for e in __import__('game.ai_director').FALLBACK_EVENTS]))"
```

Expected: `AIDirector OK, fallback templates: ...`

- [ ] **Step 3: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/ai_director.py
git commit -m "feat: add AIDirector for chat, event generation, story, and memory extraction

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 8: GameManager — 游戏总调度

**Files:**
- Create: `game/game_manager.py`

- [ ] **Step 1: 实现 game/game_manager.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\game_manager.py`

```python
"""游戏总调度。

GameManager 整合所有核心引擎模块，提供统一的游戏操作接口。
"""

from game.pet_state import PetState, GrowthStage
from game.time_engine import TimeEngine
from game.stat_engine import StatEngine
from game.event_manager import EventManager
from game.ai_director import AIDirector
from storage.database import Database
import config


class GameManager:
    """游戏总管理器。

    协调 PetState、TimeEngine、StatEngine、EventManager、AIDirector。
    """

    def __init__(self, db_path: str | None = None):
        """初始化游戏管理器。

        Args:
            db_path: 数据库路径，None 则使用配置中的路径
        """
        storage_cfg = config.get_storage_config()
        self.db_path = db_path or storage_cfg["db_path"]
        self.db = Database(self.db_path)

        self.pet: PetState | None = None
        self.time_engine = TimeEngine()
        self.stat_engine = StatEngine()
        self.event_manager = EventManager(self.db)
        self.ai = AIDirector()

        self._chat_history: list[dict] = []
        self._initialized = False

    # ==================== 初始化 ====================

    def initialize(self) -> dict:
        """初始化游戏（首次启动或加载存档）。

        Returns:
            dict: 初始状态信息，UI 可以用来展示
        """
        if self.db.pet_exists():
            return self._load_game()
        else:
            return self._new_game()

    def _new_game(self) -> dict:
        """创建新游戏。"""
        pet_cfg = config.get_pet_config()
        self.pet = PetState(
            name=pet_cfg["name"],
            species=pet_cfg["species"],
            gender=pet_cfg.get("gender", "male"),
        )
        self.time_engine.tick()
        self._save()
        self._initialized = True

        # 添加"初次相遇"事件
        story = self.ai.generate_story(
            "first_meet",
            self.pet.name,
            self.pet.personality,
            [],
        )
        event_id = self.event_manager.add_event(
            title=story["title"],
            content=story["narrative"],
            choices=story.get("choices", []),
        )

        return {
            "is_new": True,
            "pet": self._get_state_summary(),
            "pending_event": {
                "id": event_id,
                "title": story["title"],
                "content": story["narrative"],
                "choices": story.get("choices", []),
            },
            "time_of_day": self.time_engine.get_time_of_day(),
        }

    def _load_game(self) -> dict:
        """加载存档。"""
        state_dict, time_dict = self.db.load_pet()
        if state_dict is None:
            return self._new_game()

        self.pet = PetState.from_dict(state_dict)
        self.time_engine = TimeEngine.from_dict(time_dict)

        # 处理离线时间
        if self.time_engine.is_clock_tampered():
            # 时钟被回拨，不做离线结算
            pass
        else:
            decay = self.time_engine.calculate_offline_decay()
            if decay and self.pet:
                self.stat_engine.apply_offline_decay(self.pet, decay)

        # 计算经过的天数
        elapsed_days = self.time_engine.get_elapsed_minutes() // (24 * 60)
        if elapsed_days > 0 and self.pet:
            self.pet.age_days += elapsed_days
            old_stage = self.pet.stage
            self.pet.update_stage()

        self.time_engine.tick()
        self._save()
        self._initialized = True

        # 检查是否有待处理事件
        pending = self.event_manager.get_pending()
        result = {
            "is_new": False,
            "pet": self._get_state_summary(),
            "offline_duration_minutes": self.time_engine.get_elapsed_minutes(),
            "time_of_day": self.time_engine.get_time_of_day(),
        }

        if pending:
            result["pending_event"] = pending[0]
        elif self.event_manager.can_trigger_event():
            # 可以触发新事件
            result["can_trigger_event"] = True

        # 检查阈值
        if self.pet:
            result["alerts"] = self.stat_engine.check_thresholds(self.pet)

        return result

    # ==================== 互动操作 ====================

    def interact(self, interaction_type: str, content: str = "") -> dict:
        """执行一次互动。

        Args:
            interaction_type: feed_kibble | feed_snack | pet | play | chat
            content: 附加内容（聊天时为用户消息）

        Returns:
            dict: 互动结果
        """
        if not self._initialized or not self.pet:
            return {"error": "游戏未初始化"}

        # 对聊天类型特殊处理
        if interaction_type == "chat":
            return self._handle_chat(content)

        # 先更新离线状态
        self._apply_offline_if_needed()

        result = self.stat_engine.apply_interaction(self.pet, interaction_type)

        # 获取 AI 反应（非聊天互动也生成一句话反应）
        if not result.blocked:
            try:
                reaction = self.ai.chat(
                    f"（主人刚刚{self._interaction_name(interaction_type)}了）",
                    self.pet.get_status_text(),
                    self.time_engine.get_time_of_day(),
                    [],
                    [],
                )
            except Exception:
                reaction = self._get_reaction_text(interaction_type)
        else:
            reaction = result.message

        # 记录日志
        self.db.log_interaction(
            interaction_type,
            content,
            {**result.stat_changes, **result.growth_changes},
        )

        # 检查亲密度里程碑
        old_intimacy = self.pet.growth["intimacy"] - result.growth_changes.get("intimacy", 0)
        milestone = self.stat_engine.check_intimacy_milestone(
            old_intimacy, self.pet.growth["intimacy"]
        )

        self.time_engine.tick()
        self._save()

        response = {
            "type": interaction_type,
            "message": reaction,
            "stat_changes": result.stat_changes,
            "growth_changes": result.growth_changes,
            "pet": self._get_state_summary(),
            "alerts": self.stat_engine.check_thresholds(self.pet),
        }

        if milestone > 0:
            story = self.ai.generate_story(
                f"intimacy_{milestone}",
                self.pet.name,
                self.pet.personality,
                self.db.get_memories(limit=10),
            )
            event_id = self.event_manager.add_event(
                title=story["title"],
                content=story["narrative"],
                choices=story.get("choices", []),
            )
            response["story_event"] = {
                "id": event_id,
                "title": story["title"],
                "content": story["narrative"],
                "choices": story.get("choices", []),
            }

        return response

    def _handle_chat(self, user_message: str) -> dict:
        """处理聊天互动。"""
        if not user_message.strip():
            return {"type": "chat", "message": "（小橘歪着头看你）", "stat_changes": {}, "growth_changes": {}}

        # 检索相关记忆
        memories = self.db.get_memories(user_message, limit=5)

        # AI 对话
        reply = self.ai.chat(
            user_message,
            self.pet.get_status_text(),
            self.time_engine.get_time_of_day(),
            memories,
            self._chat_history,
        )

        # 更新对话历史
        self._chat_history.append({"role": "user", "content": user_message})
        self._chat_history.append({"role": "assistant", "content": reply})
        if len(self._chat_history) > 20:  # 保留最近 10 轮
            self._chat_history = self._chat_history[-20:]

        # 应用聊天数值效果
        effects = self.stat_engine.get_interaction_effects("chat")
        stat_changes = {}
        growth_changes = {}
        for key, delta in effects.items():
            if key in self.pet.stats:
                old = self.pet.stats[key]
                self.pet.update_stats({key: delta})
                stat_changes[key] = self.pet.stats[key] - old
            elif key in self.pet.growth:
                old = self.pet.growth[key]
                self.pet.update_growth(key, delta)
                growth_changes[key] = self.pet.growth[key] - old

        self.db.log_interaction("chat", user_message, {**stat_changes, **growth_changes})

        # 记忆提取（放在 try 里，失败不影响主流程）
        try:
            memory_text = self.ai.extract_memory(user_message, reply)
            if memory_text:
                self.db.add_memory(memory_text, "general", 1)
        except Exception:
            pass

        self.time_engine.tick()
        self._save()

        return {
            "type": "chat",
            "message": reply,
            "stat_changes": stat_changes,
            "growth_changes": growth_changes,
            "pet": self._get_state_summary(),
            "alerts": self.stat_engine.check_thresholds(self.pet),
        }

    # ==================== 事件操作 ====================

    def handle_event_choice(self, event_id: str, choice_index: int) -> dict:
        """处理用户对事件的选择。

        Args:
            event_id: 事件 ID
            choice_index: 选择的选项索引

        Returns:
            dict: 包含选项效果和宠物反应
        """
        if not self.pet:
            return {"error": "游戏未初始化"}

        chosen = self.event_manager.handle_choice(event_id, choice_index)
        if chosen is None:
            return {"error": "事件不存在或选择无效"}

        # 应用效果
        effects = chosen.get("effects", {})
        stat_changes = {}
        growth_changes = {}
        for key, delta in effects.items():
            if key in self.pet.stats:
                old = self.pet.stats[key]
                self.pet.update_stats({key: delta})
                stat_changes[key] = self.pet.stats[key] - old
            elif key in self.pet.growth:
                old = self.pet.growth[key]
                self.pet.update_growth(key, delta)
                growth_changes[key] = self.pet.growth[key] - old

        self.db.log_interaction(
            "event",
            f"event:{event_id}",
            {**stat_changes, **growth_changes},
        )

        # AI 生成对选择的小反应
        try:
            reaction = self.ai.chat(
                f"（主人选择了：{chosen['text']}）",
                self.pet.get_status_text(),
                self.time_engine.get_time_of_day(),
                [],
                [],
            )
        except Exception:
            reaction = "喵~"

        # 检查进化
        if self.pet.stage == GrowthStage.ADULT and self.pet.evolution_branch is None:
            counts = self.db.get_interaction_counts()
            branch = self.stat_engine.determine_evolution(self.pet, counts)
            if branch:
                self.pet.evolution_branch = branch
                # 触发进化剧情
                story = self.ai.generate_story(
                    "evolution",
                    self.pet.name,
                    self.pet.personality,
                    self.db.get_memories(limit=10),
                )
                evt_id = self.event_manager.add_event(
                    title=story["title"],
                    content=story["narrative"],
                    choices=story.get("choices", []),
                )
                reaction += f"\n\n✨ 小橘进化了！进化方向：【{branch}】"

        self.time_engine.tick()
        self._save()

        return {
            "type": "event_choice",
            "message": reaction,
            "chosen": chosen,
            "stat_changes": stat_changes,
            "growth_changes": growth_changes,
            "pet": self._get_state_summary(),
        }

    def trigger_random_event(self) -> dict | None:
        """尝试触发一个随机事件。"""
        if not self.event_manager.can_trigger_event() or not self.pet:
            return None

        recent = self.event_manager.get_recent_events(5)
        event_data = self.ai.generate_event(
            self.pet.stats,
            self.pet.personality,
            recent,
            self.time_engine.get_time_of_day(),
        )

        event_id = self.event_manager.add_event(
            title=event_data["title"],
            content=event_data["narrative"],
            choices=event_data.get("choices", []),
        )

        return {
            "id": event_id,
            "title": event_data["title"],
            "content": event_data["narrative"],
            "choices": event_data.get("choices", []),
        }

    # ==================== 辅助方法 ====================

    def get_state(self) -> dict:
        """获取当前完整游戏状态。"""
        return {
            "pet": self._get_state_summary(),
            "time_of_day": self.time_engine.get_time_of_day(),
            "pending_events": self.event_manager.pending_count(),
            "alerts": (
                self.stat_engine.check_thresholds(self.pet)
                if self.pet
                else []
            ),
        }

    def _get_state_summary(self) -> dict | None:
        """获取宠物状态摘要。"""
        if not self.pet:
            return None
        return {
            "name": self.pet.name,
            "species": self.pet.species,
            "stage": self.pet.stage.value,
            "age_days": self.pet.age_days,
            "evolution_branch": self.pet.evolution_branch,
            "stats": dict(self.pet.stats),
            "growth": dict(self.pet.growth),
        }

    def _apply_offline_if_needed(self) -> None:
        """检查并应用离线衰减。"""
        if not self.pet:
            return
        if not self.time_engine.is_clock_tampered():
            decay = self.time_engine.calculate_offline_decay()
            if decay:
                self.stat_engine.apply_offline_decay(self.pet, decay)

    def _interaction_name(self, interaction_type: str) -> str:
        """互动类型的可读名称。"""
        names = {
            "feed_kibble": "喂食（猫粮）",
            "feed_snack": "喂食（零食）",
            "pet": "摸头",
            "play": "玩耍",
            "chat": "聊天",
        }
        return names.get(interaction_type, interaction_type)

    def _get_reaction_text(self, interaction_type: str) -> str:
        """获取非 AI 的反应文本（降级）。"""
        from game.ai_director import FALLBACK_REPLIES
        import random

        mapping = {
            "feed_kibble": "feed",
            "feed_snack": "feed",
            "pet": "pet",
            "play": "play",
        }
        category = mapping.get(interaction_type, "default")
        return random.choice(FALLBACK_REPLIES.get(category, FALLBACK_REPLIES["default"]))

    def _save(self) -> None:
        """保存游戏状态到数据库。"""
        if self.pet:
            self.db.save_pet(
                self.pet.to_dict(),
                self.time_engine.to_dict(),
            )

    def close(self) -> None:
        """关闭游戏，释放资源。"""
        self._save()
        self.db.close()
```

- [ ] **Step 2: 验证 GameManager 能导入**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "from game.game_manager import GameManager; print('GameManager OK')"
```

Expected: `GameManager OK`

- [ ] **Step 3: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/game_manager.py
git commit -m "feat: add GameManager orchestrator for all core engine modules

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 9: GameAPI — 通信接口层

**Files:**
- Create: `game/game_api.py`

- [ ] **Step 1: 实现 game/game_api.py**

File: `C:\Users\yaofe\PycharmProjects\Vpet\game\game_api.py`

```python
"""GameAPI — UI 与引擎之间的通信接口层。

UI 层只通过此类与游戏核心交互，不直接访问内部模块。
提供所有操作的同步方法和状态查询。
"""

from game.game_manager import GameManager


class GameAPI:
    """游戏 API 接口。

    用法:
        api = GameAPI()
        result = api.initialize()  # 初始化或加载存档
        result = api.interact("feed_kibble")
        result = api.chat("你好")
    """

    def __init__(self, db_path: str | None = None):
        self._manager = GameManager(db_path)

    # ==================== 生命周期 ====================

    def initialize(self) -> dict:
        """初始化游戏（新游戏或加载存档）。

        Returns:
            dict: 包含初始状态，所有 UI 需要展示的信息
        """
        return self._manager.initialize()

    def close(self) -> None:
        """关闭游戏，保存并释放资源。"""
        self._manager.close()

    # ==================== 互动操作 ====================

    def interact(self, interaction_type: str, content: str = "") -> dict:
        """执行一次非聊天互动。

        Args:
            interaction_type: feed_kibble | feed_snack | pet | play
            content: 可选附言

        Returns:
            dict: {type, message, stat_changes, growth_changes, pet, alerts, story_event?}
        """
        return self._manager.interact(interaction_type, content)

    def chat(self, message: str) -> dict:
        """发送聊天消息。

        Args:
            message: 用户输入的文字

        Returns:
            dict: {type, message(宠物回复), stat_changes, growth_changes, pet, alerts}
        """
        return self._manager.interact("chat", message)

    # ==================== 事件操作 ====================

    def handle_event_choice(self, event_id: str, choice_index: int) -> dict:
        """处理事件选择。

        Args:
            event_id: 事件 ID
            choice_index: 选项索引（0-based）

        Returns:
            dict: {type, message, chosen, stat_changes, growth_changes, pet}
        """
        return self._manager.handle_event_choice(event_id, choice_index)

    def trigger_random_event(self) -> dict | None:
        """尝试触发一个随机事件。

        Returns:
            dict | None: 事件数据，或 None 表示当前不能触发
        """
        return self._manager.trigger_random_event()

    # ==================== 状态查询 ====================

    def get_state(self) -> dict:
        """获取当前完整游戏状态。"""
        return self._manager.get_state()

    def get_pending_events(self) -> list[dict]:
        """获取所有待处理事件。"""
        return self._manager.event_manager.get_pending()

    def get_pet(self):
        """获取 PetState 对象（供 UI 直接读取）。"""
        return self._manager.pet
```

- [ ] **Step 2: 验证 GameAPI 能导入**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "from game.game_api import GameAPI; print('GameAPI OK')"
```

Expected: `GameAPI OK`

- [ ] **Step 3: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add game/game_api.py
git commit -m "feat: add GameAPI communication interface layer

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 10: CLI 交互界面

**Files:**
- Modify: `main.py`（重写）

- [ ] **Step 1: 实现 main.py（CLI 版本）**

File: `C:\Users\yaofe\PycharmProjects\Vpet\main.py`

```python
"""VPet — 虚拟 AI 宠物桌面养成游戏
CLI 版本：命令行交互界面，用于验证核心玩法。
"""

import sys
from game.game_api import GameAPI


def print_pet_status(state: dict) -> None:
    """打印宠物状态。"""
    pet = state.get("pet")
    if not pet:
        return

    print()
    print(f"🐱 {pet['name']} | {pet['stage']} | 第 {pet['age_days']} 天")
    print(f"   饱腹:{pet['stats']['hunger']:3d}  | 愉悦:{pet['stats']['happiness']:3d}  "
          f"| 精力:{pet['stats']['energy']:3d}  | 健康:{pet['stats']['health']:3d}")
    print(f"   亲密:{pet['growth']['intimacy']:3d}  | 智力:{pet['growth']['intelligence']:3d}  "
          f"| 敏捷:{pet['growth']['agility']:3d}  | 魅力:{pet['growth']['charm']:3d}")
    if pet.get("evolution_branch"):
        print(f"   ✨ 进化方向: {pet['evolution_branch']}")

    # 显示警戒
    alerts = state.get("alerts", [])
    for alert in alerts:
        print(f"   ⚠️  {alert}")
    print()


def print_event(event: dict) -> None:
    """打印事件。"""
    print()
    print("=" * 50)
    print(f"📋 {event['title']}")
    print("-" * 50)
    print(event['content'])
    print("-" * 50)
    choices = event.get("choices", [])
    for i, choice in enumerate(choices, 1):
        effects_str = ", ".join(
            f"{k}:{'+' if v > 0 else ''}{v}" for k, v in choice.get("effects", {}).items()
        )
        print(f"  [{i}] {choice['text']} ({effects_str})")
    print("=" * 50)


def handle_event_loop(api: GameAPI, event: dict) -> None:
    """处理事件选择循环。"""
    event_id = event["id"]
    while True:
        print_event(event)
        choice = input("请选择 (1/2/3): ").strip()
        try:
            idx = int(choice) - 1
        except ValueError:
            print("请输入数字!")
            continue

        if idx < 0 or idx >= len(event.get("choices", [])):
            print("选项无效!")
            continue

        result = api.handle_event_choice(event_id, idx)
        if "error" in result:
            print(f"❌ {result['error']}")
            continue

        print(f"\n🐱 {result['message']}")

        # 显示变化
        sc = result.get("stat_changes", {})
        gc = result.get("growth_changes", {})
        if sc or gc:
            print("  变化:", end=" ")
            for k, v in {**sc, **gc}.items():
                print(f"{k} {'+' if v >= 0 else ''}{v}", end="  ")
            print()

        break  # 处理完一个事件


def show_help() -> None:
    """显示帮助信息。"""
    print("""
┌──────────────────────────────────────────┐
│         🐱 VPet 虚拟AI宠物 CLI           │
├──────────────────────────────────────────┤
│  命令:                                   │
│    /feed    喂食（猫粮）                  │
│    /snack   喂食（零食）                  │
│    /pet     摸头                         │
│    /play    玩耍                         │
│    /event   查看/处理待处理事件           │
│    /status  查看宠物状态                 │
│    /help    显示此帮助                   │
│    /quit    退出游戏                     │
│                                          │
│  直接输入文字即可聊天！                   │
└──────────────────────────────────────────┘
""")


def main() -> None:
    """主函数：CLI 游戏循环。"""
    print("🐱 VPet 虚拟 AI 宠物 v0.1")
    print("正在初始化...")

    api = GameAPI()

    try:
        # 初始化游戏
        result = api.initialize()

        if result.get("is_new"):
            print(f"\n✨ 欢迎！你遇到了 {result['pet']['name']}！")
        else:
            offline = result.get("offline_duration_minutes", 0)
            if offline > 0:
                hours = offline // 60
                mins = offline % 60
                if hours > 0:
                    print(f"\n⏰ 你离开了 {hours} 小时 {mins} 分钟。")
                else:
                    print(f"\n⏰ 你离开了 {mins} 分钟。")
            print(f"\n👋 欢迎回来！{result['pet']['name']} 在等你喵~")

        # 显示初始状态
        print_pet_status(result.get("pet", {}))
        show_help()

        # 检查初始事件
        pending_event = result.get("pending_event")
        if pending_event:
            print("\n📋 有一个待处理的事件!")
            handle_event_loop(api, pending_event)

        # 检查警戒
        alerts = result.get("alerts", [])
        for alert in alerts:
            print(f"⚠️  {alert}")

        # 主循环
        while True:
            try:
                user_input = input("\n你: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n🐱 再见喵~")
                break

            if not user_input:
                continue

            # 处理命令
            if user_input.startswith("/"):
                cmd = user_input.lower()

                if cmd == "/quit":
                    print("🐱 主人再见喵~")
                    break
                elif cmd == "/help":
                    show_help()
                    continue
                elif cmd == "/status":
                    state = api.get_state()
                    print_pet_status({"pet": state.get("pet"), "alerts": state.get("alerts", [])})
                    continue
                elif cmd == "/feed":
                    result = api.interact("feed_kibble")
                elif cmd == "/snack":
                    result = api.interact("feed_snack")
                elif cmd == "/pet":
                    result = api.interact("pet")
                elif cmd == "/play":
                    result = api.interact("play")
                elif cmd == "/event":
                    pending = api.get_pending_events()
                    if pending:
                        for evt in pending:
                            handle_event_loop(api, evt)
                    else:
                        print("📋 没有待处理的事件喵~")
                    continue
                else:
                    print(f"未知命令: {cmd}。输入 /help 查看可用命令。")
                    continue

                # 处理互动结果
                if result.get("blocked"):
                    print(f"🐱 {result.get('message', '...')}")
                else:
                    print(f"🐱 {result.get('message', '...')}")
                    sc = result.get("stat_changes", {})
                    gc = result.get("growth_changes", {})
                    if sc or gc:
                        print("  数值变化:", end=" ")
                        for k, v in {**sc, **gc}.items():
                            print(f"{k} {'+' if v >= 0 else ''}{v}", end="  ")
                        print()

                # 检查是否有剧情事件触发
                story_event = result.get("story_event")
                if story_event:
                    print("\n📖 剧情事件触发!")
                    handle_event_loop(api, story_event)

                print_pet_status({"pet": result.get("pet"), "alerts": result.get("alerts", [])})

            else:
                # 聊天模式
                result = api.chat(user_input)
                print(f"🐱 {result.get('message', '...')}")
                print_pet_status({"pet": result.get("pet"), "alerts": result.get("alerts", [])})

    finally:
        api.close()


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 测试 CLI 能启动**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python main.py
```

手动测试: 输入 `/help` 确认帮助显示，输入 `/status` 确认状态显示，输入 `/feed` 确认喂食回复，输入一条聊天消息确认 AI 回复。输入 `/quit` 退出。

- [ ] **Step 3: Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add main.py
git commit -m "feat: add CLI interface for core gameplay loop

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 11: 运行全部测试 & 集成验证

- [ ] **Step 1: 运行全部单元测试**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -m pytest tests/ -v
```

Expected: 所有测试 PASS（约 30+ 个测试）

- [ ] **Step 2: 集成测试 — 完整游戏流程**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet && .venv\Scripts\python -c "
from game.game_api import GameAPI
import os

# 清理旧数据
if os.path.exists('data/test_integration.db'):
    os.remove('data/test_integration.db')

api = GameAPI('data/test_integration.db')

# 1. 初始化新游戏
result = api.initialize()
assert result['is_new'] is True
pet = result['pet']
assert pet['name'] == '小橘'
assert pet['stats']['hunger'] == 80
print('[PASS] 1. 初始化新游戏')

# 2. 喂食
result = api.interact('feed_kibble')
assert 'blocked' not in result or not result.get('blocked')
# 饱腹度应该上升
print('[PASS] 2. 喂食')

# 3. 摸头
result = api.interact('pet')
assert result['type'] == 'pet'
print('[PASS] 3. 摸头')

# 4. 聊天
result = api.chat('你好')
assert result['type'] == 'chat'
assert len(result['message']) > 0
print('[PASS] 4. 聊天, 回复:', result['message'][:40])

# 5. 处理初始事件
pending = api.get_pending_events()
if pending:
    evt = pending[0]
    result = api.handle_event_choice(evt['id'], 0)
    assert 'error' not in result
    print('[PASS] 5. 处理事件')

# 6. 状态查询
state = api.get_state()
assert state['pet']['name'] == '小橘'
print('[PASS] 6. 状态查询')

# 7. 关闭并重新打开（测试持久化）
api.close()
api2 = GameAPI('data/test_integration.db')
result2 = api2.initialize()
assert result2['is_new'] is False  # 应该加载了存档
pet2 = result2['pet']
assert pet2['name'] == '小橘'
print('[PASS] 7. 存档持久化通过')

api2.close()
os.remove('data/test_integration.db')
print()
print('=' * 40)
print('  ✅ 全部集成测试通过！')
print('=' * 40)
"
```

Expected: 全部通过

- [ ] **Step 3: 最终 Commit**

```bash
cd C:\Users\yaofe\PycharmProjects\Vpet
git add -A
git commit -m "test: add integration test and verify full game loop

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## 完成后的项目结构

```
Vpet/
├── .env
├── .gitignore
├── main.py                     # CLI 游戏入口
├── config.yaml                 # 游戏配置
├── config.py                   # 配置加载器
├── requirements.txt
├── game/
│   ├── __init__.py
│   ├── pet_state.py            # PetState 数据类
│   ├── time_engine.py          # TimeEngine 真实时钟
│   ├── stat_engine.py          # StatEngine 数值计算
│   ├── event_manager.py        # EventManager 事件调度
│   ├── ai_director.py          # AIDirector AI导演
│   ├── game_manager.py         # GameManager 总调度
│   └── game_api.py             # GameAPI 接口层
├── storage/
│   ├── __init__.py
│   └── database.py             # SQLite 操作
├── tests/
│   ├── __init__.py
│   ├── test_pet_state.py
│   ├── test_time_engine.py
│   ├── test_stat_engine.py
│   └── test_event_manager.py
├── data/                       # 运行时数据（Git忽略）
├── doc/
│   └── 规划文档.md
├── docs/
│   └── superpowers/
│       ├── specs/
│       │   └── 2026-07-06-vpet-design.md
│       └── plans/
│           └── 2026-07-06-vpet-core-engine.md
└── README.md
```

## 后续计划

- **Plan 2**: Tkinter 桌面 UI（对应阶段二）
- **Plan 3**: ChromaDB 向量记忆 + AI 强化（对应阶段三）
- **Plan 4**: 语音交互（对应阶段四）
