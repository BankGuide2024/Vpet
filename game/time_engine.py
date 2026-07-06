"""真实时钟引擎。

追踪"上次更新时刻"，计算离线时长，处理时间相关的所有计算。
"""

from datetime import datetime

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

    def _parse_last_update(self) -> datetime | None:
        """安全解析 _last_update ISO 字符串。"""
        if self._last_update is None:
            return None
        try:
            return datetime.fromisoformat(self._last_update)
        except (ValueError, TypeError):
            return None

    def get_elapsed_seconds(self) -> float:
        """获取距离上次更新的秒数。"""
        last = self._parse_last_update()
        if last is None:
            return 0.0
        return (datetime.now() - last).total_seconds()

    def is_clock_tampered(self) -> bool:
        """检测系统时钟是否被回拨（时间倒流）。"""
        last = self._parse_last_update()
        if last is None:
            return False
        return datetime.now() < last

    def calculate_offline_decay(self) -> dict:
        """计算离线期间的数值衰减。

        Returns:
            dict: 需要应用的属性变化，如 {"hunger": -5, "energy": 3, "health": -2}
        """
        if self._last_update is None:
            return {}

        if self.is_clock_tampered():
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
        """检查是否应该触发定时事件（如每 N 小时一次）。"""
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
