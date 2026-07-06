"""游戏总调度。

GameManager 整合所有核心引擎模块，提供统一的游戏操作接口。
"""

import random
from game.pet_state import PetState, GrowthStage
from game.time_engine import TimeEngine
from game.stat_engine import StatEngine
from game.event_manager import EventManager
from game.ai_director import AIDirector, FALLBACK_REPLIES
from game.vector_memory import VectorMemory
from storage.database import Database
import config


class GameManager:
    """游戏总管理器。"""

    def __init__(self, db_path: str | None = None):
        storage_cfg = config.get_storage_config()
        self.db_path = db_path or storage_cfg["db_path"]
        self.db = Database(self.db_path)

        self.pet: PetState | None = None
        self.time_engine = TimeEngine()
        self.stat_engine = StatEngine()
        self.event_manager = EventManager(self.db)
        self.ai = AIDirector()
        self.vector_memory = VectorMemory()
        self._emotion_target = {"happiness": 60, "energy": 90}  # 情绪目标值（用于平滑过渡）

        self._chat_history: list[dict] = []
        self._initialized = False

    def initialize(self) -> dict:
        if self.db.pet_exists():
            return self._load_game()
        else:
            return self._new_game()

    def _new_game(self) -> dict:
        pet_cfg = config.get_pet_config()
        self.pet = PetState(
            name=pet_cfg["name"],
            species=pet_cfg["species"],
            gender=pet_cfg.get("gender", "male"),
        )
        self.time_engine.tick()
        self._save()
        self._initialized = True

        # 迁移旧 SQLite 记忆到向量库
        old_memories = self.db.get_memories(limit=100)
        if old_memories:
            self.vector_memory.migrate_from_db(old_memories)

        story = self.ai.generate_story("first_meet", self.pet.name, self.pet.personality, [])
        event_id = self.event_manager.add_event(
            title=story["title"], content=story["narrative"],
            choices=story.get("choices", []),
        )

        return {
            "is_new": True,
            "pet": self._get_state_summary(),
            "pending_event": {
                "id": event_id, "title": story["title"],
                "content": story["narrative"], "choices": story.get("choices", []),
            },
            "time_of_day": self.time_engine.get_time_of_day(),
        }

    def _load_game(self) -> dict:
        state_dict, time_dict = self.db.load_pet()
        if state_dict is None:
            return self._new_game()

        self.pet = PetState.from_dict(state_dict)
        self.time_engine = TimeEngine.from_dict(time_dict)

        if not self.time_engine.is_clock_tampered():
            decay = self.time_engine.calculate_offline_decay()
            if decay and self.pet:
                self.stat_engine.apply_offline_decay(self.pet, decay)

        elapsed_days = self.time_engine.get_elapsed_minutes() // (24 * 60)
        if elapsed_days > 0 and self.pet:
            self.pet.age_days += elapsed_days
            self.pet.update_stage()

        self.time_engine.tick()
        self._save()
        self._initialized = True

        # 迁移旧 SQLite 记忆到向量库
        old_memories = self.db.get_memories(limit=100)
        if old_memories:
            self.vector_memory.migrate_from_db(old_memories)

        pending = self.event_manager.get_pending()
        result = {
            "is_new": False,
            "pet": self._get_state_summary(),
            "offline_duration_minutes": self.time_engine.get_elapsed_minutes(),
            "time_of_day": self.time_engine.get_time_of_day(),
        }
        if pending:
            # 数据库返回的是 choices_json，转成 choices 列表
            raw = pending[0]
            choices_data = raw.get("choices_json", "[]")
            if isinstance(choices_data, str):
                import json
                choices_data = json.loads(choices_data)
            result["pending_event"] = {
                "id": raw["id"],
                "title": raw["title"],
                "content": raw["content"],
                "choices": choices_data,
            }
        elif self.event_manager.can_trigger_event():
            result["can_trigger_event"] = True
        if self.pet:
            result["alerts"] = self.stat_engine.check_thresholds(self.pet)
        return result

    def interact(self, interaction_type: str, content: str = "") -> dict:
        if not self._initialized or not self.pet:
            return {"error": "游戏未初始化"}
        self._apply_emotion_decay()
        if interaction_type == "chat":
            return self._handle_chat(content)
        self._apply_offline_if_needed()
        result = self.stat_engine.apply_interaction(self.pet, interaction_type)
        if not result.blocked:
            try:
                reaction = self.ai.chat(
                    f"（主人刚刚{self._interaction_name(interaction_type)}了）",
                    self.pet.get_status_text(), self.time_engine.get_time_of_day(), [], [],
                )
            except Exception:
                reaction = self._get_reaction_text(interaction_type)
        else:
            reaction = result.message

        self.db.log_interaction(interaction_type, content,
            {**result.stat_changes, **result.growth_changes})

        old_intimacy = self.pet.growth["intimacy"] - result.growth_changes.get("intimacy", 0)
        milestone = self.stat_engine.check_intimacy_milestone(old_intimacy, self.pet.growth["intimacy"])

        self.time_engine.tick()
        self._save()

        response = {
            "type": interaction_type, "message": reaction,
            "stat_changes": result.stat_changes, "growth_changes": result.growth_changes,
            "pet": self._get_state_summary(),
            "alerts": self.stat_engine.check_thresholds(self.pet),
        }
        if milestone > 0:
            story = self.ai.generate_story(
                f"intimacy_{milestone}", self.pet.name, self.pet.personality,
                self.db.get_memories(limit=10),
            )
            event_id = self.event_manager.add_event(
                title=story["title"], content=story["narrative"],
                choices=story.get("choices", []),
            )
            response["story_event"] = {
                "id": event_id, "title": story["title"],
                "content": story["narrative"], "choices": story.get("choices", []),
            }
        return response

    def _handle_chat(self, user_message: str) -> dict:
        if not user_message.strip():
            return {"type": "chat", "message": "（小橘歪着头看你）",
                    "stat_changes": {}, "growth_changes": {}}

        memories = self.vector_memory.search(user_message, limit=5)
        reply = self.ai.chat(
            user_message, self.pet.get_status_text(),
            self.time_engine.get_time_of_day(), memories, self._chat_history,
        )

        self._chat_history.append({"role": "user", "content": user_message})
        self._chat_history.append({"role": "assistant", "content": reply})
        if len(self._chat_history) > 20:
            self._chat_history = self._chat_history[-20:]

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

        # 情感分析
        try:
            emotion_result = self.ai.analyze_emotion(user_message)
            if emotion_result.get("sentiment") == "positive":
                self._emotion_target["happiness"] = min(100, self._emotion_target.get("happiness", 60) + emotion_result.get("intensity", 1) * 3)
            elif emotion_result.get("sentiment") == "negative":
                self._emotion_target["happiness"] = max(0, self._emotion_target.get("happiness", 60) - emotion_result.get("intensity", 1) * 3)
        except Exception:
            pass

        try:
            memory_text = self.ai.extract_memory(user_message, reply)
            if memory_text:
                self.db.add_memory(memory_text, "general", 1)
                self.vector_memory.add(memory_text)
        except Exception:
            pass

        self.time_engine.tick()
        self._save()

        return {
            "type": "chat", "message": reply,
            "stat_changes": stat_changes, "growth_changes": growth_changes,
            "pet": self._get_state_summary(),
            "alerts": self.stat_engine.check_thresholds(self.pet),
        }

    def handle_event_choice(self, event_id: str, choice_index: int) -> dict:
        if not self.pet:
            return {"error": "游戏未初始化"}
        chosen = self.event_manager.handle_choice(event_id, choice_index)
        if chosen is None:
            return {"error": "事件不存在或选择无效"}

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

        self.db.log_interaction("event", f"event:{event_id}",
            {**stat_changes, **growth_changes})

        try:
            reaction = self.ai.chat(
                f"（主人选择了：{chosen['text']}）",
                self.pet.get_status_text(), self.time_engine.get_time_of_day(), [], [],
            )
        except Exception:
            reaction = "喵~"

        if self.pet.stage == GrowthStage.ADULT and self.pet.evolution_branch is None:
            counts = self.db.get_interaction_counts()
            branch = self.stat_engine.determine_evolution(self.pet, counts)
            if branch:
                self.pet.evolution_branch = branch
                story = self.ai.generate_story(
                    "evolution", self.pet.name, self.pet.personality,
                    self.db.get_memories(limit=10),
                )
                self.event_manager.add_event(
                    title=story["title"], content=story["narrative"],
                    choices=story.get("choices", []),
                )
                reaction += f"\n\n✨ 小橘进化了！进化方向：【{branch}】"

        self.time_engine.tick()
        self._save()

        return {
            "type": "event_choice", "message": reaction, "chosen": chosen,
            "stat_changes": stat_changes, "growth_changes": growth_changes,
            "pet": self._get_state_summary(),
        }

    def trigger_random_event(self) -> dict | None:
        if not self.event_manager.can_trigger_event() or not self.pet:
            return None
        recent = self.event_manager.get_recent_events(5)
        event_data = self.ai.generate_event(
            self.pet.stats, self.pet.personality, recent,
            self.time_engine.get_time_of_day(),
        )
        event_id = self.event_manager.add_event(
            title=event_data["title"], content=event_data["narrative"],
            choices=event_data.get("choices", []),
        )
        return {
            "id": event_id, "title": event_data["title"],
            "content": event_data["narrative"],
            "choices": event_data.get("choices", []),
        }

    def get_state(self) -> dict:
        return {
            "pet": self._get_state_summary(),
            "time_of_day": self.time_engine.get_time_of_day(),
            "pending_events": self.event_manager.pending_count(),
            "alerts": self.stat_engine.check_thresholds(self.pet) if self.pet else [],
        }

    def _get_state_summary(self) -> dict | None:
        if not self.pet:
            return None
        return {
            "name": self.pet.name, "species": self.pet.species,
            "stage": self.pet.stage.value, "age_days": self.pet.age_days,
            "evolution_branch": self.pet.evolution_branch,
            "stats": dict(self.pet.stats), "growth": dict(self.pet.growth),
        }

    def _apply_emotion_decay(self) -> None:
        """情感平滑过渡：每步向目标值靠近一点。"""
        if not self.pet:
            return
        for key in ["happiness", "energy"]:
            current = self.pet.stats.get(key, 60)
            target = self._emotion_target.get(key, current)
            if abs(current - target) > 1:
                step = 1 if target > current else -1
                self.pet.update_stats({key: step})

    def _apply_offline_if_needed(self) -> None:
        if not self.pet:
            return
        if not self.time_engine.is_clock_tampered():
            decay = self.time_engine.calculate_offline_decay()
            if decay:
                self.stat_engine.apply_offline_decay(self.pet, decay)

    def _interaction_name(self, interaction_type: str) -> str:
        return {
            "feed_kibble": "喂食（猫粮）", "feed_snack": "喂食（零食）",
            "pet": "摸头", "play": "玩耍", "chat": "聊天",
        }.get(interaction_type, interaction_type)

    def _get_reaction_text(self, interaction_type: str) -> str:
        mapping = {
            "feed_kibble": "feed", "feed_snack": "feed",
            "pet": "pet", "play": "play",
        }
        category = mapping.get(interaction_type, "default")
        return random.choice(FALLBACK_REPLIES.get(category, FALLBACK_REPLIES["default"]))

    def _save(self) -> None:
        if self.pet:
            self.db.save_pet(self.pet.to_dict(), self.time_engine.to_dict())

    def close(self) -> None:
        self._save()
        self.db.close()
