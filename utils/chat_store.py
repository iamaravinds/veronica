"""
Chat storage facade. Delegates to the configured backend (sqlite, postgres, etc.).
See utils/storage/base.py for the interface and utils/storage/sqlite_backend.py for SQLite.
"""

from utils.storage import _get


def upsert_chat(chat_id: str, name: str, topic: str = '', model: str = '') -> dict:
    return _get().upsert_chat(chat_id, name, topic, model)


def update_chat_meta(chat_id: str, name: str | None = None, topic: str | None = None) -> dict:
    return _get().update_chat_meta(chat_id, name, topic)


def list_chats() -> dict:
    return _get().list_chats()


def get_messages(chat_id: str) -> dict:
    return _get().get_messages(chat_id)


def save_messages(chat_id: str, messages: list) -> dict:
    return _get().save_messages(chat_id, messages)


def delete_chat(chat_id: str) -> dict:
    return _get().delete_chat(chat_id)
