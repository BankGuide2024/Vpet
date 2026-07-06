"""向量记忆系统 — ChromaDB 语义搜索。"""
import os
from dotenv import load_dotenv
from openai import OpenAI
import chromadb
import config

load_dotenv()


class VectorMemory:
    """基于向量嵌入的语义记忆系统。"""

    def __init__(self, persist_dir: str = "data/chroma"):
        ai_cfg = config.get_ai_config()
        api_key = os.getenv("API_KEY")
        base_url = ai_cfg.get("base_url")

        client_kwargs = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        self._llm_client = OpenAI(**client_kwargs)

        self._chroma_client = chromadb.PersistentClient(path=persist_dir)
        self._collection = self._chroma_client.get_or_create_collection("pet_memories")
        self._id_counter = 0

    def add(self, text: str) -> None:
        """添加一条记忆到向量库。"""
        if not text:
            return
        try:
            embedding = self._llm_client.embeddings.create(
                model="text-embedding-3-small", input=text,
            ).data[0].embedding
            self._id_counter += 1
            self._collection.add(
                embeddings=[embedding],
                documents=[text],
                ids=[f"mem_{self._id_counter}"],
            )
        except Exception:
            pass  # embedding 失败就跳过

    def search(self, query: str, limit: int = 5) -> list[str]:
        """语义搜索最相关的记忆。"""
        if not query or self._collection.count() == 0:
            return []
        try:
            embedding = self._llm_client.embeddings.create(
                model="text-embedding-3-small", input=query,
            ).data[0].embedding
            results = self._collection.query(
                query_embeddings=[embedding], n_results=min(limit, self._collection.count()),
            )
            docs = results.get("documents", [[]])
            return [d for d in docs[0] if d]
        except Exception:
            return []

    def migrate_from_db(self, db_memories: list[str]) -> None:
        """从旧的 SQLite 记忆迁移到向量库（去重）。"""
        existing = set()
        if self._collection.count() > 0:
            all_docs = self._collection.get()
            existing = set(all_docs.get("documents", []))

        for text in db_memories:
            if text and text not in existing:
                self.add(text)
                existing.add(text)

    def count(self) -> int:
        return self._collection.count()
