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
