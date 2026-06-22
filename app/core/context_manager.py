"""上下文管理模块 — 支持多轮对话的会话记忆"""

import sqlite3
import logging
import threading
from datetime import datetime, timedelta
from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import get_settings

logger = logging.getLogger(__name__)

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "conversation.db"

_COMPRESS_PROMPT = """请将以下对话历史压缩为一段简洁的摘要，保留用户提出的关键问题和AI给出的核心结论。
不要添加额外信息，只提炼已有内容。

对话历史：
{history}

输出格式：直接输出摘要文字，以"此前对话摘要："开头。"""


class ContextManager:
    def __init__(self, db_path: str | Path = DB_PATH):
        self.db_path = str(db_path)
        self._local = threading.local()
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._local.conn = sqlite3.connect(self.db_path, timeout=10)
            self._local.conn.execute("PRAGMA journal_mode=WAL")
            self._local.conn.execute("PRAGMA busy_timeout=5000")
        return self._local.conn

    def _init_db(self):
        conn = self._get_conn()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversation_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_session_created
            ON conversation_messages(session_id, created_at)
        """)
        conn.commit()

    def add_message(self, session_id: str, role: str, content: str):
        """存储一条消息。role: 'user' | 'assistant'"""
        if not content or not content.strip():
            return
        content = content.strip()[:2000]
        conn = self._get_conn()
        conn.execute(
            "INSERT INTO conversation_messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (session_id, role, content, datetime.now().isoformat()),
        )
        conn.commit()
        logger.debug("Stored message: session=%s role=%s len=%d", session_id, role, len(content))

    def get_context(self, session_id: str, max_turns: int = 5, max_chars_per_msg: int = 500) -> str:
        """获取最近 N 轮对话上下文，拼成字符串。无上下文时返回空串。"""
        conn = self._get_conn()
        limit = max_turns * 2
        rows = conn.execute(
            """SELECT role, content, created_at FROM conversation_messages
               WHERE session_id = ? ORDER BY created_at DESC LIMIT ?""",
            (session_id, limit),
        ).fetchall()

        if not rows:
            return ""

        rows.reverse()

        trimmed = []
        for role, content, created_at in rows:
            if len(content) > max_chars_per_msg:
                content = content[:max_chars_per_msg] + "..."
            label = "用户" if role == "user" else "助手"
            trimmed.append(f"{label}：{content}")

        context_text = "\n".join(trimmed)
        return context_text

    def compress_context(self, history_text: str) -> str:
        """用 LLM 压缩早期对话为摘要。"""
        settings = get_settings()
        llm = ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            temperature=0.2,
        )
        prompt = ChatPromptTemplate.from_messages([
            ("human", _COMPRESS_PROMPT),
        ])
        chain = prompt | llm | StrOutputParser()
        try:
            return chain.invoke({"history": history_text})
        except Exception as e:
            logger.error("Context compression failed: %s", e)
            return history_text[:500]

    def cleanup_expired(self, hours: int = 24):
        """删除超过指定小时数的会话数据。"""
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        conn = self._get_conn()
        cursor = conn.execute(
            "DELETE FROM conversation_messages WHERE created_at < ?", (cutoff,)
        )
        conn.commit()
        deleted = cursor.rowcount
        if deleted > 0:
            logger.info("Cleaned up %d expired conversation messages", deleted)
        return deleted


_instance = None
_lock = threading.Lock()


def get_context_manager() -> ContextManager:
    global _instance
    if _instance is None:
        with _lock:
            if _instance is None:
                _instance = ContextManager()
    return _instance
