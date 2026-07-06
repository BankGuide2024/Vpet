"""宠物状态数据类。

PetState 是游戏中宠物的"数字身份证"，包含基础身份、核心数值、养成数值和性格参数。
"""

import warnings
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
        unknown = [k for k in changes if k not in self.stats]
        if unknown:
            warnings.warn(f"update_stats: 未知的属性键被忽略: {unknown}")

    def update_growth(self, key: str, delta: int) -> None:
        """更新养成数值，自动 clamp。"""
        if key in self.growth:
            new_val = self.growth[key] + delta
            self.growth[key] = max(MIN_VALUE, min(MAX_VALUE, new_val))
        else:
            warnings.warn(f"update_growth: 未知的成长键: '{key}'")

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
        data_copy = dict(data)  # 不修改原始数据
        stage_str = data_copy.pop("stage", "幼年期")
        # 映射阶段字符串到枚举
        stage_map = {s.value: s for s in GrowthStage}
        stage = stage_map.get(stage_str, GrowthStage.BABY)
        return cls(stage=stage, **data_copy)
