"""GameAPI — UI 与引擎之间的通信接口层。"""

from game.game_manager import GameManager


class GameAPI:
    """游戏 API 接口。"""

    def __init__(self, db_path: str | None = None):
        self._manager = GameManager(db_path)

    def initialize(self) -> dict:
        return self._manager.initialize()

    def close(self) -> None:
        self._manager.close()

    def interact(self, interaction_type: str, content: str = "") -> dict:
        return self._manager.interact(interaction_type, content)

    def chat(self, message: str) -> dict:
        return self._manager.interact("chat", message)

    def handle_event_choice(self, event_id: str, choice_index: int) -> dict:
        return self._manager.handle_event_choice(event_id, choice_index)

    def trigger_random_event(self) -> dict | None:
        return self._manager.trigger_random_event()

    def get_state(self) -> dict:
        return self._manager.get_state()

    def get_pending_events(self) -> list[dict]:
        return self._manager.event_manager.get_pending()

    def get_pet(self):
        return self._manager.pet
