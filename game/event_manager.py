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
        if self.pending_count() >= self.max_pending:
            return False
        if self.min_interval_hours == 0:
            return True
        return True

    def add_event(
        self,
        title: str,
        content: str,
        choices: list[dict] | None = None,
        status: str = "pending",
    ) -> str:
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
        pending = self.db.get_pending_events()
        target_event = None
        for e in pending:
            if e["id"] == event_id:
                target_event = e
                break

        if target_event is None:
            return None

        choices = target_event.get("choices") or target_event.get("choices_json", "[]")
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
        return len(self.db.get_pending_events())

    def get_pending(self) -> list[dict]:
        return self.db.get_pending_events()

    def get_recent_events(self, limit: int = 5) -> list[dict]:
        return self.db.get_recent_events(limit)
