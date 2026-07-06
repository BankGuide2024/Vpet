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
        """获取某种互动的效果（数值变化）。"""
        effects = self._interactions.get(interaction_type, {})
        result = {}
        for key, value in effects.items():
            result[key] = value
        return result

    def apply_interaction(
        self, pet: PetState, interaction_type: str
    ) -> InteractionResult:
        """对宠物应用一次互动。"""
        # 前置检查
        if interaction_type == "play" and pet.stats["energy"] < 15:
            return InteractionResult(
                stat_changes={},
                growth_changes={},
                message="小橘现在精力不足，不想玩耍喵~",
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
                pet.update_stats({key: delta})
                stat_changes[key] = delta
            elif key in pet.growth:
                pet.update_growth(key, delta)
                growth_changes[key] = delta

        # 如果健康值较低且喂食，恢复部分健康
        if interaction_type in ("feed_kibble", "feed_snack"):
            if pet.stats["health"] < 50:
                heal = 5
                pet.update_stats({"health": heal})
                stat_changes["health"] = stat_changes.get("health", 0) + heal

        messages = {
            "feed_kibble": "小橘吃饱了喵~",
            "feed_snack": "小橘吃零食吃得很开心！",
            "pet": "小橘舒服地眯起了眼睛~",
            "play": "小橘玩得很开心！",
            "chat": "小橘认真地听着...",
        }
        message = messages.get(interaction_type, "")

        return InteractionResult(
            stat_changes=stat_changes,
            growth_changes=growth_changes,
            message=message,
            blocked=False,
        )

    def check_thresholds(self, pet: PetState) -> list[str]:
        """检查宠物数值是否达到警戒阈值。"""
        alerts = []
        threshold = self._stats_cfg["critical_threshold"]

        if pet.stats["hunger"] == 0:
            alerts.append("快饿晕了喵...")
        elif pet.stats["hunger"] < threshold:
            alerts.append("肚子好饿喵...需要吃东西！")

        if pet.stats["health"] < threshold:
            alerts.append("身体不舒服，可能生病了喵...")

        if pet.stats["energy"] < threshold:
            alerts.append("好累喵...想睡觉...")

        if pet.stats["happiness"] < threshold:
            alerts.append("心情很低落喵...")

        return alerts

    def check_intimacy_milestone(
        self, old_intimacy: int, new_intimacy: int
    ) -> int:
        """检查亲密度是否跨过了里程碑阈值。"""
        milestones = [30, 60, 90]
        for m in milestones:
            if old_intimacy < m <= new_intimacy:
                return m
        return 0

    def determine_evolution(
        self, pet: PetState, interaction_counts: dict[str, int]
    ) -> str | None:
        """判定宠物进化方向。"""
        if pet.stage != GrowthStage.ADULT:
            return None

        total_interactions = sum(interaction_counts.values())
        if total_interactions == 0:
            return None

        feed_count = interaction_counts.get("feed", 0)
        feed_ratio = feed_count / total_interactions

        # 吃货型：喂食比例 > 50% 且养成属性都低
        if feed_ratio > 0.5 and all(v < 40 for v in pet.growth.values()):
            return "吃货型"

        max_val = max(pet.growth.values())
        if max_val < 30:
            return "均衡型"

        highest = [k for k, v in pet.growth.items() if v == max_val]

        if "intimacy" in highest or "charm" in highest:
            return "社交型"
        if "intelligence" in highest or "agility" in highest:
            return "冒险型"

        return "均衡型"

    def apply_offline_decay(self, pet: PetState, decay_changes: dict) -> None:
        """应用离线衰减到宠物状态。"""
        stat_keys = ["hunger", "energy", "health"]
        stat_changes = {
            k: v for k, v in decay_changes.items() if k in stat_keys
        }
        pet.update_stats(stat_changes)
