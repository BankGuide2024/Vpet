"""TimeEngine 测试。"""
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


class TestTimeEngineDecay:
    def test_calculate_offline_decay_hunger_decreases(self):
        engine = TimeEngine()
        past = datetime.now() - timedelta(minutes=30)
        engine._last_update = past.isoformat()
        decay = engine.calculate_offline_decay()
        assert decay["hunger"] < 0  # 饱腹度下降
        assert decay["energy"] > 0  # 精力恢复
        assert decay["hunger"] == -2  # 30 min / 15 = 2 ticks

    def test_clock_tampered_decay_returns_empty(self):
        engine = TimeEngine()
        future = datetime.now() + timedelta(minutes=10)
        engine._last_update = future.isoformat()
        decay = engine.calculate_offline_decay()
        assert decay == {}


class TestTimeEngineHelpers:
    def test_should_trigger_event_when_elapsed(self):
        engine = TimeEngine()
        past = datetime.now() - timedelta(hours=5)
        engine._last_update = past.isoformat()
        assert engine.should_trigger_hourly_event(4) is True

    def test_should_not_trigger_event_when_not_elapsed(self):
        engine = TimeEngine()
        past = datetime.now() - timedelta(hours=1)
        engine._last_update = past.isoformat()
        assert engine.should_trigger_hourly_event(4) is False

    def test_get_time_of_day_morning(self, monkeypatch):
        engine = TimeEngine()
        # Mock datetime.now().hour to return 6
        import game.time_engine as te

        class MockDatetime(datetime):
            @classmethod
            def now(cls):
                return cls(2026, 7, 6, 6, 0, 0)

        monkeypatch.setattr(te, "datetime", MockDatetime)
        assert engine.get_time_of_day() == "早上"
