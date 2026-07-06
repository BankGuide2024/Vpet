"""EventManager 测试。"""
import uuid
from game.event_manager import EventManager


class MockDB:
    """模拟数据库，用于测试 EventManager。"""
    def __init__(self):
        self.events = {}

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
        mgr = EventManager(db, min_interval_hours=0)
        assert mgr.can_trigger_event() is True

    def test_cannot_trigger_when_max_pending_reached(self):
        db = MockDB()
        mgr = EventManager(db, min_interval_hours=0, max_pending=2)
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
        result = mgr.handle_choice(event_id, 99)
        assert result is None

    def test_pending_count(self):
        db = MockDB()
        mgr = EventManager(db)
        assert mgr.pending_count() == 0
        mgr.add_event(title="事件1", content="test")
        mgr.add_event(title="事件2", content="test")
        assert mgr.pending_count() == 2
