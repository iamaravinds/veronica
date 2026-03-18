"""SQLite implementation of ChatStorage."""

import json
import os
import sqlite3

from utils.storage.base import ChatStorage
from config import Config

# Timeout (seconds) to wait when DB is locked by another connection
SQLITE_TIMEOUT = 30


def _safe_json_dumps(obj):
    """Serialize to JSON, converting non-serializable types."""
    def default(o):
        if hasattr(o, 'isoformat'):
            return o.isoformat()
        return str(o)
    return json.dumps(obj, default=default)


class SqliteChatStorage(ChatStorage):
    """SQLite-backed chat storage."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or Config.CHAT_DB_PATH

    def _conn(self):
        return sqlite3.connect(self.db_path, timeout=SQLITE_TIMEOUT)

    def _init(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = self._conn()
        cursor = conn.cursor()
        cursor.execute('PRAGMA journal_mode=WAL')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL DEFAULT 'New Chat',
                topic TEXT DEFAULT '',
                model TEXT DEFAULT '',
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id TEXT PRIMARY KEY,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL DEFAULT '',
                tool_calls TEXT,
                tool_results TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
            )
        ''')
        conn.commit()
        conn.close()

    def upsert_chat(self, chat_id: str, name: str, topic: str = '', model: str = '') -> dict:
        try:
            self._init()
            conn = self._conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO chats (id, name, topic, model, updated_at)
                VALUES (?, ?, ?, ?, datetime('now'))
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    topic = excluded.topic,
                    model = excluded.model,
                    updated_at = datetime('now')
            ''', (chat_id, name, topic, model))
            conn.commit()
            conn.close()
            return {'success': True, 'chat_id': chat_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def list_chats(self) -> dict:
        try:
            self._init()
            conn = self._conn()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, topic, model, updated_at
                FROM chats ORDER BY updated_at DESC
            ''')
            rows = cursor.fetchall()
            conn.close()
            chats = [
                {
                    'id': r['id'],
                    'name': r['name'],
                    'topic': r['topic'] or '',
                    'model': r['model'] or '',
                    'updatedAt': r['updated_at'],
                }
                for r in rows
            ]
            return {'success': True, 'chats': chats}
        except Exception as e:
            return {'success': False, 'error': str(e), 'chats': []}

    def update_chat_meta(self, chat_id: str, name: str | None = None, topic: str | None = None) -> dict:
        """Update name/topic only. Does not bump updated_at."""
        if name is None and topic is None:
            return {'success': True}
        try:
            self._init()
            conn = self._conn()
            cursor = conn.cursor()
            if name is not None and topic is not None:
                cursor.execute(
                    "UPDATE chats SET name = ?, topic = ? WHERE id = ?",
                    (name, topic, chat_id),
                )
            elif name is not None:
                cursor.execute("UPDATE chats SET name = ? WHERE id = ?", (name, chat_id))
            else:
                cursor.execute("UPDATE chats SET topic = ? WHERE id = ?", (topic, chat_id))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_messages(self, chat_id: str) -> dict:
        try:
            self._init()
            conn = self._conn()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, role, content, tool_calls, tool_results
                FROM chat_messages WHERE chat_id = ?
                ORDER BY created_at ASC
            ''', (chat_id,))
            rows = cursor.fetchall()
            conn.close()
            messages = []
            for r in rows:
                msg = {'id': r['id'], 'role': r['role'], 'content': r['content'] or ''}
                if r['tool_calls']:
                    try:
                        msg['toolCalls'] = json.loads(r['tool_calls'])
                    except (TypeError, json.JSONDecodeError):
                        pass
                if r['tool_results']:
                    try:
                        msg['toolResults'] = json.loads(r['tool_results'])
                    except (TypeError, json.JSONDecodeError):
                        pass
                messages.append(msg)
            return {'success': True, 'messages': messages}
        except Exception as e:
            return {'success': False, 'error': str(e), 'messages': []}

    def save_messages(self, chat_id: str, messages: list[dict]) -> dict:
        try:
            self._init()
            conn = self._conn()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM chat_messages WHERE chat_id = ?', (chat_id,))
            for m in messages:
                msg_id = m.get('id', '')
                role = m.get('role', '')
                content = m.get('content', '')
                tc = m.get('toolCalls')
                tr = m.get('toolResults')
                tc_json = _safe_json_dumps(tc) if tc else None
                tr_json = _safe_json_dumps(tr) if tr else None
                cursor.execute('''
                    INSERT INTO chat_messages (id, chat_id, role, content, tool_calls, tool_results)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (msg_id, chat_id, role, content, tc_json, tr_json))
            cursor.execute("UPDATE chats SET updated_at = datetime('now') WHERE id = ?", (chat_id,))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def delete_chat(self, chat_id: str) -> dict:
        try:
            self._init()
            conn = self._conn()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM chat_messages WHERE chat_id = ?', (chat_id,))
            cursor.execute('DELETE FROM chats WHERE id = ?', (chat_id,))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
