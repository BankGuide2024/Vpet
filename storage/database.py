"""SQLite 数据库操作封装。

提供游戏数据的持久化存储：宠物状态、互动日志、事件记录、记忆。
"""

import json
import os
import sqlite3
from datetime import datetime


class Database:
    """游戏数据库管理器。"""

    def __init__(self, db_path: str = "data/game.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else "data", exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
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

    def save_pet(self, state_dict: dict, time_dict: dict) -> None:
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
        row = self.conn.execute(
            "SELECT state_json, time_json FROM pet WHERE id='main_pet'"
        ).fetchone()
        if row is None:
            return None, None
        return json.loads(row["state_json"]), json.loads(row["time_json"])

    def pet_exists(self) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM pet WHERE id='main_pet'"
        ).fetchone()
        return row is not None

    def log_interaction(
        self, interaction_type: str, content: str = "", stat_changes: dict | None = None
    ) -> None:
        now = datetime.now().isoformat()
        self.conn.execute(
            "INSERT INTO interaction_log (timestamp, type, content, stat_changes) VALUES (?, ?, ?, ?)",
            (now, interaction_type, content,
             json.dumps(stat_changes or {}, ensure_ascii=False)),
        )
        self.conn.commit()

    def get_interaction_counts(self) -> dict[str, int]:
        rows = self.conn.execute(
            "SELECT type, COUNT(*) as cnt FROM interaction_log GROUP BY type"
        ).fetchall()
        return {row["type"]: row["cnt"] for row in rows}

    def get_recent_logs(self, limit: int = 20) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM interaction_log ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def save_event(self, event: dict) -> None:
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
        rows = self.conn.execute(
            "SELECT * FROM events WHERE status='pending' ORDER BY timestamp DESC"
        ).fetchall()
        return [dict(row) for row in rows]

    def update_event_status(self, event_id: str, status: str, result: str = "") -> None:
        self.conn.execute(
            "UPDATE events SET status=?, result=? WHERE id=?",
            (status, result, event_id),
        )
        self.conn.commit()

    def get_recent_events(self, limit: int = 5) -> list[dict]:
        rows = self.conn.execute(
            "SELECT title, content FROM events WHERE status='completed' ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def add_memory(self, content: str, category: str = "general", importance: int = 1) -> None:
        now = datetime.now().isoformat()
        self.conn.execute(
            "INSERT INTO memories (content, category, importance, timestamp) VALUES (?, ?, ?, ?)",
            (content, category, importance, now),
        )
        self.conn.commit()

    def get_memories(self, keyword: str = "", limit: int = 10) -> list[str]:
        results = []
        seen = set()

        # 1. 关键词匹配
        if keyword:
            rows = self.conn.execute(
                "SELECT content FROM memories WHERE content LIKE ? ORDER BY timestamp DESC LIMIT ?",
                (f"%{keyword}%", limit),
            ).fetchall()
            for row in rows:
                if row["content"] not in seen:
                    results.append(row["content"])
                    seen.add(row["content"])

        # 2. 补充最近记忆（无论关键词是否匹配，都带上最近的记忆作为上下文）
        recent = self.conn.execute(
            "SELECT content FROM memories ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        for row in recent:
            if row["content"] not in seen and len(results) < limit:
                results.append(row["content"])
                seen.add(row["content"])

        return results

    def close(self) -> None:
        self.conn.close()
