"""
Generic storage backend for chat sessions and messages.
Swap the backend via STORAGE_BACKEND in config (e.g. sqlite, postgres).
"""

from utils.storage.base import ChatStorage
from utils.storage.sqlite_backend import SqliteChatStorage


def get_chat_storage() -> ChatStorage:
    """Return the configured chat storage backend."""
    from config import Config
    backend = getattr(Config, 'STORAGE_BACKEND', 'sqlite')
    if backend == 'sqlite':
        return SqliteChatStorage()
    raise ValueError(f"Unknown storage backend: {backend}")


# Convenience: default instance
_storage: ChatStorage | None = None


def _get() -> ChatStorage:
    global _storage
    if _storage is None:
        _storage = get_chat_storage()
    return _storage
